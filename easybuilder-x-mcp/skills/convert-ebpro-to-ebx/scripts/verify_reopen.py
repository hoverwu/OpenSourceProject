#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify a saved-and-reopened EBX project against expected native archives.

Read-only: calls getViewByScreenName and exportScreenView for every configured
screen, compares with verify_readback(), and writes evidence files.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def safe_name(name: str) -> str:
    return re.sub(r"[\\/:*?\"<>|]+", "_", name).strip() or "screen"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, help="JSON config: port, tools_dir, output_dir, screens[{name,archive}]")
    parser.add_argument("--tools-dir", help="override config.tools_dir")
    parser.add_argument("--port", type=int, help="override config.port")
    args = parser.parse_args()

    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    tools_dir = Path(args.tools_dir or config.get("tools_dir") or "")
    if not tools_dir.is_dir():
        print(json.dumps({"ok": False, "error": "tools_dir not configured or missing"}, ensure_ascii=False))
        return 2
    sys.path.insert(0, str(tools_dir))

    from ebx_ai_socket import EBXSocket, require_ok
    from ebx_native_codegen import verify_readback

    port = args.port or config.get("port")
    if not port:
        print(json.dumps({"ok": False, "error": "port not configured"}, ensure_ascii=False))
        return 2

    output_dir = Path(config.get("output_dir") or ".")
    output_dir.mkdir(parents=True, exist_ok=True)
    client = EBXSocket(int(port))
    results = []
    failed = []

    for item in config.get("screens", []):
        name = item["name"]
        archive = json.loads(Path(item["archive"]).read_text(encoding="utf-8"))
        readback = require_ok(client.call("getViewByScreenName", {"screen_name": name}))
        exported = require_ok(client.call("exportScreenView", {"screen_name": name}))
        stem = safe_name(name)
        (output_dir / (stem + ".readback.json")).write_text(
            json.dumps(readback, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (output_dir / (stem + ".export.json")).write_text(
            json.dumps(exported, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        primary = verify_readback(readback, archive)
        screens = exported.get("archive", {}).get("body", {}).get("screens", [])
        matches = [screen for screen in screens if screen.get("name") == name]
        full = verify_readback({"screen": matches[0]}, archive) if matches else {"ok": False, "errors": ["screen missing in export"]}
        result = {"name": name, "primary": primary, "full": full}
        results.append(result)
        if not primary.get("ok") or not full.get("ok"):
            failed.append(name)

    summary = {"ok": not failed, "port": port, "screen_count": len(results), "failed": failed, "results": results}
    (output_dir / "reopen-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
