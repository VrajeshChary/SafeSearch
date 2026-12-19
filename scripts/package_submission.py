"""Stage only application and synthetic evidence. Check every archive member."""

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
D = Path("dist")
V = Path("VERSION").read_text().strip()
A = D / "SafeShare_Hacksmiths_United.zip"
M = D / "release-manifest.json"
S = D / "sbom.cdx.json"
C = D / "SHA256SUMS.txt"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def members():
    patterns = [
        ".dockerignore",
        ".editorconfig",
        ".gitignore",
        ".pre-commit-config.yaml",
        ".streamlit/config.toml",
        ".github/*.yml",
        ".github/workflows/*.yml",
        "app.py",
        "VERSION",
        "Dockerfile",
        "compose.yaml",
        "pyproject.toml",
        "*.md",
        "*.bat",
        "requirements*.txt",
        "core/*.py",
        "tests/*.py",
        "scripts/*.py",
        "benchmarks/*.py",
        "docs/*.md",
    ]
    sources = {p for pattern in patterns for p in Path(".").glob(pattern)}
    sources.add(Path("evidence/preview.png"))
    sources.add(Path("evidence/shapes.csv"))
    if Path("evidence/csv-spectrum.txt").is_file():
        sources.add(Path("evidence/csv-spectrum.txt"))
    for group in ("exploration", "unseen-evaluation"):
        for item in (
            "dataset-manifest.json",
            "detection-results.json",
            "category-metrics.csv",
            "confusion-matrix.csv",
            "masking-integrity.csv",
        ):
            sources.add(Path("evidence") / group / item)
    for names, folder in [
        (
            "students employees customers performance_1000 clean_data mixed_data false_positive_cases embedded_data edge_cases empty malformed",
            "samples",
        ),
        (
            "audit.json bandit.json browser.txt sessions.txt test_results.txt junit.xml coverage.xml benchmark_results.csv holdout.csv detection_metrics.json upload.png sample.png review.png download.png narrow.png page2.png clean.png invalid.png",
            "evidence",
        ),
    ]:
        for name in names.split():
            sources.add(Path(folder) / (name + ".csv" if folder == "samples" else name))
    for required in [
        "README.md",
        "setup.bat",
        "run.bat",
        "app.py",
        "core/engine.py",
        "requirements.txt",
        "docs/CONTRIBUTIONS.md",
        "docs/FAILURE_CASES.md",
        "docs/VALIDATION.md",
        "docs/LIMITATIONS.md",
        "docs/CONCEPT_CHANGES.md",
    ]:
        if Path(required) not in sources:
            raise RuntimeError(required)
    return {p.as_posix(): p.read_bytes() for p in sorted(sources)}


def build():
    if not re.fullmatch(r"\d+\.\d+\.\d+", V):
        raise ValueError("Invalid release version")
    D.mkdir(exist_ok=True)
    files = members()
    components = []
    for row in Path("requirements.txt").read_text().splitlines():
        name, pin = row.split("==")
        if version(name) != pin:
            raise ValueError(name)
        components.append(
            {
                "type": "library",
                "name": name,
                "version": pin,
                "purl": f"pkg:pypi/{name.lower().replace('_', '-')}@{pin}",
            }
        )
    S.write_text(
        json.dumps(
            {
                "bomFormat": "CycloneDX",
                "specVersion": "1.5",
                "version": 1,
                "metadata": {
                    "component": {
                        "type": "application",
                        "name": "SafeShare",
                        "version": V,
                    }
                },
                "components": components,
            },
            indent=2,
        )
    )
    files[S.name] = S.read_bytes()
    with ZipFile(A, "w", ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr("SafeShare/" + name, data)
    M.write_text(
        json.dumps(
            {
                "version": V,
                "archive": A.name,
                "sha256": digest(A.read_bytes()),
                "files": {k: digest(v) for k, v in files.items()},
            },
            indent=2,
        )
    )
    for source, target in [
        ("CHANGELOG.md", "RELEASE_NOTES.md"),
        ("docs/VALIDATION.md", "VALIDATION_SUMMARY.md"),
    ]:
        (D / target).write_bytes(Path(source).read_bytes())
    C.write_text(
        "".join(
            f"{digest(p.read_bytes())}  {p.name}\n"
            for p in [A, S, M, D / "RELEASE_NOTES.md", D / "VALIDATION_SUMMARY.md"]
        )
    )


def verify():
    manifest = json.loads(M.read_text())
    if manifest["sha256"] != digest(A.read_bytes()) or manifest["version"] != V:
        raise ValueError("Version or digest mismatch")
    for line in C.read_text().splitlines():
        expected, name = line.split("  ")
        if digest((D / name).read_bytes()) != expected:
            raise ValueError(name)
    with ZipFile(A) as z, tempfile.TemporaryDirectory(prefix="SafeShare check ") as tmp:
        if (
            len(z.namelist()) != len(manifest["files"])
            or z.testzip()
            or set(z.namelist()) != {"SafeShare/" + k for k in manifest["files"]}
        ):
            raise ValueError("Member mismatch")
        for k, v in manifest["files"].items():
            if ".." in Path(k).parts or digest(z.read("SafeShare/" + k)) != v:
                raise ValueError(k)
        z.extractall(tmp)
        subprocess.run(
            [sys.executable, "scripts/manage.py", "smoke"],
            cwd=Path(tmp) / "SafeShare",
            check=True,
        )
    print("Verified", len(manifest["files"]), "members", manifest["sha256"])


if __name__ == "__main__":
    if "--verify" not in sys.argv:
        build()
    verify()
