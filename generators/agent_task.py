import random
from generators.common import apply_style, EXECUTION_BY_SUBTASK, TOOL_BY_SUBTASK

def generate(target_count=250):
    samples = []
    
    actions_single = [
        "send an email to {name} about {topic}",
        "create a new file named {file}",
        "turn on the smart lamp in the {room}",
        "run the hitungDiskon function in the terminal",
        "add task {topic} to my todo list",
        "turn off the AC in the {room}",
        "delete server activity logs in folder {file}",
        "turn off the power switch in the {room}",
        "create a backup folder named {room}"
    ]
    
    actions_multi = [
        "please find overdue invoices in stripe and send email reminder to client",
        "read sales data from file {file} then create a sales chart summary and send to slack team",
        "monitor server temperature via API every 5 minutes; if it is above 80 degrees, terminate the instance",
        "find file {file} across all backup servers, compress it into a zip, and upload to dropbox",
        "pull all new github repository data, run a linter audit, and send the report to the manager's email",
        "monitor database disk space every hour; if remaining space is under 10%, clean old log tables and send Telegram alert"
    ]
    
    names = ["Budi", "Siti", "Andi", "Dewi", "Rian", "Eko", "Wati"]
    topics = ["meeting schedule", "weekly report", "bug ticket #102", "payment invoice", "server purchase"]
    files = ["data.xlsx", "report.pdf", "main.py", "config.json", "index.html", "backup.sql"]
    rooms = ["bedroom", "living room", "kitchen", "office", "bathroom", "server room"]

    # Subtask: AGENT_SINGLE
    sub_samples = []
    seen = set()
    attempts = 0
    while len(sub_samples) < target_count and attempts < 3000:
        attempts += 1
        tpl = random.choice(actions_single)
        prompt = tpl.format(
            name=random.choice(names),
            topic=random.choice(topics),
            file=random.choice(files),
            room=random.choice(rooms)
        )
        if prompt not in seen:
            seen.add(prompt)
            sub_samples.append({
                "prompt": apply_style(prompt),
                "task": "AGENT_TASK",
                "sub_task": "AGENT_SINGLE",
                "tool": TOOL_BY_SUBTASK["AGENT_SINGLE"],
                "difficulty": random.choice(["EASY", "MEDIUM"]),
                "execution": EXECUTION_BY_SUBTASK["AGENT_SINGLE"]
            })
    samples.extend(sub_samples)

    # Subtask: AGENT_MULTI
    sub_samples = []
    seen = set()
    attempts = 0
    while len(sub_samples) < target_count and attempts < 3000:
        attempts += 1
        tpl = random.choice(actions_multi)
        prompt = tpl.format(
            file=random.choice(files),
            room=random.choice(rooms)
        )
        if prompt not in seen:
            seen.add(prompt)
            sub_samples.append({
                "prompt": apply_style(prompt),
                "task": "AGENT_TASK",
                "sub_task": "AGENT_MULTI",
                "tool": TOOL_BY_SUBTASK["AGENT_MULTI"],
                "difficulty": random.choice(["MEDIUM", "HARD"]),
                "execution": EXECUTION_BY_SUBTASK["AGENT_MULTI"]
            })
    samples.extend(sub_samples)

    return samples
