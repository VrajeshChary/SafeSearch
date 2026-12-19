"""Execute from project root via python -m benchmarks.final [blind]."""

import csv
import hashlib
import io
import json
import sys
from pathlib import Path

from benchmarks.fiction import KINDS, cases
from core.engine import encode, read, scan, transform, verify


def parse(raw, sep):
    return list(
        csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter=sep)
    )


def run(blind):
    dest = Path("evidence") / ("unseen-evaluation" if blind else "exploration")
    dest.mkdir(exist_ok=True)
    seed = 926401 if blind else 62153
    manifest = []
    checks = []
    truth = set()
    seen = set()
    auto = set()
    total = 0
    for name, raw, sep, labels in cases(seed, blind):
        origin = parse(raw, sep)
        count = (len(origin) - 1) * len(origin[0])
        total += count
        sheet = read(raw)
        findings = scan(sheet)
        answers = {entry[:5]: entry[-1] for entry in labels}
        hits = {(m.row, m.col, m.start, m.end, m.kind): m for m in findings}
        assert len(hits) == len(findings)
        truth.update((name, *key) for key in answers)
        seen.update((name, *key) for key in hits)
        auto.update((name, *key) for key, m in hits.items() if not m.review)
        manifest.append(
            {
                "name": name,
                "sha256": hashlib.sha256(raw).hexdigest(),
                "rows": len(origin) - 1,
                "cells": count,
                "expected": len(labels),
                "misses": len(answers.keys() - hits.keys()),
                "extras": len(hits.keys() - answers.keys()),
            }
        )
        for mode in ("partial", "alternate", "full"):
            full = mode == "full"
            want = [row.copy() for row in origin]
            chosen = []
            changed = set()
            for idx, key in enumerate(
                sorted(answers.keys() & hits.keys(), reverse=True)
            ):
                if mode == "alternate" and idx % 2:
                    continue
                chosen.append(hits[key])
                i, j, a, b, _ = key
                old = want[i + 1][j]
                want[i + 1][j] = (
                    old[:a] + ("[REDACTED]" if full else answers[key]) + old[b:]
                )
                changed.add((i, j))
            exported = encode(sheet, transform(sheet, chosen, full))
            verify(sheet, exported, chosen, full)
            assert (
                parse(exported, sep) == want
                and [list(sheet.data.columns), *sheet.data.values.tolist()] == origin
            ), name
            checks.append([name, mode, len(chosen), count - len(changed), "PASS"])
    bad = [b"", b"X,Y\n0", b"X\n\x00", b'A\n"abc', b"X\n\xff", b",A\n1,2"]
    for data in bad:
        try:
            read(data)
        except ValueError:
            continue
        raise AssertionError("accepted invalid case")

    def save(file, rows):
        with (dest / file).open("w", newline="") as f:
            csv.writer(f).writerows(rows)

    save(
        "masking-integrity.csv",
        [["name", "mode", "selected", "unchanged_cells", "status"], *checks],
    )
    metrics = []
    for mode, s in [("all", seen), ("default", auto), ("review", seen - auto)]:
        for kind in [*KINDS, "Mandatory", "Combined"]:
            kinds = (
                KINDS
                if kind == "Combined"
                else KINDS[:3]
                if kind == "Mandatory"
                else [kind]
            )
            t = {x for x in truth if x[-1] in kinds}
            p = {x for x in s if x[-1] in kinds}
            tc = {x[:3] for x in t}
            pc = {x[:3] for x in p}
            for unit, u, v in [("cell", tc, pc), ("span", t, p)]:
                tp = len(u & v)
                fp = len(v - u)
                fn = len(u - v)
                tn = total - len(tc | pc)

                def ratio(a, b):
                    return a / b if b else None

                metrics.append(
                    {
                        "mode": mode,
                        "kind": kind,
                        "unit": unit,
                        "tp": tp,
                        "fp": fp,
                        "fn": fn,
                        "tn": tn if unit == "cell" else None,
                        "precision": ratio(tp, tp + fp),
                        "recall": ratio(tp, tp + fn),
                        "f1": ratio(2 * tp, 2 * tp + fp + fn),
                        "fpr": ratio(fp, fp + tn) if unit == "cell" else None,
                        "accuracy": (tp + tn) / total if unit == "cell" else None,
                    }
                )
    save(
        "category-metrics.csv",
        [list(metrics[0]), *[list(row.values()) for row in metrics]],
    )
    save(
        "confusion-matrix.csv",
        [
            list(metrics[0])[:7],
            *[list(row.values())[:7] for row in metrics if row["unit"] == "cell"],
        ],
    )
    result = {
        "seed": seed,
        "rows": sum(x["rows"] for x in manifest),
        "cells": total,
        "positives": len(truth),
        "negative_cells": total - len({x[:3] for x in truth}),
        "missed": len(truth - seen),
        "extra": len(seen - truth),
        "review": len(seen - auto),
        "wrong_type": len({x[:-1] for x in truth} & {x[:-1] for x in seen})
        - len(truth & seen),
        "invalid_rejected": len(bad),
        "masks": sum(r[2] for r in checks),
        "unchanged": sum(r[3] for r in checks),
    }
    print(result)
    (dest / "dataset-manifest.json").write_text(json.dumps(manifest, indent=2))
    (dest / "detection-results.json").write_text(
        json.dumps({"result": result, "metrics": metrics}, indent=2)
    )


if __name__ == "__main__":
    run("blind" in sys.argv)
