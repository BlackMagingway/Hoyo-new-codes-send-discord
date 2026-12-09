# HoYoverse code notifier

Checks the Ennead HoYoverse API for new active redemption codes every 15 minutes and posts them to a Discord channel.

## Setup

1. Add the workflow and script files in this repository.
2. In **Settings → Secrets and variables → Actions → New repository secret**, add `DISCORD_WEBHOOK_URL` with a newly created Discord webhook URL. Do not put the URL in source code or commit it.
3. In **Settings → Secrets and variables → Actions → Variables → New repository variable**, add `GAME` with one supported game slug:
   - `genshin`
   - `starrail`
   - `zenless`
   - `honkai`
   - `themis`
   - `petitplanet`
4. In **Settings → Actions → General → Workflow permissions**, allow read and write access to repository contents.
5. In the **Actions** tab, enable workflows if prompted. Run **Check HoYoverse redemption codes** once manually, or wait for the next scheduled run.

The schedule runs at 7, 22, 37, and 52 minutes past each hour (UTC), which is a 15-minute interval. GitHub may delay scheduled runs during busy periods.

`GAME` must be set to one of the slugs above; the value selects the API endpoint. The first successful run for each game records its currently active codes as a baseline and does not send notifications for them. Later runs notify only codes newly appearing in that game's active-code list. Seen codes are stored separately per game, and the workflow commits the small state file to the repository so notifications are not repeated between runs.

## API and redemption page

- API: `https://api.ennead.cc/mihoyo/<GAME>/codes`
- Redemption page: `https://planet.hoyoverse.com/ja-jp/redeem?code=<CODE>`

The script uses Python's standard library; no dependency installation is needed.
