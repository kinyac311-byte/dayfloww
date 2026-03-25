# ☀️ DayFlow — AI Daily Planner

DayFlow is a full-stack productivity app powered by **Claude AI** that transforms your raw task list into a smart, time-blocked daily schedule — optimised for energy, focus, and flow.

Built with **Claude (Anthropic)**, **Python**, and **Flask**.

---

## ✨ Features

- 🧠 **AI-powered scheduling** — Claude analyses your tasks and builds an optimal day
- ⚡ **Energy-aware planning** — deep work in the morning, admin midday, light tasks later
- 🎯 **Priority handling** — mark must-do tasks and they get scheduled first
- ⏱ **Smart time-blocking** — automatic breaks every 90 minutes
- 📋 **MITRE-style block types** — Deep Work, Admin, Meeting, Break, Personal
- 💻 **Beautiful web UI** — warm, paper-inspired dashboard
- 🖥️ **CLI mode** — pipe task files directly in the terminal
- 📦 **3 sample day presets** — Developer, Student, Manager

---

## 📁 Project Structure

```
dailyplanner/
├── app.py               # Flask web app + dashboard UI
├── src/
│   └── planner.py       # Claude AI planning engine
├── samples/
│   ├── developer_day.txt
│   └── student_day.txt
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/<your-username>/dayflow.git
cd dayflow
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your API key

```bash
cp .env.example .env
# Edit .env and paste your Anthropic API key
```

Get a free key at → [https://console.anthropic.com](https://console.anthropic.com)

---

## 🖥️ Usage

### Web Dashboard

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000) — paste your tasks, set your hours, and click **"Build My Day"**.

### CLI Mode

```bash
# Analyse a task file
python src/planner.py samples/developer_day.txt --start "8:00 AM" --end "5:00 PM"

# Pipe from stdin
echo "Write report\nTeam meeting\nGym\nReply emails" | python src/planner.py

# Get raw JSON
python src/planner.py samples/student_day.txt --json
```

---

## 📸 Sample Output

```
══════════════════════════════════════════════════════════
  ☀  DayFlow — Your AI Daily Plan
══════════════════════════════════════════════════════════

  Focus Theme: Deep Work & Delivery
  Total Hours: 7.5h scheduled
  Energy Tip:  Tackle your hardest task within the first 90 minutes.

  9:00 AM – 10:30 AM
  [Deep Work] Fix Authentication Bug
    • Reproduce and isolate the login issue
    • Write failing test cases
    💡 Close Slack and all notifications for this block.

  10:30 AM – 10:40 AM
  [Break] Rest & Recharge

  10:40 AM – 12:00 PM
  [Deep Work] Unit Tests & Code Review
    • Write tests for payment module
    • Review teammate's PR
══════════════════════════════════════════════════════════
```

---

## 🛠️ Built With

| Tool | Purpose |
|------|---------|
| [Anthropic Claude](https://anthropic.com) | AI scheduling engine |
| [Flask](https://flask.palletsprojects.com) | Web server & API |
| Python 3.9+ | Runtime |

---

## 📄 License

MIT — free to use, modify, and distribute.

---

*Built for the AI Showcase — demonstrating how LLMs can augment everyday human productivity.*
