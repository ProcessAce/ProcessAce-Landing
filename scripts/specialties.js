// Keep the examples readable when scripting is unavailable.
const scenarios = document.querySelector('.options');
if (scenarios) {
  const choices = scenarios.querySelectorAll('button');
  const scenes = document.querySelectorAll('.scene');
  function selectScenario(index) {
    choices.forEach((choice, i) => choice.setAttribute('aria-pressed', String(index === i)));
    scenes.forEach((scene, i) => { scene.hidden = index !== i; });
  }
  choices.forEach((choice, i) => choice.addEventListener('click', () => selectScenario(i)));
  selectScenario(0);
  scenarios.hidden = false;
}

const requests = document.getElementById('s0');
if (requests) {
  const current = document.getElementById('s1');
  const target = document.getElementById('s2');
  const format = new Intl.NumberFormat(document.documentElement.lang);

  function updateEstimate() {
    // A return takes 15 minutes. The target may not exceed the current rate.
    target.max = current.value;
    const rate = current.valueAsNumber;
    const goal = target.valueAsNumber;
    const hours = percent => format.format(requests.valueAsNumber * percent / 400) + ' h';
    document.getElementById('o0').value = format.format(requests.valueAsNumber);
    document.getElementById('o1').value = rate + '%';
    document.getElementById('o2').value = goal + '%';
    document.getElementById('old').textContent = hours(rate);
    document.getElementById('new').textContent = hours(goal);
    document.getElementById('delta').textContent = hours(rate - goal);
    document.querySelector('.track div').style.width = rate ? '100%' : '0%';
    document.getElementById('pilot').style.width = (rate ? 100 * goal / rate : 0) + '%';
  }

  for (const slider of [requests, current, target]) {
    slider.disabled = false;
    slider.addEventListener('input', updateEstimate);
  }
  updateEstimate();
}
