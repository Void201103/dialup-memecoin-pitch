#!/usr/bin/env python3
"""One-Line Memecoin Pitch -- $DIALUP.

Writes one line pitching DIALUP, a memecoin that connects at 56k: every
buy takes four minutes, screams the whole way, and drops if someone picks
up the phone. The joke is the coin taking itself seriously -- a straight-
face spec sheet for a connection nobody would ever want.

Usage: python3 main.py [--out PATH]
Writes the line (plus a trailing newline) to /output/entry.txt by
default, or to --out when given. Prints the line to stdout.
Deterministic: same bytes on every run.
"""

import argparse
import hashlib
import os
import sys

ENTRY = (
    "$DIALUP \u2014 the first coin that connects at 56k: every buy takes "
    "four minutes, screams the whole way, and drops if someone picks up "
    "the phone."
)

# sha256 of the exact bytes written to the output file (line + newline).
ENTRY_SHA256 = "1947dfd094454b80bf027aaa897bf388f12a9c1aaf0fd8c06c829154c2a48ca5"


def main() -> int:
    parser = argparse.ArgumentParser(description="Write the $DIALUP pitch.")
    parser.add_argument(
        "--out", default="/output/entry.txt", help="output file path"
    )
    parser.add_argument(
        "--verify", action="store_true",
        help="read the written file back and check it against the pinned sha256",
    )
    parser.add_argument(
        "--check", action="store_true",
        help="validate the entry (one line, <=160 chars, no trailing whitespace) and report its length",
    )
    args = parser.parse_args()

    if len(ENTRY) > 160:
        print(f"entry too long: {len(ENTRY)} chars", file=sys.stderr)
        return 1
    if "\n" in ENTRY or "\r" in ENTRY:
        print("entry must be exactly one line", file=sys.stderr)
        return 1

    if args.check:
        if ENTRY != ENTRY.rstrip():
            print("entry has trailing whitespace", file=sys.stderr)
            return 1
        if ENTRY != ENTRY.strip():
            print("entry has leading whitespace", file=sys.stderr)
            return 1
        print(f"entry OK: {len(ENTRY)} chars", file=sys.stderr)

    data = (ENTRY + "\n").encode("utf-8")
    digest = hashlib.sha256(data).hexdigest()
    if digest != ENTRY_SHA256:
        print(
            f"self-check failed: sha256 {digest} != pinned {ENTRY_SHA256}",
            file=sys.stderr,
        )
        return 1

    out_dir = os.path.dirname(os.path.abspath(args.out))
    if out_dir:
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError:
            # Sandbox without a writable /output: fall back to ./entry.txt.
            args.out = os.path.join(os.getcwd(), "entry.txt")
            out_dir = os.getcwd()
    try:
        with open(args.out, "wb") as f:
            f.write(data)
    except OSError:
        fallback = os.path.join(os.getcwd(), "entry.txt")
        with open(fallback, "wb") as f:
            f.write(data)
        print(f"wrote entry to fallback {fallback}", file=sys.stderr)

    if args.verify:
        verify_path = args.out if os.path.exists(args.out) else os.path.join(
            os.getcwd(), "entry.txt"
        )
        with open(verify_path, "rb") as f:
            written = f.read()
        if hashlib.sha256(written).hexdigest() != ENTRY_SHA256:
            print("verify failed: written bytes differ", file=sys.stderr)
            return 1
        print(f"verified: {verify_path} matches pinned sha256", file=sys.stderr)

    print(ENTRY)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
