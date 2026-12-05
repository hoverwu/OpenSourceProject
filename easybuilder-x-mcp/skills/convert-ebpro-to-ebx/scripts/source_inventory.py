#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Record identity and optional PDF visual baseline for an EBPro source project.

Read-only. Computes hashes and sizes, optionally renders a PDF page with
PyMuPDF when available. Never modifies the source project.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help=".cmtp/.emtp source project")
    parser.add_argument("--pdf", help="optional exported PDF visual baseline")
    parser.add_argument("--pdf-page", type=int, default=1, help="1-based page to render")
    parser.add_argument("--zoom", type=float, default=2.5, help="render zoom for the PDF page")
    parser.add_argument("--render-png", help="optional output path for rendered page")
    parser.add_argument("--output", required=True, help="output inventory JSON")
    args = parser.parse_args()

    source = Path(args.source)
    result = {
        "captured_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "source": {
            "path": str(source.resolve()),
            "size": source.stat().st_size,
            "sha256": sha256(source),
            "header_hex": source.open("rb").read(16).hex(),
        },
        "pdf": None,
        "baseline_render": None,
        "warnings": [],
    }

    if args.pdf:
        pdf = Path(args.pdf)
        result["pdf"] = {"path": str(pdf.resolve()), "size": pdf.stat().st_size, "sha256": sha256(pdf)}
        if args.render_png:
            try:
                import fitz  # PyMuPDF
                document = fitz.open(str(pdf))
                if not 1 <= args.pdf_page <= document.page_count:
                    raise ValueError("pdf-page out of range: 1..%d" % document.page_count)
                pixmap = document[args.pdf_page - 1].get_pixmap(matrix=fitz.Matrix(args.zoom, args.zoom))
                output = Path(args.render_png)
                output.parent.mkdir(parents=True, exist_ok=True)
                pixmap.save(str(output))
                result["baseline_render"] = {
                    "path": str(output.resolve()), "page": args.pdf_page,
                    "zoom": args.zoom, "size": output.stat().st_size,
                    "sha256": sha256(output),
                    "logical_size": [document[args.pdf_page - 1].rect.width, document[args.pdf_page - 1].rect.height],
                }
            except Exception as exc:  # pragma: no cover - environment dependent
                result["warnings"].append("PDF render unavailable: %s" % exc)

    Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
