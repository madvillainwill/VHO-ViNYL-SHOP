const slider = document.querySelector('#amount');
const label = document.querySelector('#count');
const canvas = document.querySelector('canvas');
const ctx = canvas.getContext('2d');

async function loadBadge() {
  const response = await fetch('badge.json');
  if (!response.ok) throw new Error('Missing sample');
  const rows = await response.json();
  slider.max = rows.length;
  slider.value = rows.length;
  function paint() {
    const limit = Number(slider.value);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    for (const [x,y,rx,ry,rotation,r,g,b] of rows.slice(0, limit)) {
      ctx.beginPath();
      ctx.ellipse(x,y,rx,ry,rotation * Math.PI / 180,0,Math.PI * 2);
      ctx.fillStyle = 'rgb(' + [r,g,b].join(',') + ')';
      ctx.fill();
    }
    label.value = limit + ' / ' + rows.length;
  }
  slider.addEventListener('input', paint);
  slider.disabled = false;
  paint();
}

loadBadge().catch(() => {
  document.querySelector('#tip').textContent = 'Sample unavailable. Reload to try again.';
  label.value = '—';
});
