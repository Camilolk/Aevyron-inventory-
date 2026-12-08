"""Create a consistent SQLite snapshot without stopping the service."""
import argparse
import os
import sqlite3
from pathlib import Path
from .main import DB_PATH

def backup(destination):
    target = Path(destination)
    if target.resolve() == Path(DB_PATH).resolve():
        raise ValueError("Destination must differ from source")
    fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    try:
        with sqlite3.connect(str(Path(DB_PATH).resolve().as_uri())+"?mode=ro", uri=True) as source:
            with sqlite3.connect(target) as output:
                source.backup(output)
                if output.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise RuntimeError("Backup integrity check failed")
    except Exception:
        target.unlink(missing_ok=True)
        raise

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("destination")
    backup(parser.parse_args().destination)
