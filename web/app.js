const READY_THRESHOLD = 0.6;
let sessionId = null;
let concepts = [];
let currentQuestion = null;

document.querySelectorAll('.tab-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
    document.querySelectorAll('.tab-panel').forEach((p) => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add('active');
    if (btn.dataset.tab === 'accuracy') loadSweep();
  });
});

async function init() {
  const meta = await (await fetch('/api/meta')).json();
  concepts = meta.concepts;
  const r = await fetch('/api/session/new', { method: 'POST' });
  const data = await r.json();
  sessionId = data.session_id;
  await renderHeatmap();
  await loadNextQuestion();
}

async function renderHeatmap() {
  const state = await (await fetch(`/api/session/${sessionId}/state`)).json();
  const mastery = state.mastery;
  const el = document.getElementById('heatmap');
  el.innerHTML = concepts.map((c) => {
    const ready = c.prereqs.every((p) => mastery[p] >= READY_THRESHOLD);
    const pct = Math.round(mastery[c.key] * 100);
    return `<div class="heat-row ${ready ? '' : 'locked'}">
      <span class="name">${c.name}</span>
      <div class="heat-bar-bg"><div class="heat-bar-fill" style="width:${pct}%"></div></div>
      <span class="pct">${pct}%</span>
    </div>`;
  }).join('');
}

async function loadNextQuestion() {
  document.getElementById('feedback').innerHTML = '';
  document.getElementById('hintsShown').innerHTML = '';
  document.getElementById('answerInput').value = '';
  const r = await fetch(`/api/session/${sessionId}/next_question`);
  const data = await r.json();
  const area = document.getElementById('questionArea');
  if (data.done) {
    currentQuestion = null;
    area.innerHTML = `<p>${data.message}</p>`;
    return;
  }
  currentQuestion = data.question;
  area.innerHTML = `<span class="concept-tag">${currentQuestion.concept.replace(/_/g, ' ')} · ${currentQuestion.difficulty}</span>
    <p class="prompt">${currentQuestion.prompt}</p>`;
}

async function submitAnswer() {
  const answer = document.getElementById('answerInput').value;
  if (!currentQuestion || !answer.trim()) return;
  const r = await fetch(`/api/session/${sessionId}/answer`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ answer }),
  });
  const data = await r.json();
  const fb = document.getElementById('feedback');
  fb.innerHTML = `<p class="${data.correct ? 'correct' : 'incorrect'}">${data.correct ? 'Correct!' : 'Not quite.'}</p>
    <p class="hint">${data.explanation}</p>
    <p class="hint">Mastery for ${data.concept.replace(/_/g, ' ')}: ${(data.p_know_before * 100).toFixed(0)}% → ${(data.p_know_after * 100).toFixed(0)}%
    (model predicted ${(data.predicted_prob_correct * 100).toFixed(0)}% chance of a correct answer before you submitted)</p>`;
  currentQuestion = null;
  await renderHeatmap();
  setTimeout(loadNextQuestion, 1800);
}

async function requestHint() {
  if (!currentQuestion) return;
  const r = await fetch(`/api/session/${sessionId}/hint`, { method: 'POST' });
  const data = await r.json();
  const el = document.getElementById('hintsShown');
  if (!data.available) {
    el.innerHTML += `<div class="hint-line">No more hints — try "Give up / reveal" if you're stuck.</div>`;
    return;
  }
  el.innerHTML += `<div class="hint-line">Hint ${data.hint_level}/${data.hints_total}: ${data.hint}</div>`;
}

async function revealAnswer() {
  if (!currentQuestion) return;
  const r = await fetch(`/api/session/${sessionId}/reveal`, { method: 'POST' });
  const data = await r.json();
  document.getElementById('feedback').innerHTML = `<p class="incorrect">Answer: ${data.answer}</p><p class="hint">${data.explanation}</p>`;
  currentQuestion = null;
  setTimeout(loadNextQuestion, 2200);
}

async function loadSweep() {
  const data = await (await fetch('/api/sweep')).json();
  document.getElementById('sweepOut').innerHTML = `
    <div class="metric-row">
      <div class="metric"><div class="v">${data.n_students}</div><div class="k">simulated students</div></div>
      <div class="metric good"><div class="v">${data.bkt_brier_score}</div><div class="k">BKT Brier score</div></div>
      <div class="metric"><div class="v">${data.naive_baseline_brier_score}</div><div class="k">naive baseline Brier score</div></div>
      <div class="metric good"><div class="v">${data.bkt_improvement_pct}%</div><div class="k">improvement over baseline</div></div>
      <div class="metric good"><div class="v">${data.final_mastery_classification_accuracy_pct}%</div><div class="k">final mastery classification accuracy</div></div>
    </div>
    <p class="hint">Brier score = mean squared error between each model's predicted P(correct) and the actual outcome, across ${data.n_observations} simulated observations. Lower is better.</p>
  `;
}

document.getElementById('btnSubmit').addEventListener('click', submitAnswer);
document.getElementById('btnHint').addEventListener('click', requestHint);
document.getElementById('btnReveal').addEventListener('click', revealAnswer);
document.getElementById('answerInput').addEventListener('keydown', (e) => { if (e.key === 'Enter') submitAnswer(); });
init();
