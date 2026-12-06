#!/usr/bin/env python3
"""Invoke the reviewed Native git-guardrails checkout for this clone."""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

REVISION = "98b9f24ad9100653f97e7c5e2bf611e247c1672b"


def distribution():
    path = subprocess.check_output(
        ["git", "config", "--local", "--get", "guardrails.source"], text=True,
        stderr=subprocess.DEVNULL,
    ).rstrip("\n")
    root = Path(path)
    if not root.is_absolute() or not (root / "scripts/cli.py").is_file():
        raise ValueError("Invalid git-guardrails source")
    local_variables = subprocess.check_output(["git", "rev-parse", "--local-env-vars"],
                                              text=True).splitlines()
    external_env = {key: value for key, value in os.environ.items() if key not in local_variables}
    head = subprocess.check_output(
        ["git", "-C", path, "rev-parse", "HEAD"], text=True, env=external_env,
        stderr=subprocess.DEVNULL,
    ).strip()
    if head != REVISION:
        raise ValueError("Unexpected git-guardrails revision")
    subprocess.run(["git", "-C", path, "diff", "--quiet", "HEAD", "--", "scripts", "configs", "hooks"],
                   env=external_env, check=True, stderr=subprocess.DEVNULL)
    return root


def scan(*args):
    return subprocess.run([sys.executable, str(distribution() / "scripts/cli.py"),
                           "scan", *args]).returncode


def main():
    mode, *args = sys.argv[1:]
    if mode == "pre-push":
        if len(args) != 2:
            raise ValueError("Invalid pre-push arguments")
        args = [hashlib.sha256(args[1].encode()).hexdigest()]
    elif mode not in {"staged", "history", "commit-msg"}:
        raise ValueError("Unknown scan")
    return scan(mode, *args)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.CalledProcessError):
        sys.exit("git-guardrails: 検査不能。導入先と固定版を確認してください。")
