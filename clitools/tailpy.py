#!/usr/bin/env python3
"""
tailpy - простий та розширений варіант unix tail
Команда після встановлення буде доступна як `tailpy` (або інша назва, змінюється в pyproject.toml).
Підтримує: -n, -c, -f (follow), -r (reverse), --quiet/--verbose, читання stdin та кілька файлів.
"""

import argparse
import sys
import time
from typing import Iterable, List, Optional

def read_lines_from_file(file_path: Optional[str]) -> List[str]:
    if file_path is None or file_path == "-":
        return sys.stdin.read().splitlines()
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        return f.read().splitlines()

def tail_lines(lines: List[str], n: int) -> List[str]:
    if n >= 0:
        return lines[-n:] if n != 0 else []
    # negative n considered as everything except last |n|
    return lines[:len(lines)+n]

def tail_bytes_from_text(text_lines: List[str], num_bytes: int) -> List[str]:
    joined = "\n".join(text_lines)
    b = joined.encode("utf-8")
    sel = b[-num_bytes:] if num_bytes > 0 else b''
    try:
        s = sel.decode("utf-8", errors="replace")
    except Exception:
        s = sel.decode("utf-8", errors="replace")
    return s.splitlines()

def follow_file(path: str, sleep_sec: float = 0.5):
    # simple follow: seek end and print appended lines
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            f.seek(0, 2)
            while True:
                line = f.readline()
                if line:
                    print(line, end="")
                    sys.stdout.flush()
                else:
                    time.sleep(sleep_sec)
    except KeyboardInterrupt:
        return

def print_file_header(name: str, multiple: bool, quiet: bool):
    if multiple and not quiet:
        print(f"==> {name} <==")

def build_argparser():
    p = argparse.ArgumentParser(prog="tailpy", description="tailpy — tail-like cli tool with extra options")
    p.add_argument("files", nargs="*", help="files to read (use - or no files to read stdin). If none given, read stdin", default=[])
    group = p.add_mutually_exclusive_group()
    group.add_argument("-n", "--lines", type=int, default=10, help="output the last NUM lines (default 10). Use negative to show all but last N.")
    group.add_argument("-c", "--bytes", type=int, help="output the last NUM bytes")
    p.add_argument("-f", "--follow", action="store_true", help="output appended data as the file grows (follow)")
    p.add_argument("-r", "--reverse", action="store_true", help="print lines in reverse order")
    p.add_argument("-q", "--quiet", "--silent", action="store_true", dest="quiet", help="never print headers")
    p.add_argument("-v", "--verbose", action="store_true", help="always print headers")
    p.add_argument("--skip", type=int, default=0, help="skip first N lines of each file before taking tail")
    p.add_argument("--grep", type=str, help="filter output lines by substring (case-sensitive)")
    p.add_argument("--ignore-case", action="store_true", help="use case-insensitive grep filtering")
    return p

def process_file(path: Optional[str], args, multiple_files: bool):
    lines = read_lines_from_file(path)
    if args.skip:
        lines = lines[args.skip:]
    if args.bytes is not None:
        out_lines = tail_bytes_from_text(lines, args.bytes)
    else:
        out_lines = tail_lines(lines, args.lines)
    # filter
    if args.grep:
        if args.ignore_case:
            out_lines = [L for L in out_lines if args.grep.lower() in L.lower()]
        else:
            out_lines = [L for L in out_lines if args.grep in L]
    if args.reverse:
        out_lines = list(reversed(out_lines))
    if multiple_files and (args.verbose or not args.quiet):
        print_file_header(path or "stdin", multiple=True, quiet=args.quiet)
    for L in out_lines:
        print(L)
    # follow if requested and single file provided
    if args.follow and path and path != "-":
        follow_file(path)

def main():
    parser = build_argparser()
    args = parser.parse_args()

    # decide input files
    files = args.files if args.files else ["-"]
    multiple = len(files) > 1
    for i, f in enumerate(files):
        process_file(f if f != "-" else None, args, multiple_files=multiple)
        # print blank line between files
        if i != len(files)-1 and not args.quiet:
            print()

if __name__ == "__main__":
    main()
