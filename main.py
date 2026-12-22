"""Sandbox entrypoint for predicted-crypto-race-02.

The grader runs this offline. Its only job is to copy the bind-by-receipt
file PREDICTED.json, shipped at the repository root, into the output
directory the scorer reads. Live trading happens outside the sandbox in
python/bot.py against api.predicted.gg.
"""

import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "PREDICTED.json")
    if not os.path.exists(source):
        # In the grader the repository is mounted at /bot.
        source = "/bot/PREDICTED.json"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(source, os.path.join(out_dir, "PREDICTED.json"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
