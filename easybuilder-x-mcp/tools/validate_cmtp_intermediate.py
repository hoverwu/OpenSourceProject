#!/usr/bin/env python3
"""Validate cmtp-intermediate/1.0 structure and cross-references offline."""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator

BASE = Path(__file__).resolve().parents[1]
DEFAULT_SCHEMA = BASE / "coordination" / "schemas" / "cmtp-intermediate-1.0.schema.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def objects_by_container(model: dict) -> list[tuple[dict, dict]]:
    pairs = []
    for container in model.get("screens", []) + model.get("windows", []):
        for obj in container.get("objects", []):
            pairs.append((container, obj))
    return pairs


def semantic_errors(model: dict) -> list[str]:
    errors = []
    object_pairs = objects_by_container(model)
    objects = {obj.get("id"): obj for _, obj in object_pairs if obj.get("id")}
    screens = {item.get("id"): item for item in model.get("screens", []) if item.get("id")}
    windows = {item.get("id"): item for item in model.get("windows", []) if item.get("id")}
    devices = {item.get("id"): item for item in model.get("devices", []) if item.get("id")}
    variables = {item.get("id"): item for item in model.get("variables", []) if item.get("id")}
    strings = {item.get("id"): item for item in model.get("strings", []) if item.get("id")}
    resources = {item.get("id"): item for item in model.get("resources", []) if item.get("id")}
    macros = {item.get("id"): item for item in model.get("macros", []) if item.get("id")}
    templates = {item.get("id"): item for item in model.get("templates", []) if item.get("id")}
    unsupported = model.get("unsupported", [])

    groups = [
        ("project", [model.get("project", {})]),
        ("device", model.get("devices", [])),
        ("variable", model.get("variables", [])),
        ("string", model.get("strings", [])),
        ("resource", model.get("resources", [])),
        ("screen", model.get("screens", [])),
        ("window", model.get("windows", [])),
        ("macro", model.get("macros", [])),
        ("template", model.get("templates", [])),
        ("unsupported", unsupported),
        ("object", [obj for _, obj in object_pairs]),
    ]
    seen = {}
    for kind, items in groups:
        for item in items:
            identifier = item.get("id")
            if not identifier:
                continue
            if identifier in seen:
                errors.append(f"duplicate id {identifier!r}: {seen[identifier]} and {kind}")
            else:
                seen[identifier] = kind

    container_names = [item.get("name") for item in model.get("screens", []) + model.get("windows", [])]
    duplicate_names = [name for name, count in Counter(container_names).items() if count > 1]
    errors.extend(f"duplicate screen/window name {name!r}" for name in duplicate_names)

    for variable in model.get("variables", []):
        device_id = variable.get("device_id")
        if device_id is not None and device_id not in devices:
            errors.append(f"variable {variable.get('id')}: missing device {device_id}")

    for resource in model.get("resources", []):
        resource_id = resource.get("id")
        frame_ids = [frame.get("id") for frame in resource.get("frames", [])]
        duplicates = [frame_id for frame_id, count in Counter(frame_ids).items() if count > 1]
        errors.extend(f"resource {resource_id}: duplicate frame id {frame_id}" for frame_id in duplicates)
        for state in resource.get("states", []):
            for frame_id in state.get("frame_ids", []):
                if frame_id not in frame_ids:
                    errors.append(f"resource {resource_id}: state {state.get('name')} references missing frame {frame_id}")

    def check_action(action: dict, owner: str, allow_template_target: bool = False):
        action_type = action.get("type")
        if action_type == "change_screen":
            target = action.get("target")
            if target not in screens and target not in windows:
                errors.append(f"{owner}: change_screen target {target!r} does not exist")
        elif action_type == "invoke_macro":
            macro_id = action.get("macro_id")
            if macro_id not in macros:
                errors.append(f"{owner}: missing macro {macro_id}")
        elif action_type == "set_property":
            target = action.get("target")
            allowed = set(objects) | set(screens) | set(windows)
            if allow_template_target:
                allowed |= set(templates)
            if target not in allowed:
                errors.append(f"{owner}: set_property target {target!r} does not exist")

    for container, obj in object_pairs:
        object_id = obj.get("id")
        status = obj.get("mapping_status")
        if status in {"mapped", "partial"} and not obj.get("target_type"):
            errors.append(f"object {object_id}: {status} requires target_type")
        if status == "unsupported" and obj.get("target_type") not in {None, "unsupported"}:
            errors.append(f"object {object_id}: unsupported target_type must be null or 'unsupported'")
        for binding in obj.get("bindings", []):
            kind = binding.get("kind")
            ref = binding.get("ref")
            if kind == "constant":
                if ref is not None:
                    errors.append(f"object {object_id}: constant binding must use ref=null")
                continue
            if kind == "variable" and ref not in variables:
                errors.append(f"object {object_id}: missing variable binding {ref}")
            elif kind == "string" and ref not in strings:
                errors.append(f"object {object_id}: missing string binding {ref}")
            elif kind == "resource" and ref not in resources:
                errors.append(f"object {object_id}: missing resource binding {ref}")
            elif kind == "property":
                if not isinstance(ref, str) or "/" not in ref:
                    errors.append(f"object {object_id}: property binding ref must be 'object_id/property'")
                else:
                    target_id, target_property = ref.split("/", 1)
                    if target_id not in objects or not target_property:
                        errors.append(f"object {object_id}: invalid property binding {ref}")
        for resource_id in obj.get("resource_refs", []):
            if resource_id not in resources:
                errors.append(f"object {object_id}: missing resource {resource_id}")
        template_id = obj.get("template_ref")
        if template_id is not None and template_id not in templates:
            errors.append(f"object {object_id}: missing template {template_id}")
        for child_id in obj.get("children", []):
            if child_id not in objects:
                errors.append(f"object {object_id}: missing child {child_id}")
            elif child_id == object_id:
                errors.append(f"object {object_id}: cannot contain itself")
        event_ids = [event.get("id") for event in obj.get("events", [])]
        errors.extend(
            f"object {object_id}: duplicate event id {event_id}"
            for event_id, count in Counter(event_ids).items() if count > 1
        )
        for event in obj.get("events", []):
            for action in event.get("actions", []):
                check_action(action, f"object {object_id}/event {event.get('id')}")

    for container in model.get("screens", []) + model.get("windows", []):
        background = container.get("background_resource_id")
        if background is not None and background not in resources:
            errors.append(f"container {container.get('id')}: missing background resource {background}")

    for template in model.get("templates", []):
        template_id = template.get("id")
        for member_id in template.get("member_object_ids", []):
            if member_id not in objects:
                errors.append(f"template {template_id}: missing member object {member_id}")
        for method in template.get("methods", []):
            for action in method.get("actions", []):
                check_action(action, f"template {template_id}/method {method.get('name')}", allow_template_target=True)
        for event in template.get("events", []):
            for action in event.get("actions", []):
                check_action(action, f"template {template_id}/event {event.get('id')}", allow_template_target=True)

    known_refs = set(objects) | set(screens) | set(windows) | set(variables) | set(resources) | set(macros) | set(templates)
    for item in unsupported:
        if item.get("source_ref") not in known_refs:
            errors.append(f"unsupported {item.get('id')}: missing source_ref {item.get('source_ref')}")

    coverage = model.get("coverage", {})
    status_counts = Counter(obj.get("mapping_status") for _, obj in object_pairs)
    expected_coverage = {
        "source_object_count": len(object_pairs),
        "mapped_count": status_counts.get("mapped", 0),
        "partial_count": status_counts.get("partial", 0),
        "unsupported_count": len(unsupported),
    }
    for field, expected in expected_coverage.items():
        if coverage.get(field) != expected:
            errors.append(f"coverage.{field}: actual={coverage.get(field)!r} expected={expected!r}")
    unsupported_refs = {item.get("source_ref") for item in unsupported}
    for _, obj in object_pairs:
        if obj.get("mapping_status") == "unsupported" and obj.get("id") not in unsupported_refs:
            errors.append(f"object {obj.get('id')}: unsupported object missing unsupported item")
    return errors


