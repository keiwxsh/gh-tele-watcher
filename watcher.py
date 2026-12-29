import os
import json
import html
import urllib.request
import urllib.error

USERNAME = "keiwxsh"
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
STATE_FILE = "last_event.txt"

def get_latest_events():
    url = f"https://api.github.com/users/{USERNAME}/events/public"
    req = urllib.request.Request(url, headers={"User-Agent": "keiwxsh-watcher"})
    with urllib.request.urlopen(req) as res:
        return json.loads(res.read().decode())

def send_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = json.dumps({
        "chat_id": CHAT_ID.strip(),
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req)
    except urllib.error.HTTPError as e:
        print("Telegram API Error:", e.read().decode())
        raise

def format_event(ev):
    ev_type = ev["type"].replace("Event", "")
    repo = ev["repo"]["name"]
    payload = ev.get("payload", {})
    msg = f"<b>[{ev_type}]</b> di <code>{repo}</code>"

    if ev_type == "Push":
        branch = payload.get("ref", "").replace("refs/heads/", "")
        if branch:
            msg += f" (<code>{html.escape(branch)}</code>)"
        commits = payload.get("commits", [])
        for c in commits[:3]:  # max 3 commit per notif biar nggak kepanjangan
            commit_msg = html.escape(c.get("message", "").splitlines()[0])
            msg += f"\n• {commit_msg}"
        if len(commits) > 3:
            msg += f"\n• <i>...dan {len(commits) - 3} commit lainnya</i>"
    elif ev_type == "Create":
        ref_type = payload.get("ref_type", "")
        ref = payload.get("ref") or ""
        if ref:
            msg += f"\n• New {ref_type}: <code>{html.escape(ref)}</code>"
    elif ev_type == "Release":
        tag = payload.get("release", {}).get("tag_name", "")
        if tag:
            msg += f"\n• Tag: <code>{html.escape(tag)}</code>"

    msg += f"\nhttps://github.com/{repo}"
    return msg

def main():
    events = get_latest_events()
    if not events:
        return

    last_id = ""
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            last_id = f.read().strip()

    new_events = []
    for ev in events:
        if ev["id"] == last_id:
            break
        new_events.append(ev)

    if not new_events:
        return

    for ev in reversed(new_events[:5]):
        send_telegram(format_event(ev))

    with open(STATE_FILE, "w") as f:
        f.write(events[0]["id"])

if __name__ == "__main__":
    main()
