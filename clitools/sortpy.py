#!/usr/bin/env python3
"""
sortpy - sort utility (ascending/descending) with many options.
Usage after install: sortpy [options] [FILE...]
If no files - read stdin.
"""
import argparse
import sys
from typing import List, Optional, Iterable

def read_lines(files: List[str]) -> List[str]:
    if not files or files == ["-"]:
        return sys.stdin.read().splitlines()
    out = []
    for f in files:
        if f == "-":
            out.extend(sys.stdin.read().splitlines())
        else:
            with open(f, "r", encoding="utf-8", errors="replace") as fh:
                out.extend(fh.read().splitlines())
    return out

def parse_key_getter(key: Optional[int], delimiter: Optional[str], ignore_case: bool):
    def keyfunc(line: str):
        if delimiter is None:
            fields = line.split()
        else:
            fields = line.split(delimiter)
        val = ""
        if key is None:
            val = line
        else:
            idx = key - 1
            val = fields[idx] if idx < len(fields) else ""
        if ignore_case:
            return val.lower()
        return val
    return keyfunc

def try_numeric(value: str):
    try:
        if "." in value:
            return float(value)
        return int(value)
    except Exception:
        # fallback to original string for non-numeric
        return value

def build_parser():
    p = argparse.ArgumentParser(prog="sortpy", description="sortpy — extended sort command")
    p.add_argument("files", nargs="*", help="files to sort (default stdin)", default=[])
    p.add_argument("-r", "--reverse", action="store_true", help="reverse the result of comparisons")
    p.add_argument("-n", "--numeric", action="store_true", help="compare according to numeric value")
    p.add_argument("-k", "--key", type=int, help="sort by key (field number, 1-based)")
    p.add_argument("-t", "--delimiter", type=str, help="field delimiter for -k (default whitespace)")
    p.add_argument("-u", "--unique", action="store_true", help="output only the first of an equal run")
    p.add_argument("-o", "--output", type=str, help="write result to file instead of stdout")
    p.add_argument("--ignore-case", action="store_true", help="fold lower and upper case together")
    p.add_argument("--stable", action="store_true", help="use stable sort (Python's is stable by default)")
    p.add_argument("--check", action="store_true", help="check if input is already sorted; exit 0 if sorted, 1 if not")
    p.add_argument("--reverse-fields", action="store_true", help="reverse fields before comparison (useful for dotted versions)")
    return p

def sort_lines(lines: List[str], args) -> List[str]:
    key_getter = parse_key_getter(args.key, args.delimiter, args.ignore_case)
    def composite_key(line):
        val = key_getter(line)
        if args.numeric:
            return try_numeric(val)
        if args.reverse_fields:
            # useful for e.g. ip addresses, versions (simple heuristic)
            if args.delimiter:
                parts = val.split(args.delimiter)
            else:
                parts = val.split()
            return tuple(reversed(parts))
        return val
    # Python sort is stable by default
    sorted_lines = sorted(lines, key=composite_key, reverse=args.reverse)
    if args.unique:
        res = []
        seen = None
        for L in sorted_lines:
            if seen is None or L != seen:
                res.append(L)
            seen = L
        sorted_lines = res
    return sorted_lines

def main():
    parser = build_parser()
    args = parser.parse_args()
    files = args.files if args.files else ["-"]
    lines = read_lines(files)
    if args.check:
        # Check if sorted according to our comparator
        sorted_lines = sort_lines(lines, args)
        if sorted_lines == lines:
            print("sorted")
            sys.exit(0)
        else:
            print("not sorted")
            sys.exit(1)
    sorted_lines = sort_lines(lines, args)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as out:
            out.write("\n".join(sorted_lines))
            if not sorted_lines or not sorted_lines[-1].endswith("\n"):
                out.write("\n")
    else:
        for L in sorted_lines:
            print(L)

if __name__ == "__main__":
    main()
