#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dry-run and import a list of ebx-screen/1.0 files into one EBX project.

This script performs no UI operation and no Save As. It only invokes the
authoritative codegen tool once per screen. The caller must own the UI lock,
use a disposable project, rediscover the socket port and save/reopen afterwards.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def parse_json_output(text: str):
    decoder = json.JSONDecoder()
    for index, char in enumerate(text):
        if char != "{":
            continue
        try:
            value, _ = decoder.raw_decode(text[index:])
            if isinstance(value, dict):
                return value
        except ValueError:
            continue
    return None


def run_one(python: str, tools_dir: Path, screen: Path, output: Path, port: int,
            evidence_dir: Path, dry_run: bool) -> dict:
    evidence_dir.mkdir(parents=True, exist_ok=True)
    command = [
        python, str(tools_dir / "ebx_native_codegen.py"), str(screen),
        "--output", str(output), "--port", str(port),
        "--evidence-dir", str(evidence_dir),
        "--dry-run" if dry_run else "--import",
    ]
    completed = subprocess.run(command, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", check=False)
    (evidence_dir / "codegen_stdout.txt").write_text(completed.stdout, encoding="utf-8")
    (evidence_dir / "codegen_stderr.txt").write_text(completed.stderr, encoding="utf-8")
    evidence_files = sorted(str(p) for p in evidence_dir.glob("*.json"))
    result = parse_json_output(completed.stdout)
    if result is None:
        result = {"ok": False, "code": "UNPARSEABLE_CODEGEN_OUTPUT"}
    return {
        "screen": str(screen),
        "archive": str(output),
        "evidence_dir": str(evidence_dir),
        "evidence_files": evidence_files,
        "returncode": completed.returncode,
        "code": result.get("code"),
        "ok": bool(result.get("ok")) and completed.returncode == 0,
        "dry_run": dry_run,
        "conflicts": result.get("conflicts"),
        "verification": result.get("verification"),
        "verification_full": result.get("verification_full"),
        "save_required": result.get("save_required"),
        "project_file_written": result.get("project_file_written"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screens", nargs="+", required=True, help="ebx-screen/1.0 files, in import order")
    parser.add_argument("--archives-dir", required=True, help="directory for generated native archives")
    parser.add_argument("--evidence-root", required=True, help="directory for per-screen evidence")
    parser.add_argument("--tools-dir", required=True, help="directory containing ebx_native_codegen.py")
    parser.add_argument("--port", type=int, required=True, help="rediscovered EBX socket port")
    parser.add_argument("--python", default=sys.executable, help="Python with jsonschema installed")
    parser.add_argument("--dry-run", action="store_true", help="only validate, do not write into EBX")
    parser.add_argument("--continue-on-error", action="store_true")
    args = parser.parse_args()

    tools_dir = Path(args.tools_dir)
    if not (tools_dir / "ebx_native_codegen.py").is_file():
        print(json.dumps({"ok": False, "error": "codegen not found in tools dir"}, ensure_ascii=False))
        return 2

    archives_dir = Path(args.archives_dir)
    evidence_root = Path(args.evidence_root)
    archives_dir.mkdir(parents=True, exist_ok=True)
    evidence_root.mkdir(parents=True, exist_ok=True)

    results = []
    failed = []
    for index, screen_arg in enumerate(args.screens):
        screen = Path(screen_arg)
        name = screen.stem
        output = archives_dir / (name + ".native.json")
        evidence_dir = evidence_root / ("%02d-%s" % (index + 1, name))
        result = run_one(args.python, tools_dir, screen, output, args.port, evidence_dir, args.dry_run)
        results.append(result)
        if not result["ok"]:
            failed.append(name)
            if not args.continue_on_error:
                break
        conflicts = result.get("conflicts") or {}
        if conflicts.get("has_conflicts"):
            failed.append(name + ":conflicts")
            if not args.continue_on_error:
                break

    summary = {
        "ok": not failed,
        "mode": "dry_run" if args.dry_run else "import",
        "port": args.port,
        "screen_count": len(args.screens),
        "processed": len(results),
        "failed": failed,
        "results": results,
        "next_step": "Run ebx_save_as / Ctrl+S, close and reopen, then run scripts/verify_reopen.py.",
    }
    summary_path = evidence_root / "batch-summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
