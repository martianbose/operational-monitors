"""Command-line interface for predictive maintenance analysis."""

import argparse

from .io import read_csv
from .reports import health_report
from .simulator import simulate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="maintenance-monitor")
    commands = parser.add_subparsers(dest="command", required=True)
    simulation = commands.add_parser("simulate")
    simulation.add_argument(
        "--scenario",
        choices=("normal", "bearing-wear", "overheating"),
        default="normal",
    )
    simulation.add_argument("--equipment-id", default="MOTOR-DEMO")
    simulation.add_argument("--points", type=int, default=48)
    analysis = commands.add_parser("analyze")
    analysis.add_argument("csv_file")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    readings = (
        simulate(
            equipment_id=args.equipment_id,
            points=args.points,
            scenario=args.scenario,
        )
        if args.command == "simulate"
        else read_csv(args.csv_file)
    )
    print(health_report(readings))


if __name__ == "__main__":
    main()

