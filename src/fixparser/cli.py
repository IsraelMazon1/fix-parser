# src/fixparser/cli.py
import sys, json
from .fix_parser import loads, FixParseError, FixValidationError

def main():
    data = sys.stdin.read()
    if not data:
        print("Usage: type file.fix | fixcli", file=sys.stderr)
        sys.exit(1)

    for line in data.splitlines():
        s = line.strip()
        if not s:
            continue
        # Lots of sample lines omit the final delimiter; add one if missing.
        if not (s.endswith("|") or s.endswith("\x01")):
            s += "|"
        try:
            msg = loads(s)
            print(json.dumps(msg.to_dict()))
        except (FixParseError, FixValidationError) as e:
            print(json.dumps({"error": str(e), "raw": s}), file=sys.stderr)
