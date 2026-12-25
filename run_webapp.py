"""Start the STLC AI Agent web application (localhost).

Usage:
    python run_webapp.py            # http://localhost:8000
    python run_webapp.py --port 8080
"""

from __future__ import annotations

import argparse
import logging
import sys
import threading
import webbrowser
from datetime import datetime
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import uvicorn  # noqa: E402

from stlc_agent.webapp.app import create_app  # noqa: E402


def _configure_engine_logging() -> None:
    """Engine stage timings (extraction/quality/feasibility/testability,
    elapsed seconds) go to logs/webapp_engine.log so slow runs can be
    diagnosed without the console."""
    log_dir = Path(__file__).resolve().parent / "logs"
    log_dir.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    handler = logging.FileHandler(log_dir / f"webapp_engine_{stamp}.log", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(name)s %(message)s"))
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(handler)


def main() -> int:
    parser = argparse.ArgumentParser(description="STLC AI Agent web application")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--no-browser", action="store_true", help="do not auto-open the browser")
    args = parser.parse_args()

    _configure_engine_logging()
    application = create_app()
    url = f"http://localhost:{args.port}"
    print()
    print("=" * 62)
    print("  STLC AI Agent  -  Phase 1: Requirement Analysis")
    print(f"  Open {url} in your browser")
    print("  Press Ctrl+C to stop")
    print("=" * 62)
    print()
    if not args.no_browser:
        threading.Timer(1.5, webbrowser.open, args=(url,)).start()
    uvicorn.run(application, host=args.host, port=args.port, log_level="warning")
    return 0


if __name__ == "__main__":
    sys.exit(main())
