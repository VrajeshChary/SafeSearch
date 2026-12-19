"""Label synthetic cells before running the production scanner."""

import csv
import io
import random
from pathlib import Path

from core.engine import encode, read, scan, transform


def build(seed: int):
    rng = random.Random(seed)
    for i in range(80):
        number = str(rng.randrange(6000000000, 9999999999))
        person = f"team-{i}.a+lab"
        domain = "@example.net"
        yield (
            "Note",
            "Call " + number + ".",
            "Mobile",
            "Call XXXXXX" + number[-4:] + ".",
        )
        yield (
            "Info",
            "To " + person + domain + "!",
            "Email",
            "To t" + "X" * (len(person) - 1) + domain + "!",
        )
        yield "ID", f"4521-3245-{i:04}", "Aadhaar-style", f"XXXX-XXXX-{i:04}"
        yield "Code", f"FGHIJ{i:04}K", "PAN", f"XXXXX{i:04}X"
        yield "Invoice", number if i < 8 else str(i), None, None
        yield "Score", f"{i}.00", None, None
        yield "Ref", f"ID{i:010}", None, None
        yield "Text", "user@invalid", None, None


def run():
    rows = list(build(44804))
    outputs = []
    for header, v, label, masked in rows:
        s = read((header + "\n" + v).encode())
        found = scan(s)
        for selected in [found, [f for f in found if not f.review]]:
            expect = (masked or "XXXXXX" + v[-4:]) if selected else v
            assert list(
                csv.reader(io.StringIO(encode(s, transform(s, selected)).decode()))
            ) == [[header], [expect]]
        outputs.append(
            (label, {f.kind for f in found}, {f.kind for f in found if not f.review})
        )
    with Path("evidence/holdout.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                "scope",
                "kind",
                "TP",
                "FP",
                "TN",
                "FN",
                "precision",
                "recall",
                "F1",
                "FPR",
                "accuracy",
            ]
        )
        for col, scope in enumerate(["all", "default"], 1):
            for kind in ["Mobile", "Email", "Aadhaar-style", "PAN", "overall"]:
                pairs = [
                    (bool(r[0]), bool(r[col]))
                    if kind == "overall"
                    else (r[0] == kind, kind in r[col])
                    for r in outputs
                ]
                tp, fp, tn, fn = [
                    pairs.count(p) for p in [(1, 1), (0, 1), (0, 0), (1, 0)]
                ]

                def ratio(a, b):
                    return round(a / b, 5) if b else "undefined"

                writer.writerow(
                    [
                        scope,
                        kind,
                        tp,
                        fp,
                        tn,
                        fn,
                        ratio(tp, tp + fp),
                        ratio(tp, tp + fn),
                        ratio(2 * tp, 2 * tp + fp + fn),
                        ratio(fp, fp + tn),
                        ratio(tp + tn, len(pairs)),
                    ]
                )


if __name__ == "__main__":
    run()
