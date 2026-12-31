// Each request gets a 15-minute review and a fraction get a second one.
const volume = document.getElementById('volume');
const ratio = document.getElementById('ratio');
const hours = new Intl.NumberFormat(document.documentElement.lang, {
  maximumFractionDigits: 2
});

function updateWorkload() {
  const current = volume.valueAsNumber / 2;
  const target = current * (1 + ratio.valueAsNumber / 100) / 2;
  document.getElementById('count').value = volume.value;
  document.getElementById('pct').value = ratio.value + '%';
  document.getElementById('before').textContent = hours.format(current) + ' h';
  document.getElementById('after').textContent = hours.format(target) + ' h';
  document.getElementById('delta').textContent = hours.format(current - target) + ' h';
  document.getElementById('pilot').style.width = (50 + ratio.valueAsNumber / 2) + '%';
}

for (const slider of [volume, ratio]) {
  slider.disabled = false;
  slider.addEventListener('input', updateWorkload);
}
updateWorkload();
