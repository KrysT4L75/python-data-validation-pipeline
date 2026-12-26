"""Regenerate examples/sample_data/ from scratch.

The sample dataset is 100% synthetic: every record is produced by this script from a
fixed random seed. No real or client data is involved. The dataset is deliberately
small (a few hundred records) so the quickstart runs in well under a second, and it
deliberately contains two "planted" data-quality problems for `recpipe audit` to find:

* ``TableTypeA_old/`` is a byte-for-byte duplicate of ``TableTypeA/`` — the classic
  "an old copy of the dataset survived under another name" double-counting hazard;
* ``TableTypeB/session_04.txt`` is an empty file.

Records imitate the text export of an order-management system: one multi-line record per
order, with line items, an event trail and a summary. Each folder stands for one exported
table type, each file for one export session. All names are fictional.

Usage:
    python examples/generate_sample_data.py
"""
from __future__ import annotations

import random
import shutil
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).parent / "sample_data"
NAMES = ["Alice", "Bob", "Carol", "Dave", "Erin", "Frank"]
EVENTS = ["CONFIRMED", "PICKED", "PACKED", "SHIPPED"]
UNIT_PRICES = [450, 1250, 1999, 3400, 7900]  # cents, so totals stay exact
SHIPPING = [0, 590, 990]


def money(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


def make_order(rng: random.Random, order_id: int, source: str) -> str:
    placed = datetime(2024, 1, 1) + timedelta(
        days=rng.randrange(28), seconds=rng.randrange(86_400)
    )
    customer, *staff = rng.sample(NAMES, k=5)

    lines = [
        f"ORDER #{order_id} | placed {placed:%Y-%m-%d %H:%M:%S} UTC | currency EUR",
        f"Source: {source}",
        f"Customer: {customer}",
    ]
    net = 0
    for i in range(1, rng.randint(1, 4) + 1):
        qty, unit = rng.randint(1, 12), rng.choice(UNIT_PRICES)
        net += qty * unit
        lines.append(
            f"Line {i}: SKU-{rng.randint(1000, 1999)} | qty {qty} | "
            f"unit {money(unit)} | total {money(qty * unit)}"
        )
    shipping = rng.choice(SHIPPING)
    lines += [
        f"Net total: {money(net)}",
        f"Shipping: {money(shipping)}",
        "--- EVENTS ---",
        f"{placed:%Y-%m-%d %H:%M:%S} PLACED by {customer}",
    ]
    moment = placed
    for event, name in zip(EVENTS, staff):
        moment += timedelta(minutes=rng.randint(5, 600), seconds=rng.randrange(60))
        lines.append(f"{moment:%Y-%m-%d %H:%M:%S} {event} by {name}")
    moment += timedelta(hours=rng.randint(12, 72))
    status = rng.choice(["DELIVERED", "DELIVERED", "DELIVERED", "RETURNED"])
    lines += [
        f"{moment:%Y-%m-%d %H:%M:%S} {status} | {customer}",
        "--- SUMMARY ---",
        f"Order total: {money(net + shipping)}",
        f"Status: {status.lower()}",
        "",
    ]
    return "\r\n".join(lines) + "\r\n"


def main() -> None:
    rng = random.Random(42)
    if ROOT.exists():
        shutil.rmtree(ROOT)

    order_id = 9_000_000_001
    plan = {
        "TableTypeA": [24, 9, 40, 3],
        "TableTypeB": [31, 12, 18, 0, 27],  # the 0 plants an empty file
    }
    for folder, counts in plan.items():
        for i, n in enumerate(counts, start=1):
            path = ROOT / folder / f"session_{i:02d}.txt"
            path.parent.mkdir(parents=True, exist_ok=True)
            orders = []
            for _ in range(n):
                orders.append(make_order(rng, order_id, f"demo-{folder}-{i}"))
                order_id += 1
            path.write_bytes("".join(orders).encode("utf-8"))

    # Plant a byte-for-byte duplicate folder for `recpipe audit` to catch.
    shutil.copytree(ROOT / "TableTypeA", ROOT / "TableTypeA_old")

    total = sum(sum(c) for c in plan.values()) + sum(plan["TableTypeA"])
    print(f"wrote {total} synthetic records under {ROOT}")


if __name__ == "__main__":
    main()
