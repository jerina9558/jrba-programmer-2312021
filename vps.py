"""Command-line tool and CSV booking loader for Vaigai Parcel Service."""

import argparse
import csv
import json
from pathlib import Path
import sys

from algorithms import build_graph, shortest_route
from models import Hub, make_parcel


def _parse_number(text):
    """Convert numeric text to int when integral, otherwise float."""
    try:
        return int(text)
    except ValueError:
        return float(text)


# AI-assisted (Gemini), checked by me.
def load_bookings(path):
    """Load booking CSV rows into a Hub and a list of rejected row dicts."""
    hub = Hub("Tiruchirappalli")
    rejected = []

    with open(path, mode="r", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        for line_num, row in enumerate(reader, start=1):
            if line_num == 1:
                continue
            if not row or all(cell.strip() == "" for cell in row):
                continue

            cleaned = [cell.strip() for cell in row]
            if len(cleaned) != 5:
                rejected.append(
                    {
                        "line": line_num,
                        "reason": f"Expected 5 columns, got {len(cleaned)}",
                    }
                )
                continue

            parcel_id, sender, destination, weight_text, service = cleaned
            try:
                weight_kg = _parse_number(weight_text)
            except ValueError:
                rejected.append(
                    {
                        "line": line_num,
                        "reason": f"Invalid weight: {weight_text!r}",
                    }
                )
                continue

            try:
                parcel = make_parcel(parcel_id, sender, destination, weight_kg, service)
                hub.add(parcel)
            except ValueError as exc:
                rejected.append({"line": line_num, "reason": str(exc)})

    return hub, rejected


# AI-assisted (Gemini), checked by me.
def _load_roads_graph(roads_path):
    """Read road edges from CSV and return an undirected weighted graph."""
    rows = []
    with open(roads_path, mode="r", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        for line_num, row in enumerate(reader, start=1):
            if line_num == 1:
                continue
            if not row or all(cell.strip() == "" for cell in row):
                continue
            town_a, town_b, km_text = [cell.strip() for cell in row]
            rows.append((town_a, town_b, _parse_number(km_text)))
    return build_graph(rows)


def _cmd_summary(bookings_path):
    """Print the 4-line booking summary."""
    hub, rejected = load_bookings(bookings_path)
    service_counts = {"express": 0, "fragile": 0, "standard": 0}
    for parcel in hub:
        service_counts[parcel.service] = service_counts.get(parcel.service, 0) + 1

    service_summary = ", ".join(
        f"{name}={service_counts[name]}" for name in sorted(service_counts)
    )
    print(f"Valid bookings: {len(hub)}")
    print(f"Rejected rows: {len(rejected)}")
    print(f"Total charge: Rs {hub.total_revenue()}")
    print(f"By service: {service_summary}")
    return 0


def _cmd_export(bookings_path, output_arg):
    """Export valid bookings and rejected rows to a JSON file."""
    hub, rejected = load_bookings(bookings_path)
    payload = {
        "valid_count": len(hub),
        "rejected": rejected,
        "total_charge": hub.total_revenue(),
        "parcels": [parcel.to_dict() for parcel in hub],
    }

    output_path = Path(output_arg)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, mode="w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)

    print(f"Wrote {output_arg} ({len(hub)} parcels)")
    return 0


def _cmd_route(start, end, roads_path):
    """Find and print the shortest route between two towns."""
    graph = _load_roads_graph(roads_path)
    total_km, path = shortest_route(graph, start, end)
    if total_km is None:
        print(f"No route from {start} to {end}")
    else:
        print(f"{' -> '.join(path)} ({total_km} km)")
    return 0


# AI-assisted (Gemini), checked by me.
def _build_parser():
    """Create the CLI argument parser for vps."""
    parser = argparse.ArgumentParser(description="Vaigai Parcel Service CLI tool")
    subparsers = parser.add_subparsers(dest="command", required=True)

    summary_parser = subparsers.add_parser("summary", help="Show booking summary")
    summary_parser.add_argument("bookings", help="Path to bookings CSV file")

    export_parser = subparsers.add_parser("export", help="Export bookings report to JSON")
    export_parser.add_argument("bookings", help="Path to bookings CSV file")
    export_parser.add_argument("output", help="Path to output JSON file")

    route_parser = subparsers.add_parser("route", help="Find shortest route between towns")
    route_parser.add_argument("start", metavar="from", help="Starting town")
    route_parser.add_argument("end", metavar="to", help="Destination town")
    route_parser.add_argument(
        "--roads",
        default="data/roads.csv",
        help="Path to roads CSV file (default: data/roads.csv)",
    )

    return parser


def main(argv=None):
    """CLI entry point returning an integer exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "summary":
            return _cmd_summary(args.bookings)
        if args.command == "export":
            return _cmd_export(args.bookings, args.output)
        if args.command == "route":
            return _cmd_route(args.start, args.end, args.roads)
    except FileNotFoundError as exc:
        missing = exc.filename if exc.filename else getattr(args, "bookings", getattr(args, "roads", ""))
        print(f"Error: file not found: {missing}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
