import argparse
import json
from pathlib import Path
from .core import asof, load_records

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description="Replay macro data by publication time")
    sub = parser.add_subparsers(dest="command", required=True)
    query = sub.add_parser("asof", help="select a historical vintage")
    query.add_argument("cutoff")
    query.add_argument("--series", required=True)
    query.add_argument("--csv", type=Path, default=ROOT / "data" / "vintages.csv")
    query.add_argument("--period", help="reference period, such as 2026-09")
    query.add_argument("--require-receipt", action="store_true")
    args = parser.parse_args()
    if args.command == "asof":
        result = asof(load_records(args.csv), args.series,
                      args.cutoff, args.require_receipt, args.period)
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
