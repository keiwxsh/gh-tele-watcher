# gh-tele-watcher

A simple personal watcher that monitors all public GitHub activity on my account (`@keiwxsh`) and sends notifications straight to Telegram.

No VPS or dedicated server needed—it runs completely free on **GitHub Actions** every hour using the **GitHub Events API** and **Telegram Bot API**.

### How it works
1. Fetches the latest public events from `api.github.com/users/keiwxsh/events/public`.
2. Compares the event ID with `last_event.txt` so it doesn't spam duplicate alerts.
3. Sends new activity (push, create, release, etc.) straight to my Telegram bot.
4. Saves the newest event ID back to the repo.

### Setup (if you want to use it too)
1. Fork or clone this repo.
2. Create a bot via `@BotFather` and grab your `BOT_TOKEN`.
3. Get your Telegram user ID via `@userinfobot` (`CHAT_ID`).
4. Add both as repository secrets in **Settings → Secrets and variables → Actions**:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID`
5. Change `USERNAME` inside `watcher.py` to your own GitHub username.
6. Enable GitHub Actions and run the workflow manually once (or just wait for the hourly cron).

*Built purely for personal use.*
