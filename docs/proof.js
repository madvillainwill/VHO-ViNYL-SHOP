const slider = document.querySelector('#amount');
const label = document.querySelector('#count');
const canvas = document.querySelector('canvas');
const ctx = canvas.getContext('2d');
const tip = document.querySelector('#tip');
tip.setAttribute('role', 'status');

async function loadBadge(retry = false) {
  if (!ctx) {
    label.value = '—';
    tip.textContent = 'This sample needs a browser with canvas support.';
    return;
  }
  label.value = '…';
  tip.textContent = 'Loading sample…';
  const response = await fetch('badge.json', {cache: retry ? 'reload' : 'default'});
  if (!response.ok) throw new Error('Missing sample');
  const rows = await response.json();
  if (!Array.isArray(rows) || !rows.length || !rows.every(row =>
    Array.isArray(row) && row.length === 8 && row.every(Number.isFinite) &&
    row[2] > 0 && row[3] > 0
  )) throw new Error('Invalid sample');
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
    slider.setAttribute('aria-valuetext', limit + ' of ' + rows.length + ' layers');
  }
  paint();
  slider.addEventListener('input', paint);
  slider.disabled = false;
  tip.textContent = 'Drag or use the arrow keys to inspect each layer.';
  if (retry) slider.focus();
}

function showRetry() {
  label.value = '—';
  const button = document.createElement('button');
  button.textContent = 'Retry sample';
  button.addEventListener('click', () => loadBadge(true).catch(showRetry));
  tip.textContent = 'Couldn’t load the badge. ';
  tip.append(button);
}

loadBadge().catch(showRetry);
