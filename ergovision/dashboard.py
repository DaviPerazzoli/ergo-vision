import argparse
import threading
import webbrowser

import uvicorn

from ergovision.dashboard_app.app import create_app
from ergovision.paths import DASHBOARD_URL, HOST, PORT
from ergovision.seed import seed_mock_if_empty
from ergovision.storage.db import Store


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Dashboard local do ErgoVision")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--db", default=None)
    args = parser.parse_args(argv)
    store = Store(args.db) if args.db else Store()
    seed_mock_if_empty(store)
    db_path = store.path
    store.close()
    app = create_app(db_path)
    if not args.no_browser:
        threading.Timer(0.8, lambda: webbrowser.open(DASHBOARD_URL)).start()
    uvicorn.run(app, host=HOST, port=PORT, log_level="info")


if __name__ == "__main__":
    main()
