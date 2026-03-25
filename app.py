"""
DayFlow — AI Daily Planner
Flask web application
Run: python app.py  →  open http://localhost:5000
"""

import os
from flask import Flask, request, jsonify, render_template_string
from src.planner import generate_plan

app = Flask(__name__)

# ── HTML Dashboard ─────────────────────────────────────────────────────────
HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>DayFlow — AI Daily Planner</title>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;1,400&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet"/>
<style>
  :root {
    --cream:   #faf6f0;
    --warm:    #f0e8d8;
    --sand:    #e8d9c0;
    --brown:   #8b6914;
    --dark:    #2c1f0e;
    --muted:   #9e8a6e;
    --accent:  #c4832a;
    --green:   #4a7c59;
    --blue:    #3d6b8f;
    --red:     #c0392b;
    --purple:  #7d5a9a;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    background: var(--cream);
    color: var(--dark);
    font-family: 'DM Sans', sans-serif;
    min-height: 100vh;
  }

  /* Subtle paper texture via pseudo-element */
  body::before {
    content: '';
    position: fixed; inset: 0;
    background-image:
      repeating-linear-gradient(0deg, transparent, transparent 27px, rgba(139,105,20,.04) 28px);
    pointer-events: none;
    z-index: 0;
  }

  header {
    padding: 2.5rem 3rem 2rem;
    border-bottom: 2px solid var(--sand);
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    position: relative;
    z-index: 1;
  }

  .logo {
    font-family: 'Playfair Display', serif;
    font-size: 2.4rem;
    font-weight: 700;
    color: var(--dark);
    line-height: 1;
  }
  .logo span { color: var(--accent); }
  .tagline {
    font-size: .78rem;
    letter-spacing: .18em;
    text-transform: uppercase;
    color: var(--muted);
    margin-top: .3rem;
  }
  .date-badge {
    font-family: 'Playfair Display', serif;
    font-style: italic;
    color: var(--muted);
    font-size: 1rem;
  }

  main {
    display: grid;
    grid-template-columns: 420px 1fr;
    gap: 0;
    min-height: calc(100vh - 110px);
    position: relative;
    z-index: 1;
  }

  @media(max-width: 860px) {
    main { grid-template-columns: 1fr; }
    header { padding: 1.5rem; }
  }

  /* ── Left input panel ── */
  .input-panel {
    background: var(--warm);
    border-right: 2px solid var(--sand);
    padding: 2rem;
    display: flex;
    flex-direction: column;
    gap: 1.4rem;
  }

  .section-label {
    font-size: .68rem;
    letter-spacing: .2em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: .4rem;
  }

  textarea {
    width: 100%;
    background: rgba(255,255,255,.7);
    border: 1.5px solid var(--sand);
    border-radius: 10px;
    padding: .9rem 1rem;
    font-family: 'DM Sans', sans-serif;
    font-size: .92rem;
    color: var(--dark);
    resize: vertical;
    outline: none;
    transition: border-color .2s, box-shadow .2s;
    line-height: 1.6;
  }
  textarea:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(196,131,42,.1);
  }
  #taskInput { height: 200px; }
  #priorityInput { height: 80px; }

  .time-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: .8rem;
  }

  .time-field label {
    display: block;
    font-size: .75rem;
    color: var(--muted);
    margin-bottom: .3rem;
    letter-spacing: .05em;
  }

  .time-field input {
    width: 100%;
    background: rgba(255,255,255,.7);
    border: 1.5px solid var(--sand);
    border-radius: 8px;
    padding: .55rem .8rem;
    font-family: 'DM Sans', sans-serif;
    font-size: .92rem;
    color: var(--dark);
    outline: none;
    transition: border-color .2s;
  }
  .time-field input:focus { border-color: var(--accent); }

  .sample-row {
    display: flex;
    gap: .5rem;
    flex-wrap: wrap;
  }
  .chip {
    background: transparent;
    border: 1.5px solid var(--sand);
    border-radius: 20px;
    padding: .3rem .9rem;
    font-size: .75rem;
    color: var(--muted);
    cursor: pointer;
    font-family: 'DM Sans', sans-serif;
    transition: all .2s;
  }
  .chip:hover { border-color: var(--accent); color: var(--accent); }

  .plan-btn {
    background: var(--dark);
    color: var(--cream);
    border: none;
    border-radius: 10px;
    padding: .9rem;
    font-family: 'DM Sans', sans-serif;
    font-size: 1rem;
    font-weight: 500;
    letter-spacing: .04em;
    cursor: pointer;
    transition: background .2s, transform .1s;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: .5rem;
  }
  .plan-btn:hover { background: var(--accent); }
  .plan-btn:active { transform: scale(.98); }
  .plan-btn:disabled { opacity: .5; cursor: not-allowed; }

  /* ── Right results panel ── */
  .results-panel {
    padding: 2rem 2.5rem;
    overflow-y: auto;
  }

  .empty-state {
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: var(--muted);
    text-align: center;
    gap: 1rem;
  }
  .empty-icon { font-size: 3.5rem; opacity: .4; }
  .empty-text { font-family: 'Playfair Display', serif; font-style: italic; font-size: 1.1rem; }

  /* Plan header */
  .plan-header {
    border-bottom: 2px solid var(--sand);
    padding-bottom: 1.2rem;
    margin-bottom: 1.8rem;
  }
  .focus-theme {
    font-family: 'Playfair Display', serif;
    font-size: 1.8rem;
    font-weight: 700;
    color: var(--dark);
    margin-bottom: .4rem;
  }
  .plan-meta {
    display: flex;
    gap: 1.5rem;
    font-size: .82rem;
    color: var(--muted);
    flex-wrap: wrap;
    margin-bottom: .8rem;
  }
  .plan-meta span { display: flex; align-items: center; gap: .3rem; }
  .energy-tip {
    background: rgba(196,131,42,.08);
    border-left: 3px solid var(--accent);
    padding: .7rem 1rem;
    border-radius: 0 8px 8px 0;
    font-size: .88rem;
    color: var(--brown);
    font-style: italic;
  }

  /* Schedule blocks */
  .schedule { display: flex; flex-direction: column; gap: .9rem; }

  .block {
    border-radius: 12px;
    padding: 1rem 1.2rem;
    border: 1.5px solid transparent;
    position: relative;
    transition: transform .15s;
  }
  .block:hover { transform: translateX(4px); }

  .block.deep-work  { background: rgba(61,107,143,.07);  border-color: rgba(61,107,143,.2);  }
  .block.admin      { background: rgba(196,131,42,.07);  border-color: rgba(196,131,42,.2);  }
  .block.meeting    { background: rgba(125,90,154,.07);  border-color: rgba(125,90,154,.2);  }
  .block.break-time { background: rgba(74,124,89,.07);   border-color: rgba(74,124,89,.2);   }
  .block.personal   { background: rgba(192,57,43,.07);   border-color: rgba(192,57,43,.2);   }

  .block-header { display: flex; align-items: center; gap: .7rem; margin-bottom: .5rem; }

  .block-time {
    font-size: .72rem;
    font-weight: 500;
    letter-spacing: .06em;
    color: var(--muted);
    white-space: nowrap;
  }

  .block-badge {
    font-size: .62rem;
    font-weight: 500;
    letter-spacing: .1em;
    text-transform: uppercase;
    padding: 2px 8px;
    border-radius: 20px;
  }
  .deep-work  .block-badge { background: rgba(61,107,143,.15);  color: var(--blue); }
  .admin      .block-badge { background: rgba(196,131,42,.15);  color: var(--accent); }
  .meeting    .block-badge { background: rgba(125,90,154,.15);  color: var(--purple); }
  .break-time .block-badge { background: rgba(74,124,89,.15);   color: var(--green); }
  .personal   .block-badge { background: rgba(192,57,43,.15);   color: var(--red); }

  .block-title {
    font-weight: 500;
    font-size: 1rem;
    color: var(--dark);
  }

  .block-tasks {
    list-style: none;
    margin: .4rem 0;
    display: flex;
    flex-direction: column;
    gap: .2rem;
  }
  .block-tasks li {
    font-size: .88rem;
    color: var(--dark);
    padding-left: 1.2rem;
    position: relative;
  }
  .block-tasks li::before {
    content: '·';
    position: absolute;
    left: .4rem;
    color: var(--muted);
    font-size: 1.2rem;
    line-height: 1;
  }

  .block-tip {
    font-size: .78rem;
    color: var(--muted);
    font-style: italic;
    margin-top: .4rem;
  }

  /* Deferred */
  .deferred-section {
    margin-top: 1.5rem;
    padding: 1rem 1.2rem;
    background: var(--warm);
    border-radius: 10px;
    border: 1.5px dashed var(--sand);
  }
  .deferred-title {
    font-size: .72rem;
    letter-spacing: .15em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: .6rem;
  }
  .deferred-tasks li {
    font-size: .88rem;
    color: var(--muted);
    padding-left: 1.2rem;
    position: relative;
    list-style: none;
    margin-bottom: .2rem;
  }
  .deferred-tasks li::before { content: '→'; position: absolute; left: 0; }

  /* Summary */
  .summary-section {
    margin-top: 1.5rem;
    font-family: 'Playfair Display', serif;
    font-style: italic;
    font-size: 1rem;
    color: var(--muted);
    line-height: 1.7;
    text-align: center;
    padding: 1rem;
    border-top: 1px solid var(--sand);
  }

  /* Spinner */
  .spinner {
    width: 16px; height: 16px;
    border: 2px solid rgba(255,255,255,.3);
    border-top-color: #fff;
    border-radius: 50%;
    animation: spin .7s linear infinite;
    display: inline-block;
  }
  @keyframes spin { to { transform: rotate(360deg); } }

  /* Fade-in animation */
  @keyframes fadeUp {
    from { opacity: 0; transform: translateY(12px); }
    to   { opacity: 1; transform: translateY(0); }
  }
  .animate-in { animation: fadeUp .4s ease forwards; }
