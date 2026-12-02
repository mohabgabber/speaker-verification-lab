'use strict';

const form = document.querySelector('#comparison');
const status = document.querySelector('#status');
const results = document.querySelector('#results');
const buttons = [...form.querySelectorAll('button')];
const recordings = [...document.querySelectorAll('.recording')];
let report;

function statusText(text, isError = false) {
  status.textContent = text;
  status.classList.toggle('error', isError);
}

function playback(section, next, objectURL = false) {
  const player = section.querySelector('audio');
  if (player.dataset.blob) URL.revokeObjectURL(player.dataset.blob);
  player.dataset.blob = objectURL ? next : '';
  player.hidden = !next;
  if (next) player.src = next;
  else player.removeAttribute('src');
  player.load();
}

function wave(section, points) {
  const canvas = section.querySelector('canvas');
  canvas.hidden = false;
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const step = canvas.width / points.length;
  const middle = canvas.height / 2;
  ctx.fillStyle = '#75daca';
  points.forEach((peak, i) => {
    const height = Math.max(2, peak * middle * 1.6);
    ctx.fillRect(i * step + 1, middle - height / 2, Math.max(1, step - 2), height);
  });
}

function showReport(data) {
  recordings.forEach((section) => {
    const clip = data[section.dataset.clip];
    section.querySelector('[data-value=duration]').textContent = clip.duration.toFixed(2) + ' s';
    section.querySelector('[data-value=quality]').textContent = clip.warnings.join(' ') ||
      (clip.sample_rate / 1000) + ' kHz · ' + (clip.channels === 1 ? 'mono' : 'stereo') +
      ' · ' + clip.rms_dbfs + ' dBFS';
    wave(section, clip.waveform);
  });
  document.querySelector('#similarity').textContent = data.similarity === null ? '—' : data.similarity.toFixed(4);
  document.querySelector('#model').textContent = data.model;
  document.querySelector('#assessment').textContent = data.similarity === null
    ? 'Inconclusive. Review the quality notes for each recording.'
    : 'Cosine similarity of the two acoustic profiles.';
  const calibration = document.querySelector('#calibration');
  if (data.calibration) {
    const study = data.calibration.holdout;
    calibration.textContent = 'Calibrated threshold ' + data.calibration.threshold.toFixed(4) +
      ' · holdout false-match rate ' + (100 * study.false_match_rate).toFixed(1) +
      '% · holdout false-non-match rate ' + (100 * study.false_non_match_rate).toFixed(1) + '%.';
  } else {
    calibration.textContent = 'Descriptive score. No calibration study is configured.';
  }
  results.hidden = false;
}

async function jsonResponse(response) {
  const type = response.headers.get('content-type') || '';
  if (!type.includes('application/json')) throw new Error('The comparison service returned an unexpected response.');
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'The request could not be completed.');
  return data;
}

async function compare(mode) {
  const body = mode === 'demo' ? new FormData() : new FormData(form);
  body.set('mode', mode);
  buttons.forEach((button) => { button.disabled = true; });
  results.hidden = true;
  try {
    statusText('Queuing comparison…');
    const job = await jsonResponse(await fetch(form.action, {
      method: 'POST',
      headers: {'X-CSRFToken': form.elements.csrfmiddlewaretoken.value},
      body,
    }));
    if (mode === 'demo') recordings.forEach((section) => {
      section.querySelector('input[type=file]').value = '';
      playback(section, section.dataset.demo);
      const source = section.querySelector('[data-value=source]');
      source.textContent = 'Synthetic sample ' + section.dataset.clip.toUpperCase();
      source.hidden = false;
    });
    for (let attempt = 0; attempt < 60; attempt++) {
      const data = await jsonResponse(await fetch(job.url, {cache: 'no-store'}));
      if (data.state === 'ready') {
        report = data.report;
        showReport(report);
        statusText('Comparison complete.');
        return;
      }
      if (data.state === 'error') throw new Error(data.error);
      statusText(data.state === 'processing' ? 'Analyzing recordings…' : 'Waiting to start…');
      await new Promise((resolve) => setTimeout(resolve, 500));
    }
    throw new Error('The comparison is taking too long. Try shorter recordings.');
  } catch (error) {
    statusText(error.message, true);
  } finally {
    buttons.forEach((button) => { button.disabled = false; });
  }
}

recordings.forEach((section) => {
  section.querySelector('input').addEventListener('change', (event) => {
    const file = event.target.files[0];
    playback(section, file ? URL.createObjectURL(file) : '', Boolean(file));
    section.querySelector('canvas').hidden = true;
    section.querySelector('[data-value=source]').hidden = true;
    section.querySelector('[data-value=duration]').textContent = '—';
    section.querySelector('[data-value=quality]').textContent = 'Compare to check quality';
    results.hidden = true;
  });
});

document.querySelector('#demo').addEventListener('click', () => compare('demo'));
form.addEventListener('submit', (event) => {
  event.preventDefault();
  if (!form.elements.a.files.length || !form.elements.b.files.length || !form.elements.consent.checked) {
    statusText('Choose two WAV files and confirm permission to use them.', true);
    return;
  }
  compare('upload');
});
document.querySelector('#download').addEventListener('click', () => {
  if (!report) return;
  const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], {type: 'application/json'}));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'speaker-comparison.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
