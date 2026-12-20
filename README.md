# Rack Capacity Planner

**Data center operations | Python | CSV | Capacity validation**

An offline learning tool to assess fictional rack allocations before device placement. It highlights rack-unit collisions, excessive rack height, unknown racks and estimated power budget violations. No production integrations or employer data.

## Workflow

```mermaid
flowchart LR
    A[Rack specifications CSV] --> C[Validation engine]
    B[Proposed devices CSV] --> C
    C --> D[Slot occupancy]
    C --> E[Power budget]
    D --> F[JSON review report]
    E --> F
```

## Quick start

Python 3.10+; no external dependencies.

```sh
python capacity.py racks.csv devices.csv
python -m unittest -v
```

### Sample results

| Rack | Occupied U | Free U | Estimated watts | Power load |
|---|---:|---:|---:|---:|
| R01 | 5 | 37 | 1470 | 24.5% |
| R02 | 4 | 38 | 900 | 15.0% |

The CLI returns JSON and uses exit code 1 when review issues are found. Invalid input produces an error.

## Try an incident scenario

Copy the supplied device CSV and change DEMO-SRV-02's starting unit from 3 to 2. Run the planner again. It identifies the shared U2 location; restore the original value to resolve the conflict.

## Design choices

- Immutable dataclasses for rack and device specifications.
- Deterministic slot tracking and estimated power aggregation.
- Seven unit tests covering normal placement, collisions, budget, rack height, unknown locations, duplicates and invalid power.

## Limits and safety

This is a training model, not an engineering approval tool. Real rack planning also requires weight, airflow, circuit/PDU redundancy, manufacturer restrictions, cabling, thermal and site-specific safety review. The sample data and diagrams are fictional; do not use the results to authorize installation.

AI-assisted learning project for Robiul Hossen's infrastructure portfolio. [LinkedIn](https://www.linkedin.com/in/robiul-hossen-296133412/)