</style>
</head>
<body>

<header>
  <div>
    <div class="logo">Day<span>Flow</span></div>
    <div class="tagline">AI-Powered Daily Planner</div>
  </div>
  <div class="date-badge" id="dateDisplay"></div>
</header>

<main>
  <!-- Input -->
  <div class="input-panel">

    <div>
      <div class="section-label">Load a sample day</div>
      <div class="sample-row">
        <button class="chip" onclick="loadSample('dev')">👨‍💻 Developer</button>
        <button class="chip" onclick="loadSample('student')">📚 Student</button>
        <button class="chip" onclick="loadSample('manager')">📊 Manager</button>
      </div>
    </div>

    <div>
      <div class="section-label">Your tasks for today</div>
      <textarea id="taskInput" placeholder="Paste your task list here — one per line or comma separated.

Example:
- Write project report
- Review pull requests
- Team standup call
- Reply to emails
- Gym session
- Grocery shopping"></textarea>
    </div>

    <div>
      <div class="section-label">High-priority (must do today)</div>
      <textarea id="priorityInput" placeholder="e.g. Submit report, Prepare presentation slides"></textarea>
    </div>

    <div class="time-row">
      <div class="time-field">
        <label>Work Start</label>
        <input type="text" id="startTime" value="9:00 AM" placeholder="9:00 AM"/>
      </div>
      <div class="time-field">
        <label>Work End</label>
        <input type="text" id="endTime" value="6:00 PM" placeholder="6:00 PM"/>
      </div>
    </div>

    <button class="plan-btn" id="planBtn" onclick="buildPlan()">
      ☀️ Build My Day
    </button>

  </div>

  <!-- Results -->
  <div class="results-panel" id="resultsPanel">
    <div class="empty-state" id="emptyState">
      <div class="empty-icon">📋</div>
      <div class="empty-text">Your optimised schedule will appear here</div>
      <div style="font-size:.82rem; color:var(--muted);">Add your tasks and click "Build My Day"</div>
    </div>
    <div id="planOutput" style="display:none;"></div>
  </div>
