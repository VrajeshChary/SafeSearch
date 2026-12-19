"""Synthetic cases and literal oracle. No imports from the app."""

import csv
import io
import random

KINDS = ["Email", "Mobile", "Aadhaar-style", "PAN"]
NAMES = [
    "university",
    "exams",
    "HR",
    "customers",
    "transactions",
    "hospital",
    "banking",
    "directory",
    "notes",
    "unexpected",
    "conflicting",
    "clean",
    "numbers",
    "regional",
    "structure",
    "masked",
    "large",
    "dense",
    "sparse",
    "invalid",
    "single",
    "column",
    "replacement",
    "same_name",
    "judges",
]


def cases(seed, blind):
    rng = random.Random(seed)
    for k, name in enumerate(NAMES, 1):
        if k == 20:
            continue
        keys = [
            "Roll",
            "Marks",
            "Employee",
            "Customer",
            "Invoice",
            "Ward",
            "Ledger",
            "Directory",
            "Note",
            "?",
            "Order",
            "Course",
            "Quantity",
            "नगर",
            "Record,code",
            "Masked",
            "SKU",
            "Batch",
            "Ref",
            "",
            "Only",
            "Address",
            "Before",
            "After",
            "Judge",
        ][k - 1]
        header = [keys, "Mobile", "Email", "Aadhaar", "PAN", "Notes"]
        if k in (10, 11, 25):
            header = [keys] + [f"{keys}_{j}" for j in range(5)]
        if k == 15:
            header[1:3] = ["Group;key", "Group;key"]
        n = {17: 10000, 18: 500, 19: 3000, 21: 1}.get(k, 48)
        if blind:
            n = 127 if k != 21 else 1
        sep = {14: "\t", 15: ";"}.get(k, ",")
        if k == 22:
            header = ["Notes"]
        buf = io.StringIO(newline="")
        writer = csv.writer(buf, delimiter=sep)
        writer.writerow(header)
        labels = []
        for i in range(n):

            def digits(count):
                return "".join(rng.choices("0123456789", k=count))

            tail = digits(4)
            phone = rng.choice("6789") + digits(5) + tail
            prefix = rng.choice(["", "+91 ", "+91-", ""])
            gap = rng.choice(["", " ", "-"])
            mobile = (
                prefix + phone[:5] + gap + phone[5:],
                prefix.replace("91", "XX") + "XXXXX" + gap + "X" + tail,
                "Mobile",
            )
            local = rng.choice(
                ["t", "Noor." + digits(4), "q+" + digits(6), "ax-y" + digits(3)]
            )
            dom = rng.choice(["@lab.example.com", "@EXAMPLE.org", "@example.net"])
            email = (
                local + dom,
                ("X" if len(local) == 1 else local[0] + "X" * (len(local) - 1)) + dom,
                "Email",
            )
            u = digits(4)
            uid = (
                gap.join(["4" + digits(3), digits(4), u]),
                gap.join(["XXXX", "XXXX", u]),
                "Aadhaar-style",
            )
            pan = ("QWERT" + tail + "Z", "XXXXX" + tail + "X", "PAN")
            group = [mobile, email, uid, pan]
            if blind:
                rng.shuffle(group)
            fields = [
                [f"{name}-{i:05}"],
                [str(i % 99)],
                ["2026-07-19"],
                ["0012.50"],
                ["N/A"],
                ["ప్రయోగం"],
            ]
            if k == 15:
                fields[0] = ['"南", a;\r\nb']
            if k == 13:
                fields = [[digits(size)] for size in [6, 8, 9, 13, 15, 17]]
            if k == 16:
                fields = [
                    ["XXXXXX" + tail],
                    ["XXXX XXXX " + tail],
                    ["***@example.org"],
                    ["XXXXX" + tail + "X"],
                    ["[REDACTED]"],
                    [""],
                ]
            if k == 19 and i in (0, n // 2, n - 1):
                fields[-1] = [email]
            if k == 16 and i % 3 == 0:
                fields[-1] = [mobile]
            if k not in (12, 13, 16, 19):
                for j, f in enumerate(group, 1):
                    if (
                        k == 18
                        or (k != 17 and rng.random() < 0.45)
                        or (k == 17 and i % 9 == j)
                    ):
                        fields[j] = [f]
                if k in (8, 9, 14, 15, 18, 21, 22, 25):
                    fields[-1] = [
                        "దయచేసి (",
                        group[0],
                        "), ",
                        group[1],
                        "; ",
                        group[0],
                        ".",
                    ]
                if k in (5, 7, 11) and i % 7 == 0:
                    fields[0] = ["8" + digits(9)]
            if k == 22:
                fields = fields[-1:]
            row = []
            for j, parts in enumerate(fields):
                value = ""
                for part in parts:
                    if isinstance(part, str):
                        value += part
                    else:
                        original, masked, kind = part
                        labels.append(
                            (i, j, len(value), len(value) + len(original), kind, masked)
                        )
                        value += original
                row.append(value)
            writer.writerow(row)
        yield (
            name,
            buf.getvalue().encode("utf-8-sig" if k == 15 else "utf8"),
            sep,
            labels,
        )
