// Speed in knots, one reading per minute from 12:18. Source: "sea trial 10aug ( cleaned).xlsx" in the SCANS repo.
const actual = [0.08,0.05,0.24,1.74,6.75,7.86,7.79,7.26,4.82,6,7.37,7.45,7.6,8.22,7.1,4.34,7.54,8.41,7.67,7.76,8.96,7.96,7.28,7.03,7.28,7.1,7.32,6.92,5.75,6.37,6.27,6.23,6.35,5.8,5.88,6.03,5.93,5.66,6.49,6.43,6.3,6.35,6.53,6.28,4.73,4.09,4.3,4.39,4.74,4.12,3.76,4.64,3.31,2.26,2.42,2.09,1.55,1.38,1.37,1.32,1.18,1.18,1.28,1.24,1.38,1.2,1.24,1.3,2.04,3.18,4.07,4.35,4.1,4.19,4.55,4.86,6.89,9.28,9.56,10.4,9.85,9.92,9.54,9.63,10.13,9.77,10.09,9.73,9.74,9.54,9.62,9.27,9.69,9.43,8.93,8.32,6.44,3.84,6.06,6.14,6.36,6.17,6.22,6.17,6.2,6.02,5.87,5.86,5.8,6.25,6.37,6.21,6.07,6.13,6.02,3.1,0.59,1.24,1.09,0.51,0.22];
const predicted = [0.23,0.22,0.29,1.67,5,8.44,9.24,7.38,6.19,5.31,6.56,7.95,7.74,7.72,7.38,6.54,5.96,7.79,9.33,8.44,8.26,8.47,8.49,7.75,7.75,7.76,7.95,7.88,6.73,5.96,6.56,6.96,6.9,6.69,6.29,6.52,6.5,5.88,6.39,7.59,7.24,7.23,7.21,7.38,6.8,5.08,4.6,4.9,5.29,5.22,3.82,4.01,3.99,2.77,2.18,1.83,2.12,1.42,1.34,1.44,1.41,1.44,1.45,1.49,1.55,1.59,1.29,1.54,2.05,2.56,3.47,4.52,3.93,3.66,4.41,5.09,6.16,7.68,9.04,9.68,9.66,9.38,9.79,9.12,10.11,10.07,10.16,9.81,9.22,9.63,9.63,10.04,10.16,8.81,8.73,8.53,6.9,4.44,3.9,5.93,6.89,6.07,5.66,6.21,6.07,5.95,5.69,5.9,5.72,6.02,6.37,6.11,6.03,6.1,6.12,4.9,1.62,0.94,1.35,1.06,0.66];
const $ = id => document.getElementById(id);
const last = actual.length - 1, maxKnots = 11; // the chart runs from 0 to 11 knots
const points = values => values.map((v, i) => `${(i / last * 1200).toFixed(1)} ${(340 - v / maxKnots * 340).toFixed(1)}`);
$('actual').setAttribute('d', 'M' + points(actual).join('L'));
$('water').setAttribute('d', 'M' + points(actual).join('L') + 'L1200 340L0 340Z');
$('gap').setAttribute('d', 'M' + [...points(actual), ...points(predicted).reverse()].join('L') + 'Z');

function show() {
  const i = +$('scrub').value, minutes = 12 * 60 + 18 + i;
  const time = `${Math.floor(minutes / 60)}:${String(minutes % 60).padStart(2, '0')}`;
  const gap = Math.abs(actual[i] - predicted[i]).toFixed(2);
  document.querySelector('.trial').style.setProperty('--at', `${i / last * 100}%`);
  document.querySelector('.trial').style.setProperty('--depth', `${100 - actual[i] / maxKnots * 100}%`);
  $('r-time').textContent = time;
  $('r-actual').textContent = actual[i].toFixed(2);
  $('r-pred').textContent = predicted[i].toFixed(2);
  $('r-gap').textContent = gap;
  $('scrub').setAttribute('aria-valuetext', `${time}, actual ${actual[i]} knots, predicted ${predicted[i]} knots, ${gap} apart`);
}
$('scrub').addEventListener('input', show);
$('scrub').addEventListener('pointermove', e => {
  $('scrub').value = Math.round(e.offsetX / $('scrub').clientWidth * last);
  show();
});
show();

// Project tabs. Without this script the same links simply jump to each project.
const tabs = [...document.querySelectorAll('.tabs a')], ids = tabs.map(t => t.hash.slice(1));
const panels = ids.map($);
document.querySelector('.tabs nav').setAttribute('role', 'tablist');
tabs.forEach((tab, i) => {
  tab.setAttribute('role', 'tab');
  panels[i].id = `panel-${ids[i]}`; // so a shared link like #rubber opens the tab instead of scrolling past the picture
  tab.setAttribute('aria-controls', panels[i].id);
  tab.id = `tab-${ids[i]}`;
  panels[i].setAttribute('role', 'tabpanel');
  panels[i].setAttribute('aria-labelledby', tab.id);
  tab.addEventListener('click', e => { e.preventDefault(); openTab(i); });
  tab.addEventListener('keydown', e => {
    const to = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1, ' ': i }[e.key];
    if (to === undefined) return;
    e.preventDefault();
    const next = (to + tabs.length) % tabs.length;
    openTab(next);
    tabs[next].focus({ preventScroll: true });
  });
});
function openTab(i, remember = true) {
  tabs.forEach((tab, n) => {
    tab.setAttribute('aria-selected', n === i);
    tab.tabIndex = n === i ? 0 : -1;
    panels[n].hidden = n !== i;
  });
  document.querySelectorAll('[data-for]').forEach(el => { el.hidden = el.dataset.for !== ids[i]; });
  document.querySelectorAll('.project[hidden] video').forEach(v => v.pause());
  if (remember) {
    history.replaceState(null, '', `#${ids[i]}`);
    scrollTo({ top: 0 }); // back up to the new picture
  }
}
const fromLink = () => ids.indexOf(location.hash.slice(1));
openTab(Math.max(fromLink(), 0), false);
addEventListener('hashchange', () => { if (fromLink() >= 0) openTab(fromLink()); });

document.querySelector('.pause').addEventListener('click', e => {
  const paused = document.querySelector('.line').classList.toggle('paused');
  e.target.textContent = paused ? 'Play belt' : 'Pause belt';
});
