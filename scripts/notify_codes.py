import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


API_BASE_URL = "https://api.ennead.cc/mihoyo"
STATE_PATH = Path(__file__).resolve().parents[1] / "data" / "seen_active_codes.json"
DISCORD_CONTENT_LIMIT = 1900
GAMES = {
        "genshin": "原神",
        "starrail": "崩壊：スターレイル",
        "zenless": "ゼンレスゾーンゼロ",
        "honkai": "崩壊3rd",
        "themis": "未定事件簿",
        "petitplanet": "Petit Planet",
}
REDEEM_URLS = {
        "genshin": "https://genshin.hoyoverse.com/ja/gift?code=",
        "starrail": "https://hsr.hoyoverse.com/gift?code=",
        "zenless": "https://zenless.hoyoverse.com/redemption?code=",
        "honkai": None,
        "themis": "https://tot.hoyoverse.com/gift/?code=",
        "petitplanet": "https://planet.hoyoverse.com/ja-jp/redeem?code=",
}


def get_game():
        game = os.environ.get("GAME", "").strip().lower()
        if game not in GAMES:
                    supported_games = ", ".join(sorted(GAMES))
                    raise ValueError(
                        f"Set the GitHub Actions variable GAME to one of: {supported_games}"
                    )
                return game


def fetch_active_codes(game):
        request = Request(
            f"{API_BASE_URL}/{quote(game, safe='')}/codes",
            headers={
                            "Accept": "application/json",
                            "User-Agent": "HoyoCodeNotifier/1.0",
            },
)
    with urlopen(request, timeout=20) as response:
                payload = json.load(response)

    active = payload.get("active")
    if not isinstance(active, list):
                raise ValueError("API response is missing an active-code list")

    codes = {}
    for item in active:
                if not isinstance(item, dict) or not isinstance(item.get("code"), str):
                                raise ValueError("API response contains an invalid active code")
                            code = item["code"].strip()
        if not code:
                        raise ValueError("API response contains an empty active code")
                    rewards = item.get("rewards", [])
        if not isinstance(rewards, list) or not all(
                        isinstance(reward, str) for reward in rewards
        ):
                        raise ValueError(f"API response contains invalid rewards for {code}")
                    codes[code] = rewards
    return codes


def load_seen_codes():
        try:
                    state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
        except FileNotFoundError:
        return {}

    games = state.get("games")
    if not isinstance(games, dict):
                raise ValueError("State file has an invalid games object")

    seen_codes = {}
    for game, codes in games.items():
                if game not in GAMES or not isinstance(codes, list) or not all(
                    isinstance(code, str) for code in codes
    ):
                    raise ValueError(f"State file has invalid codes for {game}")
                seen_codes[game] = set(codes)
    return seen_codes


def save_seen_codes(games):
        STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(
                {
                                "games": {
                                                    game: sorted(codes)
                                                    for game, codes in sorted(games.items())
                                }
                },
                ensure_ascii=False,
                indent=2,
    )
    with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", dir=STATE_PATH.parent, delete=False
    ) as temporary_file:
                temporary_file.write(content + "\n")
        temporary_path = Path(temporary_file.name)
    temporary_path.replace(STATE_PATH)


def notification_text(game, code, rewards):
        reward_text = ", ".join(rewards) if rewards else "報酬情報なし"
    lines = [
                f"新しい{GAMES[game]}の交換コード: `{code}`",
                f"報酬: {reward_text}",
    ]
    redeem_url = REDEEM_URLS[game]
    if redeem_url is not None:
                lines.append(f"交換ページ: {redeem_url}{quote(code, safe='')}")
    return "\n".join(lines)


def send_notification(webhook_url, content):
        body = json.dumps(
                    {"content": content, "allowed_mentions": {"parse": []}},
                    ensure_ascii=False,
        ).encode("utf-8")
    request = Request(
                webhook_url,
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
    )
    with urlopen(request, timeout=20) as response:
                if response.status not in (200, 204):
                                raise RuntimeError(f"Discord webhook returned HTTP {response.status}")


def main():
        game = get_game()
    active_codes = fetch_active_codes(game)
    seen_by_game = load_seen_codes()

    if game not in seen_by_game:
                seen_by_game[game] = set(active_codes)
        save_seen_codes(seen_by_game)
        print(f"Initialized {game} baseline with {len(active_codes)} active codes.")
        return

    seen_codes = seen_by_game[game]
    new_codes = sorted(set(active_codes) - seen_codes)
    if not new_codes:
                print("No new active codes.")
        return

    webhook_url = os.environ.get("DISCORD_WEBHOOK_URL")
    if not webhook_url:
                raise RuntimeError("DISCORD_WEBHOOK_URL is not set")

    for code in new_codes:
                message = notification_text(game, code, active_codes[code])
        if len(message) > DISCORD_CONTENT_LIMIT:
                        raise ValueError(f"Notification for {code} exceeds Discord's message limit")
                    send_notification(webhook_url, message)
        seen_codes.add(code)
        save_seen_codes(seen_by_game)
        print(f"Notified Discord about {code}.")


if __name__ == "__main__":
        try:
                    main()
        except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace").strip()
        print(
                        f"HTTP {error.code} from {error.url}: {detail or error.reason}",
                        file=sys.stderr,
        )
        raise
except URLError as error:
        print(f"Request failed: {error}", file=sys.stderr)
        raise
