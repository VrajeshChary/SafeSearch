"""Additional shape timings in milliseconds, median phase values."""

import csv
import io
import statistics
import time
import tracemalloc
from itertools import pairwise

from core.engine import encode, read, scan, transform, verify


def trial(raw):
    tick = time.perf_counter
    t = [tick()]
    s = read(raw)
    t.append(tick())
    hits = scan(s)
    t.append(tick())
    output = transform(s, hits)
    t.append(tick())
    done = encode(s, output)
    t.append(tick())
    verify(s, done, hits)
    t.append(tick())
    return [(b - a) * 1000 for a, b in pairwise(t)]


if __name__ == "__main__":
    with open("evidence/shapes.csv", "w", newline="") as file:
        w = csv.writer(file)
        w.writerow(
            [
                "shape",
                "rows",
                "columns",
                "parse",
                "scan",
                "mask",
                "export",
                "verify",
                "min",
                "median",
                "max",
                "peak_mib",
                "rows_per_s",
            ]
        )
        for name, n, m in [
            ("wide", 10, 500),
            ("long", 20, 1),
            ("dense", 1000, 5),
            ("unique", 10000, 1),
        ]:
            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow([f"Field{j}" for j in range(m)])
            for i in range(n):
                if name == "long":
                    row = ["words " * 18000 + "finish@example.org"]
                elif name == "unique":
                    row = [f"sample-{i:06}"]
                else:
                    row = ["same.mail@example.net"] * m
                writer.writerow(row)
            raw = buf.getvalue().encode()
            runs = [trial(raw) for _ in range(3)]
            tracemalloc.start()
            trial(raw)
            peak = tracemalloc.get_traced_memory()[1] / 1048576
            tracemalloc.stop()
            totals = list(map(sum, runs))
            med = statistics.median(totals)
            w.writerow(
                [
                    name,
                    n,
                    m,
                    *[
                        round(x, 3)
                        for x in [
                            *map(statistics.median, zip(*runs)),
                            min(totals),
                            med,
                            max(totals),
                            peak,
                            n * 1000 / med,
                        ]
                    ],
                ]
            )
