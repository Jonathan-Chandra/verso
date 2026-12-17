import argparse
from .app import create_app


def main() -> None:
    parser = argparse.ArgumentParser(description="Verso backend")
    parser.add_argument("--port", type=int, required=True, help="Port to run the server on")
    args = parser.parse_args()
    print(f"Starting Verso backend on port {args.port}...")
    app = create_app()
    app.run(host="127.0.0.1", port=args.port, single_process=True)