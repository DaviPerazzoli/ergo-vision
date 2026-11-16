import argparse

from ergovision.capture.camera import CameraError
from ergovision.monitor_ui.loop import run_monitor
from ergovision.storage.db import Store


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Monitor postural do ErgoVision")
    parser.add_argument("--user", default=None, help="slug do usuário")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--db", default=None)
    notify_group = parser.add_mutually_exclusive_group()
    notify_group.add_argument(
        "--notify",
        dest="notify",
        action="store_true",
        help="enviar notificação silenciosa nos alertas",
    )
    notify_group.add_argument(
        "--no-notify",
        dest="notify",
        action="store_false",
        help="não enviar notificação do sistema (padrão)",
    )
    parser.set_defaults(notify=False)
    args = parser.parse_args(argv)
    if not args.user:
        print("Informe --user <slug>. A escolha do usuário é feita na dashboard.")
        return 2
    store = Store(args.db) if args.db else Store()
    try:
        store.user_by_slug(args.user)
    finally:
        store.close()
    try:
        return run_monitor(args.user, args.db, args.camera, notify=args.notify)
    except CameraError as exc:
        print(exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
