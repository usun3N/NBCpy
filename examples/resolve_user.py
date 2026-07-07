from __future__ import annotations

from nbcpy import NaanbuCoinClient


def main() -> None:
    with NaanbuCoinClient.from_env() as client:
        user = client.resolve_user_by_discord_id("423662596533518358")
        data = user["data"]
        print(f"{data['username']} ({data['user_id']})")


if __name__ == "__main__":
    main()
