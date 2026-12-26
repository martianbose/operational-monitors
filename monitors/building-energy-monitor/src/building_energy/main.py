"""Command-line interface for the building energy monitor."""

import argparse

from .io import read_csv
from .reports import energy_report
from .simulator import simulate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="building-energy")
    commands = parser.add_subparsers(dest="command", required=True)
    simulation = commands.add_parser("simulate", help="simulate interval readings")
    simulation.add_argument(
        "--scenario",
        choices=("normal", "after-hours-waste", "demand-spike"),
        default="normal",
    )
    simulation.add_argument("--building-id", default="BLDG-DEMO")
    simulation.add_argument("--intervals", type=int, default=96)
    analysis = commands.add_parser("analyze", help="analyze a CSV file")
    analysis.add_argument("csv_file")
    server = commands.add_parser("serve", help="start the web API")
    server.add_argument("--host", default="127.0.0.1")
    server.add_argument("--port", type=int, default=8000)
    for command in (simulation, analysis):
        command.add_argument("--tariff", type=float, default=0.50)
        command.add_argument("--interval-minutes", type=int, default=15)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "serve":
        import uvicorn

        uvicorn.run("building_energy.api:app", host=args.host, port=args.port)
        return

    readings = (
        simulate(
            building_id=args.building_id,
            intervals=args.intervals,
            interval_minutes=args.interval_minutes,
            scenario=args.scenario,
        )
        if args.command == "simulate"
        else read_csv(args.csv_file)
    )
    print(
        energy_report(
            readings,
            interval_minutes=args.interval_minutes,
            tariff_per_kwh=args.tariff,
        )
    )


if __name__ == "__main__":
    main()