</main>

<script>
// Set today's date
const today = new Date();
document.getElementById('dateDisplay').textContent =
  today.toLocaleDateString('en-US', { weekday:'long', month:'long', day:'numeric', year:'numeric' });

const SAMPLES = {
  dev: {
    tasks: `- Fix authentication bug in user login
- Code review for teammate's PR
- Write unit tests for payment module
- Update API documentation
- Weekly sync with engineering team
- Deploy hotfix to staging
- Research new caching strategy
- Respond to Slack messages`,
    priority: "Fix authentication bug, Deploy hotfix"
  },
  student: {
    tasks: `- Study for Thursday's statistics exam
- Write 500 words for English essay
- Read chapter 4 of Economics textbook
- Complete math problem set
- Group project meeting at 3pm
- Lunch with friends
- Review lecture notes
- Submit assignment on portal`,
    priority: "Submit assignment, Group project meeting"
  },
  manager: {
    tasks: `- 1:1 with three direct reports
- Review Q3 budget spreadsheet
- Prepare board presentation slides
- Respond to client emails
- Interview candidate for new role
- Review team's weekly report
- Update project roadmap
- Strategy planning session`,
    priority: "Interview candidate, Board presentation"
  }
};

function loadSample(key) {
  const s = SAMPLES[key];
  document.getElementById('taskInput').value = s.tasks;
  document.getElementById('priorityInput').value = s.priority;
}

