"""Run one command and keep a gzip receipt of it: python scripts/receipt.py <receipt.json.gz> [--input path ...] -- <cmd ...>."""
import os
import sys

import common
from prt.integrity import run_with_receipt


def main(argv):
    sep = argv.index("--")
    receipt, opts, cmd = argv[0], argv[1:sep], argv[sep + 1:]
    inputs = [opts[i + 1] for i, o in enumerate(opts) if o == "--input"]
    rec = run_with_receipt(cmd, receipt, cwd=os.getcwd(), timeout=6 * 3600, inputs=inputs)
    sys.stdout.write(rec["stdout"])
    sys.stderr.write(rec["stderr"])
    print(f"[receipt] {receipt} returncode={rec['returncode']} seconds={rec['seconds']}")
    return 1 if rec["returncode"] != 0 else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
