"""Run from the repository root with python -m benchmarks.run."""

import csv
import io
import itertools
import json
import platform
import random
import statistics
import time
from pathlib import Path

from core.engine import encode, read, scan, transform, verify


def make(rows, sparse=False):
    stream = io.StringIO()
    w = csv.writer(stream)
    w.writerow(
        [
            "Student ID",
            "Name",
            "Branch",
            "Email",
            "Mobile",
            "Aadhaar",
            "Score",
            "Order ID",
            "Remarks",
        ]
    )
    for i in range(rows):
        if sparse and i % 10:
            w.writerow([str(i), "Test", "CSE", "", "", "", 85, i, ""])
            continue
        w.writerow(
            [
                f"{i:05}",
                ["Maya", "Dev", "Asha", "Ravi"][i % 4],
                "CSE",
                f"user{i}@example.org" if i % 3 == 0 else "",
                f"98765{i:05}" if i % 4 == 0 else "",
                "2345 6789 0123" if i % 8 == 0 else "",
                80 + i % 20,
                "9876543201" if i == 1 else i,
                "Call 9123456789, or ask office@example.org" if i % 8 == 0 else "",
            ]
        )
    return stream.getvalue().encode()


def examples():
    for name, raw in {
        "students": make(6),
        "performance_1000": make(1000),
        "employees": b"Code,Email,PAN\n001,dev@example.org,ABCDE1234F",
        "customers": b"Order,Contact\n0021,+91 98765 43210",
        "clean_data": b"Item,Qty\nRice,500",
        "mixed_data": b"Phone,Notes\n9999999999,Invoice 101",
        "false_positive_cases": b"Order ID,Score\n9876543210,98",
        "embedded_data": b"Notes\nSend a@example.org to b@example.net",
        "edge_cases": 'Name,Note,Code\nతేజ,"one,\ntwo",0001'.encode(),
        "empty": b"",
        "malformed": b"A,B\n1,2,3",
    }.items():
        Path(f"samples/{name}.csv").write_bytes(raw)


def evaluate(seed=714):
    rng = random.Random(seed)
    cases = []
    for i in range(100):
        n = str(rng.randrange(6000000000, 9999999999))
        u = f"a{i}+test"
        cases.extend(
            [
                ("Mobile", n, "Mobile", "XXXXXX" + n[-4:]),
                ("Contact", "+91 " + n, "Mobile", "+XX XXXXXX" + n[-4:]),
                (
                    "Mail",
                    u + "@example.org",
                    "Email",
                    "a" + "X" * (len(u) - 1) + "@example.org",
                ),
                ("PAN", f"ABCDE{i:04}F", "PAN", f"XXXXX{i:04}X"),
                ("UID", f"2345 6789 {i:04}", "Aadhaar-style", f"XXXX XXXX {i:04}"),
            ]
        )
        for h, v in [
            ("Order ID", n if i % 10 == 0 else str(i + 100000)),
            ("Score", str(i)),
            ("Notes", f"Room {i}"),
            ("Price", f"{i}.95"),
            ("Date", f"2026-03-{i % 28 + 1:02}"),
        ]:
            cases.append((h, v, None, v))
    result = {}
    for mode in ["all", "default"]:
        tp = fp = tn = fn = correct = selected = unchanged = preserved = 0
        for h, v, k, expected in cases:
            s = read((h + "\n" + v).encode())
            fs = [f for f in scan(s) if mode == "all" or not f.review]
            if k:
                if (
                    len(fs) == 1
                    and fs[0].kind == k
                    and (fs[0].start, fs[0].end) == (0, len(v))
                ):
                    tp += 1
                else:
                    fn += 1
            elif fs:
                fp += 1
            else:
                tn += 1
            out = read(encode(s, transform(s, fs)))
            if fs:
                selected += 1
                correct += out.data.iat[0, 0] == (expected if k else "XXXXXX" + v[-4:])
            else:
                unchanged += 1
                preserved += out.data.iat[0, 0] == v
        result[mode] = {
            "tp": tp,
            "fp": fp,
            "tn": tn,
            "fn": fn,
            "precision": tp / (tp + fp),
            "recall": tp / (tp + fn),
            "fpr": fp / (fp + tn),
            "f1": 2 * tp / (2 * tp + fp + fn),
            "masked": [correct, selected],
            "unchanged": [preserved, unchanged],
        }
    return result


def bench():
    with open("evidence/benchmark_results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "rows",
                "matches",
                "parse_ms",
                "scan_ms",
                "mask_ms",
                "export_ms",
                "verify_ms",
                "min_ms",
                "median_ms",
                "max_ms",
                "bytes",
                "rows_per_second",
                "traced_peak_mib",
            ]
        )
        for n in [1, 10, 100, 1000, 5000, 10000, 50000, 100000]:
            raw = make(n, n > 10000)
            runs = []
            for _ in range(3):
                tick = time.perf_counter
                t = [tick()]
                s = read(raw)
                t.append(tick())
                fs = scan(s)
                t.append(tick())
                data = transform(s, fs)
                t.append(tick())
                out = encode(s, data)
                t.append(tick())
                verify(s, out, fs)
                t.append(tick())
                runs.append([(b - a) * 1000 for a, b in itertools.pairwise(t)])
            totals = list(map(sum, runs))
            import tracemalloc

            tracemalloc.start()
            source = read(raw)
            spans = scan(source)
            verify(source, encode(source, transform(source, spans)), spans)
            peak = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
            writer.writerow(
                [
                    n,
                    len(fs),
                    *[
                        round(x, 2)
                        for x in [
                            *map(statistics.median, zip(*runs)),
                            min(totals),
                            statistics.median(totals),
                            max(totals),
                        ]
                    ],
                    len(raw),
                    round(n * 1000 / statistics.median(totals)),
                    round(peak / 1048576, 2),
                ]
            )


if __name__ == "__main__":
    examples()
    Path("evidence/detection_metrics.json").write_text(
        json.dumps(
            {
                "python": platform.python_version(),
                "os": platform.system(),
                "seed": 714,
                "results": evaluate(),
            },
            indent=2,
        )
    )
    bench()
