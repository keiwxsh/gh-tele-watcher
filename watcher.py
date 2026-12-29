import os
import json
import urllib.request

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
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req)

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
        ev_type = ev["type"].replace("Event", "")
        repo = ev["repo"]["name"]
        msg = f"<b>[{ev_type}]</b> di <code>{repo}</code>\nhttps://github.com/{repo}"
        send_telegram(msg)

    with open(STATE_FILE, "w") as f:
        f.write(events[0]["id"])

if __name__ == "__main__":
    main()
