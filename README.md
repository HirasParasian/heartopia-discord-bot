# Heartopia Discord News Bot

A lightweight, no-server Discord webhook notifier using Google News RSS and GitHub Actions.

## Setup (about 5–10 minutes)

1. In Discord, open your target text channel → **Edit Channel → Integrations → Webhooks → New Webhook**. Copy the webhook URL. **Keep it secret.**
2. Create a **new GitHub repository** (preferably private). Upload `bot.py`, `.github/workflows/heartopia.yml`, and this README **preserving the folder structure**. The workflow is in a hidden `.github` folder; the easiest upload is via Git on your computer.
3. In GitHub, open **Settings → Secrets and variables → Actions → New repository secret**. Name it `DISCORD_WEBHOOK_URL` and paste the Discord URL as its value.
4. Open **Actions → Heartopia Discord Updates → Run workflow**. The **first run only records existing news**; it won't spam old stories.
5. The bot checks automatically around every 30 minutes (GitHub scheduled runs can be delayed). New items will be posted in your Discord channel.

### Upload using Git (recommended)

```bash
git init
git add .
git commit -m "Add Heartopia Discord bot"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

Create the empty repo on GitHub first. If your repository uses branch protection, automatic history commits may fail; allow GitHub Actions to write to the branch or use an unprotected branch.

## What it does / limitations

- Watches English-language Google News RSS search results for Heartopia game updates, events, redeem codes and maintenance.
- Labels news by keyword, links to its original coverage, and prevents repeats via `seen.json`.
- It **does not directly monitor all official Discord/X posts**; some updates may be missing or delayed, and third-party articles may be inaccurate. Always verify redeem codes and maintenance details at official sources.
- First run does not post existing articles. Each later run posts at most 8 newly discovered items.
- Uses free GitHub Actions minutes subject to GitHub plan limits and usage policies.
- Never put the Discord webhook URL in source code or in chat.
