#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Convert a project-independent screen spec to ebx-screen/1.0.

The spec is deliberately neutral: it contains no tool paths, no project names
and no hard-coded page layout. One spec can describe a single screen or a list
of screens. The output is the intermediate format consumed by
tools/ebx_native_codegen.py.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SPEC_SCHEMA = "ebx-screen-spec/1.0"
INTERMEDIATE_SCHEMA = "ebx-screen/1.0"

CLAIMS = {"source_backed", "visual_reconstruction", "marker"}

# spec type -> (intermediate type, ebx_kind)
TYPE_RULES = {
    "rectangle": ("rectangle", "矩形"),
    "ellipse": ("ellipse", "椭圆"),
    "text": ("text_input", "文本输入"),
    "button": ("text_input", "文本输入"),
    "numeric": ("numeric_display", "数值"),
    "lamp": ("indicator", "指示灯"),
}

SHAPE_STYLE_KEYS = ("fill", "frame_color", "style", "rotation", "frame_radius")
TEXT_STYLE_KEYS = (
    "fill", "border", "font_color", "font_size", "font_bold", "font_italic",
    "font_underline", "alignment", "visible", "pinned", "rotation", "comment",
)
COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{8}$")
STRING_REF_RE = re.compile(r"^String://.+:ID\[[0-9]+\]$")
ALIGNMENT_H = {"left", "center", "right"}
ALIGNMENT_V = {"top", "center", "bottom"}


class SpecError(ValueError):
    pass


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise SpecError(message)


def _validate_element(element: dict, index: int) -> None:
    label = "%s[%d]" % ("element", index)
    _require(isinstance(element, dict), label + " must be an object")
    for key in ("id", "name", "type", "x", "y", "w", "h"):
        _require(key in element, label + " missing " + key)
    _require(isinstance(element["id"], str) and element["id"], label + " id must be a non-empty string")
    _require(isinstance(element["name"], str) and element["name"], label + " name must be a non-empty string")
    spec_type = element["type"]
    _require(spec_type in TYPE_RULES, label + " unsupported type %r" % spec_type)
    for key in ("x", "y", "w", "h"):
        value = element[key]
        _require(isinstance(value, (int, float)) and not isinstance(value, bool), label + " " + key + " must be numeric")
    _require(element["w"] > 0 and element["h"] > 0, label + " w/h must be positive")
    for key in ("fill", "frame_color", "font_color"):
        if key in element:
            _require(isinstance(element[key], str) and COLOR_RE.match(element[key]), label + " " + key + " must be #RRGGBBAA")
    if "alignment" in element:
        alignment = element["alignment"]
        _require(isinstance(alignment, dict) and set(alignment) == {"horizontal", "vertical"}, label + " alignment must have horizontal/vertical")
        _require(alignment["horizontal"] in ALIGNMENT_H and alignment["vertical"] in ALIGNMENT_V, label + " invalid alignment")
    if "font_size" in element:
        value = element["font_size"]
        _require(isinstance(value, int) and not isinstance(value, bool) and 5 <= value <= 255, label + " font_size must be 5..255")
    for key in ("font_bold", "font_italic", "font_underline", "visible", "pinned"):
        if key in element:
            _require(isinstance(element[key], bool), label + " " + key + " must be boolean")
    if spec_type in ("text", "button") and "text_ref" not in element:
        _require("text" in element and isinstance(element["text"], str), label + " text/button requires literal text")
    if "text_ref" in element:
        _require(isinstance(element["text_ref"], str) and STRING_REF_RE.match(element["text_ref"]),
                 label + " text_ref must be a String://...:ID[n] reference")
        _require(spec_type == "button" and "action" in element,
                 label + " text_ref is only valid for button elements with an action")
    if spec_type in ("numeric", "lamp"):
        _require("tag" in element and isinstance(element["tag"], str) and element["tag"], label + " numeric/lamp requires tag")
    if "action" in element:
        action = element["action"]
        _require(isinstance(action, dict) and action.get("type") == "switch_screen" and isinstance(action.get("target"), str),
                 label + " action must be {type:switch_screen,target:<screen>}")


