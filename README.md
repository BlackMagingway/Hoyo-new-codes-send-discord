# HoYoverse code notifier

Checks the Ennead HoYoverse API for new active redemption codes every 15 minutes and posts them to a Discord channel.

## Setup

Create a repository secret named `DISCORD_WEBHOOK_URL` under Settings → Secrets and variables → Actions. Use a newly created Discord webhook URL and never put it in source code.

Create a repository variable named `GAME` in the same settings area. Supported values are `genshin`, `starrail`, `zenless`, `honkai`, `themis`, and `petitplanet`.

In Settings → Actions → General → Workflow permissions, allow read and write access to repository contents. Enable the workflow in the Actions tab if prompted, then run Check HoYoverse redemption codes once manually or wait for the next scheduled run.

The schedule runs at 0, 15 and 45 minutes past each hour (UTC), which is a 15-minute interval. GitHub may delay scheduled runs during busy periods.

`GAME` selects the API endpoint. The first successful run for each game records its currently active codes as a baseline and does not send notifications for them. Later runs notify only codes newly appearing in that game's active-code list. Seen codes are stored separately per game, and the workflow commits the state file to the repository so notifications are not repeated between runs.

## API and redemption pages

API endpoint: `https://api.ennead.cc/mihoyo/<GAME>/codes`

The notification includes the matching game's redemption page when available:

| `GAME` value | Game | Redemption URL |
| --- | --- | --- |
| `genshin` | Genshin Impact | `https://genshin.hoyoverse.com/ja/gift?code=<CODE>` |
| `starrail` | Honkai: Star Rail | `https://hsr.hoyoverse.com/gift?code=<CODE>` |
| `zenless` | Zenless Zone Zero (ZZZ) | `https://zenless.hoyoverse.com/redemption?code=<CODE>` |
| `honkai` | Honkai Impact 3rd (HI3) | No redemption URL |
| `themis` | Tears of Themis (ToT) | `https://tot.hoyoverse.com/gift/?code=<CODE>` |
| `petitplanet` | Petit Planet | `https://planet.hoyoverse.com/ja-jp/redeem?code=<CODE>` |

The script uses Python's standard library; no dependency installation is needed.
