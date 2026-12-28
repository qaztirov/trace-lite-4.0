"""Scenario definitions are assigned before scoring. No detector imports here."""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

BASE = Path(__file__).parent / "validation"
SEEDS = (107, 229, 431, 883)


def generate():
    records = []
    for idx, seed in enumerate(SEEDS):
        rnd = random.Random(seed)
        start = datetime(2026, 3, 1) + timedelta(days=idx * 10)
        ages = {i: rnd.randint(1, 2200) for i in range(200)}

        def emit(minute, src, dst, amount, label, category):
            records.append(
                (
                    start + timedelta(minutes=minute),
                    f"K{idx}{src:03}",
                    f"K{idx}{dst:03}",
                    int(amount),
                    rnd.choice(["mobile", "web", "atm", "card"]),
                    rnd.choice(["Астана", "Алматы", "Шымкент", "Атырау"]),
                    ages[src] + minute // 1440,
                    label,
                    category,
                    seed,
                )
            )

        for i in range(300):
            a, b = rnd.sample(range(80), 2)
            emit(
                rnd.randrange(7 * 1440),
                a,
                b,
                max(500, rnd.lognormvariate(9.6, 1.17)),
                0,
                "background",
            )
        for i in range(6):
            emit(680 + i * 2, 89, 90 + i, 95000 + i * 1000, 0, "payroll")
        # Legitimate reimbursement. Two cohorts have a quick refund.
        emit(1810, 96, 97, 65000, 0, "refund")
        emit(1810 + (18 if idx % 2 == 0 else 270), 97, 96, 65000, 0, "refund")
        for j, cat in enumerate(
            ["relay", "relay", "loop", "split", "slow_relay", "lossy_relay"]
        ):
            a = 100 + j * 8
            ts = 2500 + 1100 * j + rnd.randint(0, 120)
            amount = rnd.randint(40000, 620000)
            gap = rnd.randint(5, 28)
            if cat == "split":
                for k, fraction in enumerate([0.45, 0.55]):
                    emit(ts + gap * k, a, a + 1 + k, amount * fraction, 1, cat)
                    emit(
                        ts + gap * k + 35,
                        a + 1 + k,
                        a + 3,
                        amount * fraction * 0.96,
                        1,
                        cat,
                    )
                continue
            if cat == "slow_relay":
                gap = rnd.randint(72, 125)
            for k in range(3):
                b = a if k == 2 and cat == "loop" else a + k + 1
                emit(ts + k * gap, a + k, b, amount, 1, cat)
                amount *= (
                    rnd.uniform(0.63, 0.92)
                    if cat == "lossy_relay"
                    else rnd.uniform(0.92, 0.995)
                )
    records.sort()
    BASE.mkdir(exist_ok=True)
    with (BASE / "challenge.csv").open("w", encoding="utf8", newline="") as f, (
        BASE / "labels.csv"
    ).open("w", encoding="utf8", newline="") as g:
        a, b = csv.writer(f), csv.writer(g)
        a.writerow(
            "transaction_id timestamp sender_account receiver_account amount channel city sender_account_age_days".split()
        )
        b.writerow(["transaction_id", "label", "scenario", "seed"])
        for i, row in enumerate(records, 1):
            tid = f"V{i:05}"
            a.writerow([tid, *row[:-3]])
            b.writerow([tid, *row[-3:]])


if __name__ == "__main__":
    generate()
