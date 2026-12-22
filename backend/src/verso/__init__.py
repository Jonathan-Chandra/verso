import argparse
import threading
from pathlib import Path

from verso.app import create_app
from verso.host.watchdog import exit_when_parent_dies


def main() -> None:
    parser = argparse.ArgumentParser(description="Verso backend")
    parser.add_argument("--port", type=int, required=True, help="Port to run the server on")
    parser.add_argument("--db-path", type=Path, required=True, help="Path to the database file")
    args = parser.parse_args()
    print(f"Starting Verso backend on port {args.port}...")
    app = create_app(args.db_path)
    threading.Thread(target=exit_when_parent_dies, daemon=True).start()
    app.run(host="127.0.0.1", port=args.port, single_process=True)
