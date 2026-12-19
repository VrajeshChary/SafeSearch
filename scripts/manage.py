"""Local development and verification entry point. All commands run from root."""

import http.client
import json
import os
import shutil
import socket
import subprocess
import sys
import sysconfig
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
PY = sys.executable
E = Path("evidence")
E.mkdir(exist_ok=True)
version = Path("VERSION").read_text().strip()


def run(*args, report=None):
    """Use the active interpreter and its entry points. Fail closed on a nonzero status."""
    print(">", *args, flush=True)
    cmd = (
        [PY, *args]
        if args[0] == "-m"
        else [
            shutil.which(args[0], path=sysconfig.get_path("scripts")) or args[0],
            *args[1:],
        ]
    )
    if not report:
        subprocess.run(cmd, check=True)
        return
    result = subprocess.run(
        cmd,
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        errors="replace",
    )
    print(result.stdout)
    if result.returncode:
        raise SystemExit(result.returncode)
    (E / report).write_text(
        result.stdout.replace(str(ROOT), ".").replace(str(Path.home()), "~"),
        encoding="utf8",
    )


def quick():
    import yaml

    run("ruff", "check", ".")
    run("ruff", "format", "--check", ".")
    for path in [
        *Path(".github").rglob("*.yml"),
        Path("compose.yaml"),
        Path(".pre-commit-config.yaml"),
    ]:
        assert isinstance(yaml.safe_load(path.read_text()), dict)
    for p in E.glob("*.json"):
        json.loads(p.read_text())
    from detect_secrets import SecretsCollection
    from detect_secrets.settings import default_settings

    with default_settings():
        collector = SecretsCollection()
        for base in [
            "core",
            "tests",
            "scripts",
            "benchmarks",
            ".github",
            ".streamlit",
            "docs",
            ".",
        ]:
            for p in Path(base).rglob("*") if base != "." else Path(".").glob("*"):
                if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
                    collector.scan_file(str(p))
        if collector.json():
            raise SystemExit(f"Review possible secrets in {list(collector.json())}")
    print("Configuration and secret checks passed")


def test():
    run(
        "-m",
        "pytest",
        "-q",
        "--cov",
        "--cov-report=term-missing",
        "--cov-report=xml:evidence/coverage.xml",
        "--cov-report=html",
        "--junitxml=evidence/junit.xml",
        report="test_results.txt",
    )
    import re

    for name in ("coverage.xml", "junit.xml"):
        target = E / name
        xml = target.read_text(encoding="utf8").replace(str(ROOT), ".")
        target.write_text(
            re.sub('hostname="[^"]*"', 'hostname="local"', xml), encoding="utf8"
        )


def health(port):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        conn.request("GET", "/_stcore/health")
        if conn.getresponse().status != 200:
            raise ConnectionError
    finally:
        conn.close()
    from core.engine import encode, read, scan, transform, verify

    s = read(b"Email\nabc@example.org")
    fs = scan(s)
    result, _ = verify(s, encode(s, transform(s, fs)), fs)
    if result.data.iat[0, 0] != "aXX@example.org":
        raise RuntimeError("Synthetic readiness check failed")
    print("Ready", version)


def smoke(browser=False):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    proc = subprocess.Popen(
        [
            PY,
            "-m",
            "streamlit",
            "run",
            "app.py",
            "--server.headless=true",
            f"--server.port={port}",
        ]
    )
    try:
        for _ in range(90):
            if proc.poll() is not None:
                raise RuntimeError("Startup failed")
            try:
                health(port)
                break
            except OSError:
                time.sleep(1)
        else:
            raise TimeoutError("Startup timeout")
        if browser:
            run("-m", "tests.browser", str(port), report="browser.txt")
            run("-m", "tests.sessions", str(port), report="sessions.txt")
    finally:
        if proc.poll() is None:
            proc.terminate()
        proc.wait(timeout=10)


def check():
    quick()
    run("-m", "pip", "check")
    run("-m", "mypy")
    test()
    smoke()


def security():
    run(
        "-m",
        "bandit",
        "-r",
        "core",
        "app.py",
        "-q",
        "-f",
        "json",
        "-o",
        "evidence/bandit.json",
    )
    run(
        "-m",
        "pip_audit",
        "-r",
        "requirements.txt",
        "--no-deps",
        "--disable-pip",
        "-f",
        "json",
        "-o",
        "evidence/audit.json",
    )


def validate():
    run("-m", "benchmarks.run")
    run("-m", "benchmarks.holdout")
    run("-m", "benchmarks.shapes")
    run("-m", "benchmarks.final")
    run("-m", "benchmarks.final", "blind")
    report = json.loads(
        (E / "unseen-evaluation" / "detection-results.json").read_text()
    )
    for metric in report["metrics"]:
        if (
            metric["mode"] == "all"
            and metric["unit"] == "cell"
            and (metric["recall"] < 0.95 or metric["fpr"] >= 0.05)
        ):
            raise SystemExit("Independent evaluation below target")
    stats = json.loads((E / "detection_metrics.json").read_text())["results"]["all"]
    if (
        stats["recall"] < 0.95
        or stats["fpr"] >= 0.05
        or any(a != b for a, b in [stats["masked"], stats["unchanged"]])
    ):
        raise SystemExit("Evaluation below release threshold")


def package():
    check()
    security()
    validate()
    smoke(True)
    run("-m", "scripts.package_submission")


if __name__ == "__main__":
    tasks = {
        "quick": quick,
        "check": check,
        "test": test,
        "benchmark": lambda: run("-m", "benchmarks.run"),
        "validate": validate,
        "security": security,
        "smoke": smoke,
        "browser": lambda: smoke(True),
        "package": package,
        "health": lambda: health(int(sys.argv[2]) if len(sys.argv) > 2 else 8501),
        "verify-release": lambda: run("-m", "scripts.package_submission", "--verify"),
    }
    if len(sys.argv) < 2 or sys.argv[1] not in tasks:
        raise SystemExit("Choose " + ", ".join(tasks))
    tasks[sys.argv[1]]()