def semantic_warnings(model: dict) -> list[str]:
    warnings = []
    for container, obj in objects_by_container(model):
        geometry = obj.get("geometry", {})
        if (
            geometry.get("x", 0) < 0
            or geometry.get("y", 0) < 0
            or geometry.get("x", 0) + geometry.get("width", 0) > container.get("width", 0)
            or geometry.get("y", 0) + geometry.get("height", 0) > container.get("height", 0)
        ):
            warnings.append(f"object {obj.get('id')}: geometry extends outside {container.get('id')}")
    return warnings


def validate(model: dict, schema: dict) -> dict:
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    schema_errors = sorted(validator.iter_errors(model), key=lambda error: list(error.absolute_path))
    errors = [
        f"schema {'/'.join(str(part) for part in error.absolute_path) or '<root>'}: {error.message}"
        for error in schema_errors
    ]
    if not schema_errors:
        errors.extend(semantic_errors(model))
    warnings = semantic_warnings(model) if not schema_errors else []
    object_pairs = objects_by_container(model)
    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "counts": {
            "devices": len(model.get("devices", [])),
            "variables": len(model.get("variables", [])),
            "strings": len(model.get("strings", [])),
            "resources": len(model.get("resources", [])),
            "screens": len(model.get("screens", [])),
            "windows": len(model.get("windows", [])),
            "objects": len(object_pairs),
            "macros": len(model.get("macros", [])),
            "templates": len(model.get("templates", [])),
            "unsupported": len(model.get("unsupported", [])),
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    input_path = args.input.resolve()
    schema_path = args.schema.resolve()
    output = args.output.resolve() if args.output else None
    if output and output.exists():
        print(f"refusing to overwrite: {output}", file=sys.stderr)
        return 2
    try:
        model = load_json(input_path)
        schema = load_json(schema_path)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    result = validate(model, schema)
    report = {
        "schema": "cmtp-intermediate-validation/1.0",
        "recorded_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "input": str(input_path),
        "schema_path": str(schema_path),
        **result,
    }
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if output:
        with output.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(payload)
    print(payload, end="")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
