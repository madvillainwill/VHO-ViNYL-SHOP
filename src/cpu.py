"""Reproducible opaque ellipse fitting on the CPU.

Adapted from vinylgen's hard-ellipse row sums. Color is solved for a
fully opaque stroke, so target prefixes stay constant throughout a run.
Only the error prefixes for touched rows need refreshing.
"""
import math
from numbers import Integral
import numpy as np

_WEIGHTS = np.array([0.30, 0.45, 0.25])
_COVER = 0.58 * 255**2


class Engine:
    def __init__(self, target, seed=1, quality='Balanced', weight=None):
        t = np.asarray(target)
        if t.ndim != 3 or t.shape[-1] != 4 or t.dtype != np.uint8 or not min(t.shape[:2]):
            raise ValueError("Expected an 8-bit RGBA image.")
        self.h, self.w = t.shape[:2]
        self.seed = int(seed)
        self.quick = str(quality).lower() == 'quick'
        self.visible = t[..., 3] >= 128
        self.rgb = t[..., :3].copy()
        if weight is None:
            weight = np.ones_like(self.visible, dtype=np.float32)
        wt = np.array(weight, dtype=np.float64, copy=True)
        if wt.shape != self.visible.shape or not np.all(np.isfinite(wt)) or np.min(wt) < 0:
            raise ValueError("Priority weights must be finite, nonnegative and match the image.")
        self.visible &= wt > 0
        wt[~self.visible] = 0
        wt /= max(float(wt.max()), 1.e-20)
        self.wt = wt
        self.total = float(wt.sum())
        self.error = wt * _COVER
        self.prefix = np.zeros((self.h, self.w + 1, 7), dtype=np.float64)
        # clear pixel count, total weight, R, G, B, target squared, residual
        p = self.prefix[:, 1:]
        p[:, :, 0] = ~self.visible
        p[:, :, 1] = wt
        p[:, :, 2:5] = self.rgb * wt[..., None]
        for j in range(3):
            p[:, :, 5] += p[:, :, 2+j] * self.rgb[:, :, j] * _WEIGHTS[j]
        p[:, :, 6] = self.error
        np.cumsum(p, axis=1, out=p)
        # A unit circle is contained in every ellipse of legal radius.
        m = self.visible
        self.possible = np.zeros_like(m)
        self.possible[1:-1, 1:-1] = (m[1:-1, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]
                                       & m[:-2, 1:-1] & m[2:, 1:-1])
        self.empty = not self.possible.any()
        self.y, self.x = np.ogrid[:self.h, :self.w]

    def _mask(self, data):
        cx, cy, rx, ry, angle = data
        if not all(math.isfinite(i) for i in data) or min(rx, ry) < 1:
            raise ValueError("Invalid ellipse radii or position.")
        t = math.radians(angle)
        c, s = math.cos(t), math.sin(t)
        dx, dy = math.hypot(rx*c, ry*s), math.hypot(rx*s, ry*c)
        if dx > min(cx, self.w-1-cx)+1.e-10 or dy > min(cy, self.h-1-cy)+1.e-10:
            raise ValueError("Stroke extends outside the canvas.")
        ix = slice(max(0, math.floor(cx-dx)), math.ceil(cx+dx)+1)
        iy = slice(max(0, math.floor(cy-dy)), math.ceil(cy+dy)+1)
        x, y = self.x[:, ix] - cx, self.y[iy] - cy
        m = ((x*c+y*s)/rx)**2 + ((y*c-x*s)/ry)**2 <= 1.000000000001
        return iy, ix, m

    def apply(self, shape):
        color = shape["color"]
        if (shape["type"] != 16 or len(color) != 4 or len(shape["data"]) != 5 or color[-1] != 255
                or not all(type(i) is not bool and isinstance(i, Integral) for i in (*shape["data"], *color))
                or not all(0 <= i <= 255 and i == int(i) for i in color)):
            raise ValueError("CPU replay requires opaque ellipse layers.")
        iy, ix, m = self._mask(shape["data"])
        if not self.visible[iy, ix][m].all():
            raise ValueError("Stroke crosses the artwork silhouette.")
        d = self.rgb[iy, ix][m] - np.asarray(color[:3], dtype=np.float64)
        self.error[iy, ix][m] = self.wt[iy, ix][m] * ((d*d) * _WEIGHTS).sum(axis=1)
        np.cumsum(self.error[iy, :], axis=1, out=self.prefix[iy, 1:, 6])

    def _score(self, p):
        # Project each rotated ellipse onto Y and solve its X interval per row.
        # Sort rows by height implicitly via small, medium and large buckets.
        cx, cy, rx, ry, angle = p.T
        a = np.deg2rad(angle)
        c, s = np.cos(a), np.sin(a)
        h2 = (rx*s)**2 + (ry*c)**2
        w2 = (rx*c)**2 + (ry*s)**2
        dy = np.minimum(cy, self.h-1-cy)
        dx = np.minimum(cx, self.w-1-cx)
        ok = ((h2 <= dy*dy + 1.e-10) & (w2 <= dx*dx + 1.e-10))
        out = np.full(len(p), -np.inf)
        col = np.zeros((len(p), 3), np.int32)
        rad = np.floor(np.sqrt(h2)+1.e-10).astype(int)
        small = rad <= 20
        for ids in (np.flatnonzero(ok & small), np.flatnonzero(ok & ~small)):
            if not len(ids):
                continue
            u, v, aa, bb, _ = p[ids].T
            hs = h2[ids]
            skew = (aa*aa-bb*bb)*c[ids]*s[ids]/hs
            ext = int(rad[ids].max())
            yy = np.arange(-ext, ext+1)[None, :]
            rows = v[:, None] + yy
            center = u[:, None] + yy*skew[:, None]
            disc = hs[:, None]*1.000000000001-yy*yy
            halfwidth = (aa*bb/hs)[:, None]*np.sqrt(np.maximum(disc, 0.0))
            left = np.ceil(center-halfwidth-1.e-11).astype(int)
            right = np.floor(center+halfwidth+1.e-11).astype(int)+1
            ii, j = np.nonzero((disc >= 0) & (left < right))
            if not len(ii):
                continue
            yy0 = rows[ii, j]
            vals = (self.prefix[yy0, right[ii, j]] - self.prefix[yy0, left[ii, j]])
            first = np.flatnonzero(np.r_[True, ii[1:] != ii[:-1]])
            stats = np.add.reduceat(vals, first, axis=0)
            ids = ids[ii[first]]
            valid = (stats[:, 0] == 0) & (stats[:, 1] > 0)
            ids, stats = ids[valid], stats[valid]
            if not len(ids):
                continue
            rgb = np.clip(np.rint(stats[:, 2:5] / stats[:, 1:2]), 0, 255)
            cost = stats[:, 5] + (((rgb*stats[:, 1:2] - 2*stats[:, 2:5])*rgb) * _WEIGHTS).sum(axis=1)
            out[ids] = stats[:, 6] - np.maximum(cost, 0)
            col[ids] = rgb.astype(int)
        return out, col

    def _sample(self, rng, n, index):
        # Sample from residuals using row sums and binary searches in each row.
        ends = self.prefix[:, -1, 6].cumsum()
        if ends[-1] <= 1.e-9:
            return np.empty((0, 5), dtype=int)
        y = np.searchsorted(ends, rng.random(n)*ends[-1], side='right')
        np.minimum(y, self.h-1, out=y)
        goals = rng.random(n)*self.prefix[y, -1, 6]
        lo = np.zeros(n, int)
        hi = np.full(n, self.w, int)
        for _ in range(self.w.bit_length()):
            mid = (lo+hi)//2
            less = self.prefix[y, mid, 6] <= goals
            lo = np.where(less, mid, lo)
            hi = np.where(less, hi, mid)
        x = np.clip(lo, 1, self.w-2)
        y = np.clip(y, 1, self.h-2)
        xlim, ylim = np.minimum(x, self.w-1-x), np.minimum(y, self.h-1-y)
        cap = min(max(self.w, self.h), max(8, 3*math.sqrt(self.total/(1+index))))
        rr = np.exp(rng.random((2, n)) * math.log(cap)).round().astype(int)
        ang = rng.integers(0, 180, n)
        # Axis-aligned probes and unit ellipses improve edge coverage.
        ang[::4] = 0
        rr[0, ::4] = np.minimum(rr[0, ::4], xlim[::4])
        rr[1, ::4] = np.minimum(rr[1, ::4], ylim[::4])
        # Follow local edges with a few narrow proposals. Unseen matte RGB
        # must never change the tangent estimates.
        idx = np.arange(1, n, 5)
        xx, yy = x[idx], y[idx]
        def luma(x, y):
            rgb = self.rgb[y, x]
            return (rgb * _WEIGHTS).sum(axis=1) * self.visible[y, x]
        gx = luma(xx+1, yy) - luma(xx-1, yy)
        gy = luma(xx, yy+1) - luma(xx, yy-1)
        ang[idx] = np.rint(np.rad2deg(np.arctan2(gy, gx)) + 90).astype(int) % 180
        rr[1, idx] = rng.integers(1, 4, len(idx))
        rr[:, ::9] = 1
        return np.column_stack((x, y, rr.T, ang))

    def propose(self, index):
        if self.empty:
            return None
        rng = np.random.default_rng([self.seed & 0xffffffff, int(index)])
        n, top, count, rounds = (128, 4, 9, 4) if self.quick else (400, 7, 14, 11)
        p = self._sample(rng, n, index)
        if not len(p):
            return None
        gains, colors = self._score(p)
        take = np.argsort(-gains, kind='stable')[:top]
        p, gains, colors = p[take], gains[take], colors[take]
        for step in range(rounds):
            frac = .42 * (1 - step/rounds) + .035
            q = p.repeat(count, axis=0)
            rows = np.arange(len(q))
            which = rng.integers(0, 5, len(q))
            size = np.maximum(q[:, 2], q[:, 3])
            scale = np.where(which == 4, 70, size) * frac
            scale = np.minimum(scale, np.where(which == 2, q[:,2], np.where(which == 3, q[:,3], size*100))*frac)
            dd = rng.uniform(-1, 1, len(q))
            q[rows, which] += np.where(dd >= 0, 1, -1) * np.maximum(1, np.rint(abs(dd)*scale)).astype(int)
            # Slide some probes along the long axis. Independent X/Y moves
            # tend to jump entirely off narrow features at oblique angles.
            sl = np.arange(0, len(q), count)
            theta = np.deg2rad(p[:,4])
            dist = dd[sl] * frac * p[:, 2]
            q[sl] = p
            q[sl,0] += np.rint(dist*np.cos(theta)).astype(int)
            q[sl,1] += np.rint(dist*np.sin(theta)).astype(int)
            q[:, 0] = np.clip(q[:, 0], 1, self.w-2)
            q[:, 1] = np.clip(q[:, 1], 1, self.h-2)
            q[:, 2:4] = np.clip(q[:, 2:4], 1, max(self.h, self.w))
            q[:, 4] %= 180
            g, c = self._score(q)
            best = np.argmax(g.reshape(top, count), axis=1) + np.arange(top)*count
            better = g[best] > gains
            p[better], gains[better], colors[better] = q[best[better]], g[best[better]], c[best[better]]
        if not (gains > 1.e-8).any():
            # Small features on otherwise empty images can be missed by
            # random seeding. Give legal unit ellipses a final pass.
            coords = np.flatnonzero(self.possible & (self.error > 1.e-8))
            if not len(coords):
                return None
            if len(coords) > n:
                residual = self.error.ravel()[coords]
                coords = coords[np.argpartition(-residual, n-1)[:n]]
            yy, xx = np.divmod(coords, self.w)
            p = np.column_stack((xx, yy, np.ones((len(yy), 2), int), np.zeros(len(yy), int)))
            gains, colors = self._score(p)
        for k in np.argsort(-gains, kind='stable'):
            if gains[k] <= 1.e-8:
                break
            data = p[k].tolist()
            iy, ix, m = self._mask(data)
            if not self.visible[iy, ix][m].all():
                continue
            score = max(0., float(self.prefix[:, -1, 6].sum() - gains[k]))
            return dict(type=16, data=data, color=colors[k].tolist()+[255],
                        score=round(math.sqrt(score/self.total)/255, 8))
        return None