def _build_element(element: dict, index: int, claim: str) -> dict:
    spec_type = element["type"]
    if spec_type == "button" and "action" in element:
        _require(claim == "source_backed",
                 "button[%d] has an action; switch_screen actions require claim=source_backed and String resources" % index)
        _require("text_ref" in element,
                 "button[%d] has an action but no text_ref; Button.text needs a String://...:ID[n] reference" % index)
        middle_type, kind = "button", "按钮"
    else:
        middle_type, kind = TYPE_RULES[spec_type]

    out = {
        "id": element["id"],
        "name": element["name"],
        "type": middle_type,
        "ebx_kind": kind,
        "x": element["x"],
        "y": element["y"],
        "w": element["w"],
        "h": element["h"],
        "visible": element.get("visible", True),
        "pinned": element.get("pinned", False),
    }

    if middle_type in ("rectangle", "ellipse"):
        for key in SHAPE_STYLE_KEYS:
            if key in element:
                out[key] = element[key]
        if middle_type == "ellipse" and "frame_radius" in out:
            del out["frame_radius"]
    elif middle_type == "text_input":
        out["text"] = element["text"]
        out["fill"] = element.get("fill", "#FFFFFF00")
        out["border"] = element.get("border", {"style": "noPen"})
        default_align = "center" if spec_type == "button" else "left"
        out["alignment"] = element.get("alignment", {"horizontal": default_align, "vertical": "center"})
        for key in TEXT_STYLE_KEYS:
            if key in element and key not in ("alignment", "comment"):
                out[key] = element[key]
    elif middle_type == "button":
        out["label"] = element["text_ref"]
        out["alignment"] = element.get("alignment", {"horizontal": "center", "vertical": "center"})
        out["task"] = {"type": "switch_screen", "target": element["action"]["target"]}
        for key in ("font_color", "font_size", "font_bold", "visible", "pinned", "comment"):
            if key in element:
                out[key] = element[key]
    elif middle_type == "numeric_display":
        out["tag"] = element["tag"]
        if "readonly" in element:
            out["readonly"] = element["readonly"]
    elif middle_type == "indicator":
        out["tag"] = element["tag"]

    comment = element.get("comment")
    if claim == "visual_reconstruction" and not comment:
        comment = "视觉重建对象；几何与文字来自基线渲染，非源设计对象模型"
    elif claim == "marker" and not comment:
        comment = "source marker；几何为合成，不代表源对象类型或绑定"
    if comment is not None:
        out["comment"] = comment
    return out


def build_screen(screen: dict, claim: str, tags: list | None, used_tags: list | None) -> dict:
    _require(isinstance(screen, dict), "screen must be an object")
    for key in ("name", "width", "height", "elements"):
        _require(key in screen, "screen missing " + key)
    _require(isinstance(screen["name"], str) and screen["name"], "screen.name must be a non-empty string")
    for key in ("width", "height"):
        _require(isinstance(screen[key], int) and screen[key] > 0, "screen.%s must be a positive integer" % key)
    _require(isinstance(screen["elements"], list), "screen.elements must be a list")
    _require(screen["elements"], "screen.elements must not be empty")

    seen_ids, seen_names = set(), set()
    elements = []
    for index, raw in enumerate(screen["elements"]):
        _validate_element(raw, index)
        _require(raw["id"] not in seen_ids, "duplicate element id: " + raw["id"])
        _require(raw["name"] not in seen_names, "duplicate element name: " + raw["name"])
        seen_ids.add(raw["id"])
        seen_names.add(raw["name"])
        out = _build_element(raw, index, claim)
        if out["x"] < 0 or out["y"] < 0 or out["x"] + out["w"] > screen["width"] or out["y"] + out["h"] > screen["height"]:
            raise SpecError("element out of screen bounds: " + raw["name"])
        elements.append(out)

    return {
        "schema": INTERMEDIATE_SCHEMA,
        "screen": {
            "name": screen["name"],
            "width": screen["width"],
            "height": screen["height"],
            "element_count": len(elements),
            "elements": elements,
        },
        "tags": tags or [],
        "used_tags": used_tags or [],
    }


def _safe_filename(name: str) -> str:
    cleaned = re.sub(r"[\\/:*?\"<>|]+", "_", name).strip()
    return cleaned or "screen"


def _write(path: Path, data: dict, force: bool) -> None:
    if path.exists() and not force:
        raise SpecError("refusing to overwrite existing file: %s (use --force)" % path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, help="path to ebx-screen-spec/1.0 JSON")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--output", help="output path for a single-screen spec")
    group.add_argument("--output-dir", help="output directory for a multi-screen spec")
    parser.add_argument("--force", action="store_true", help="overwrite existing output files")
    args = parser.parse_args()

    try:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        if spec.get("schema") != SPEC_SCHEMA:
            raise SpecError("spec.schema must be " + SPEC_SCHEMA)
        claim = spec.get("claim", "visual_reconstruction")
        if claim not in CLAIMS:
            raise SpecError("claim must be one of %s" % sorted(CLAIMS))
        tags = spec.get("tags", [])
        used_tags = spec.get("used_tags", [])
        if "screens" in spec:
            if "screen" in spec:
                raise SpecError("spec must not contain both screen and screens")
            if not args.output_dir:
                raise SpecError("multi-screen spec requires --output-dir")
            screens = spec["screens"]
            if not isinstance(screens, list) or not screens:
                raise SpecError("screens must be a non-empty list")
            written = []
            for screen in screens:
                built = build_screen(screen, claim, tags, used_tags)
                path = Path(args.output_dir) / (_safe_filename(built["screen"]["name"]) + ".screen.json")
                _write(path, built, args.force)
                written.append({"name": built["screen"]["name"], "path": str(path), "elements": built["screen"]["element_count"]})
            print(json.dumps({"ok": True, "screens": written}, ensure_ascii=False, indent=2))
        else:
            if "screen" not in spec:
                raise SpecError("spec must contain screen or screens")
            if not args.output:
                raise SpecError("single-screen spec requires --output")
            built = build_screen(spec["screen"], claim, tags, used_tags)
            _write(Path(args.output), built, args.force)
            print(json.dumps({"ok": True, "screens": [{"name": built["screen"]["name"], "path": args.output,
                                                        "elements": built["screen"]["element_count"]}]}, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
