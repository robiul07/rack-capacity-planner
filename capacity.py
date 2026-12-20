"""Offline capacity planning for fictional rack layouts (Python 3.10+)."""
from dataclasses import dataclass
import argparse
import csv
import json
import math

@dataclass(frozen=True)
class Rack:
    name: str
    units: int
    max_watts: float

@dataclass(frozen=True)
class Device:
    tag: str
    rack: str
    start: int
    units: int
    watts: float

def positive(value, name):
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be positive and finite")
    return value

def plan(racks, devices):
    by_name = {}
    for rack in racks:
        if rack.name in by_name or not rack.name or rack.units < 1:
            raise ValueError(f"Invalid or duplicate rack: {rack.name}")
        positive(rack.max_watts, "Power budget")
        by_name[rack.name] = rack
    tags = set()
    occupancy = {name: {} for name in by_name}
    power = dict.fromkeys(by_name, 0.0)
    issues = []
    for item in devices:
        if not item.tag or item.tag in tags:
            raise ValueError(f"Duplicate or missing asset tag: {item.tag}")
        tags.add(item.tag)
        positive(item.watts, "Device watts")
        if item.units < 1 or item.start < 1:
            raise ValueError(f"Invalid dimensions: {item.tag}")
        if item.rack not in by_name:
            issues.append(f"{item.tag}: unknown rack {item.rack}")
            continue
        rack = by_name[item.rack]
        power[item.rack] += item.watts
        end = item.start + item.units - 1
        if end > rack.units:
            issues.append(f"{item.tag}: exceeds rack height ({end} > {rack.units})")
        for slot in range(item.start, min(end, rack.units) + 1):
            prior = occupancy[item.rack].setdefault(slot, item.tag)
            if prior != item.tag:
                issues.append(f"{item.rack} U{slot}: collision {prior} / {item.tag}")
    report = []
    for rack in racks:
        watts = power[rack.name]
        if watts > rack.max_watts:
            issues.append(f"{rack.name}: estimated power budget exceeded")
        report.append({"rack": rack.name, "used_u": len(occupancy[rack.name]),
                       "free_u": rack.units - len(occupancy[rack.name]),
                       "watts": round(watts, 2), "power_load_percent": round(100*watts/rack.max_watts, 1),
                       "available_watts": round(rack.max_watts-watts, 2)})
    return {"racks": report, "issues": issues, "status": "REVIEW" if issues else "OK"}

def read_csv(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("racks")
    p.add_argument("devices")
    args = p.parse_args()
    try:
        racks = [Rack(x["rack"], int(x["units"]), float(x["max_watts"])) for x in read_csv(args.racks)]
        devices = [Device(x["tag"], x["rack"], int(x["start_u"]), int(x["units"]), float(x["watts"]))
                   for x in read_csv(args.devices)]
        report = plan(racks, devices)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        p.error(str(exc))
    print(json.dumps(report, indent=2))
    return int(bool(report["issues"]))

if __name__ == "__main__":
    raise SystemExit(main())
