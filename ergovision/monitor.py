import argparse

from ergovision.capture.camera import CameraError
from ergovision.monitor_ui.loop import run_monitor
from ergovision.storage.db import Store


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Monitor postural do ErgoVision")
    parser.add_argument("--user", default=None, help="slug: mock ou davi")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--db", default=None)
    args = parser.parse_args(argv)
    store = Store(args.db) if args.db else Store()
    try:
        slug = args.user or _prompt_user(store)
        store.user_by_slug(slug)
    finally:
        store.close()
    try:
        return run_monitor(slug, args.db, args.camera)
    except CameraError as exc:
        print(exc)
        return 1


def _prompt_user(store: Store) -> str:
    users = store.list_users()
    print("Quem está na frente da câmera?")
    for index, user in enumerate(users, start=1):
        print(f"  {index}. {user['display_name']}")
    while True:
        raw = input("> ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(users):
            return users[int(raw) - 1]["slug"]
        print("Escolha um número da lista.")


if __name__ == "__main__":
    raise SystemExit(main())
