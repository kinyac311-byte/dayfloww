"""
DayFlow — AI Daily Planner
Core planning engine powered by Claude (Anthropic)
"""

import anthropic
import json
import re

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from environment

SYSTEM_PROMPT = """You are DayFlow, an expert AI productivity coach and daily planner.
Your job is to take a user's raw list of tasks, priorities, and available time, then produce
a smart, realistic, time-blocked daily schedule optimised for focus and energy management.

Rules:
- Respect human energy rhythms: deep work in the morning, admin/meetings midday, light tasks late afternoon
- Group similar tasks to reduce context switching
- Build in short breaks (5-10 min) every 90 minutes
- Never schedule more than 8 hours of work
- Be specific with time slots (e.g., 9:00 AM – 10:30 AM)
- Add a motivational "focus theme" for the day

Respond ONLY with valid JSON — no markdown fences, no text outside the JSON.

Schema:
{
  "focus_theme": "<one punchy motivational theme for the day, e.g. 'Deep Work & Delivery'>",
  "total_hours": <number, e.g. 6.5>,
  "energy_tip": "<one practical energy management tip for today>",
  "schedule": [
    {
      "time": "<e.g. 9:00 AM – 10:30 AM>",
      "block_type": "<Deep Work | Admin | Meeting | Break | Personal>",
      "title": "<short title>",
      "tasks": ["<task 1>", "<task 2>"],
      "tip": "<optional micro-tip for this block>"
    }
  ],
  "deferred": ["<task that didn't fit today and should move to tomorrow>"],
  "summary": "<2-sentence wrap-up of the plan>"
}"""


def generate_plan(tasks: str, work_start: str = "9:00 AM",
                  work_end: str = "6:00 PM", priorities: str = "") -> dict:
    """
    Generate a daily schedule from raw task input.

    Args:
        tasks:       Raw task list (one per line or comma-separated)
        work_start:  Start of working day, e.g. "9:00 AM"
        work_end:    End of working day, e.g. "6:00 PM"
        priorities:  Optional high-priority tasks the user wants done first

    Returns:
        Parsed dict matching the schema above
    """
    user_prompt = (
        f"Work hours: {work_start} to {work_end}\n"
        f"Priority tasks (must be done today): {priorities or 'none specified'}\n\n"
        f"Task list:\n{tasks}\n\n"
        "Please build my optimal daily schedule."
    )

    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=2048,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    raw = message.content[0].text.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    return json.loads(raw)


def print_plan(plan: dict) -> None:
    """Pretty-print a plan to the terminal."""
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    CYAN   = "\033[96m"
    YELLOW = "\033[93m"
    GREEN  = "\033[92m"
    BLUE   = "\033[94m"
    MAGENTA= "\033[95m"

    BLOCK_COLORS = {
        "Deep Work": CYAN,
        "Admin":     YELLOW,
        "Meeting":   MAGENTA,
        "Break":     GREEN,
        "Personal":  BLUE,
    }

    print(f"\n{'═'*60}")
    print(f"  ☀  DayFlow — Your AI Daily Plan")
    print(f"{'═'*60}")
    print(f"\n  {BOLD}Focus Theme:{RESET} {plan.get('focus_theme','')}")
    print(f"  {BOLD}Total Hours:{RESET} {plan.get('total_hours','')}h scheduled")
    print(f"  {BOLD}Energy Tip:{RESET}  {plan.get('energy_tip','')}\n")
    print(f"  {'─'*56}")

    for block in plan.get("schedule", []):
        btype = block.get("block_type", "")
        color = BLOCK_COLORS.get(btype, RESET)
        print(f"\n  {color}{BOLD}{block['time']}{RESET}")
        print(f"  {color}[{btype}]{RESET} {BOLD}{block['title']}{RESET}")
        for task in block.get("tasks", []):
            print(f"    • {task}")
        if block.get("tip"):
            print(f"    💡 {block['tip']}")

    deferred = plan.get("deferred", [])
    if deferred:
        print(f"\n  {'─'*56}")
        print(f"\n  {YELLOW}⏭  Deferred to tomorrow:{RESET}")
        for t in deferred:
            print(f"    • {t}")

    print(f"\n  {'─'*56}")
    print(f"\n  {plan.get('summary','')}")
    print(f"\n{'═'*60}\n")


# ── CLI entry point ────────────────────────────────────────────────────────
if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="DayFlow — AI daily planner")
    parser.add_argument("input", nargs="?", help="File with task list (default: stdin)")
    parser.add_argument("--start", default="9:00 AM", help="Work start time")
    parser.add_argument("--end",   default="6:00 PM", help="Work end time")
    parser.add_argument("--priority", default="", help="Comma-separated high-priority tasks")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    if args.input:
        with open(args.input, "r") as f:
            tasks = f.read()
    else:
        tasks = sys.stdin.read()

    if not tasks.strip():
        print("Error: no tasks provided.", file=sys.stderr)
        sys.exit(1)

    plan = generate_plan(tasks, work_start=args.start,
                         work_end=args.end, priorities=args.priority)

    if args.json:
        print(json.dumps(plan, indent=2))
    else:
        print_plan(plan)