const BLOCK_CLASS = {
  'Deep Work': 'deep-work',
  'Admin':     'admin',
  'Meeting':   'meeting',
  'Break':     'break-time',
  'Personal':  'personal',
};

async function buildPlan() {
  const tasks    = document.getElementById('taskInput').value.trim();
  const priority = document.getElementById('priorityInput').value.trim();
  const start    = document.getElementById('startTime').value.trim();
  const end      = document.getElementById('endTime').value.trim();

  if (!tasks) { alert('Please enter at least a few tasks!'); return; }

  const btn = document.getElementById('planBtn');
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span> Planning your day...';

  document.getElementById('emptyState').style.display = 'none';
  document.getElementById('planOutput').style.display = 'none';

  try {
    const res = await fetch('/plan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tasks, priority, start, end })
    });
    const data = await res.json();
    if (data.error) throw new Error(data.error);
    renderPlan(data);
  } catch(e) {
    alert('Error: ' + e.message);
    document.getElementById('emptyState').style.display = 'flex';
  } finally {
    btn.disabled = false;
    btn.innerHTML = '☀️ Build My Day';
  }
}

function renderPlan(p) {
  const out = document.getElementById('planOutput');
  const blocks = (p.schedule || []).map((b, i) => {
    const cls  = BLOCK_CLASS[b.block_type] || 'admin';
    const tasks = (b.tasks || []).map(t => `<li>${t}</li>`).join('');
    const tip   = b.tip ? `<div class="block-tip">💡 ${b.tip}</div>` : '';
    return `
      <div class="block ${cls} animate-in" style="animation-delay:${i*0.06}s">
        <div class="block-header">
          <span class="block-time">${b.time}</span>
          <span class="block-badge">${b.block_type}</span>
        </div>
        <div class="block-title">${b.title}</div>
        <ul class="block-tasks">${tasks}</ul>
        ${tip}
      </div>`;
  }).join('');

  const deferred = (p.deferred || []);
  const deferredHtml = deferred.length ? `
    <div class="deferred-section">
      <div class="deferred-title">⏭ Deferred to tomorrow</div>
      <ul class="deferred-tasks">
        ${deferred.map(t => `<li>${t}</li>`).join('')}
      </ul>
    </div>` : '';

  out.innerHTML = `
    <div class="plan-header animate-in">
      <div class="focus-theme">${p.focus_theme || 'Your Day'}</div>
      <div class="plan-meta">
        <span>⏱ ${p.total_hours}h scheduled</span>
        <span>📌 ${(p.schedule||[]).length} time blocks</span>
      </div>
      <div class="energy-tip">✨ ${p.energy_tip || ''}</div>
    </div>
    <div class="schedule">${blocks}</div>
    ${deferredHtml}
    <div class="summary-section animate-in">${p.summary || ''}</div>
  `;

  out.style.display = 'block';
  document.getElementById('resultsPanel').scrollTop = 0;
}
</script>
</body>
</html>"""


@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/plan", methods=["POST"])
def plan():
    data = request.get_json(force=True)
    tasks    = data.get("tasks", "").strip()
    priority = data.get("priority", "")
    start    = data.get("start", "9:00 AM")
    end      = data.get("end",   "6:00 PM")

    if not tasks:
        return jsonify({"error": "No tasks provided"}), 400

    try:
        result = generate_plan(tasks, work_start=start,
                               work_end=end, priorities=priority)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port  = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
