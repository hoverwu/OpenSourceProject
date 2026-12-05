# -*- coding: utf-8 -*-
"""Native Screen View conversion tests (hoverwu / 0.1.0)."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import ebx_native_codegen as codegen

BASE = Path(__file__).resolve().parents[1]
FIXTURE = BASE / "examples/C2_Native_Sample.screen.json"
LIVE_SCHEMA = BASE / "out/ai_socket/getScreenViewJsonSchema.json"
LIVE_SCHEMA_REASON = "live EBX schema snapshot not captured (out/ is runtime-only)"
_UNSET = object()


def load_live_schema():
    with LIVE_SCHEMA.open(encoding="utf-8") as f:
        return json.load(f)


class NativeCodegenTests(unittest.TestCase):
    def setUp(self):
        with FIXTURE.open(encoding="utf-8") as f:
            self.data = json.load(f)

    def test_converts_eight_objects_and_native_types(self):
        archive = codegen.convert(self.data, screens={"参数设定"})
        self.assertEqual(archive["header"], {"schemaVersion": "1.1", "contentType": "view"})
        objects = archive["body"]["screens"][0]["objects"]
        self.assertEqual(len(objects), 8)
        self.assertEqual([obj["objectType"] for obj in objects], [
            "Text", "Text", "Text", "Numeric", "Numeric", "Text", "Lamp", "Button"])
        self.assertEqual(objects[3]["properties"]["readValue"], "Variable://Project/rTempMeas")
        self.assertEqual(objects[4]["properties"]["value"], "Variable://Project/rSetpointHmi")
        self.assertEqual(objects[6]["properties"]["readValue"], "Variable://Project/xHeaterOn")
        self.assertTrue(objects[3]["properties"]["readOnly"])
        self.assertFalse(objects[4]["properties"]["readOnly"])

    def test_button_emits_change_screen_event(self):
        archive = codegen.convert(self.data, screens={"参数设定"})
        button = archive["body"]["screens"][0]["objects"][-1]
        self.assertEqual(button["events"], [{
            "id": "task",
            "statements": [codegen.change_screen_statement("参数设定")],
        }])

    def test_unknown_navigation_target_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "导航目标不存在"):
            codegen.convert(self.data, screens={"主监控"})

    def test_address_changes_do_not_rewrite_native_tag_reference(self):
        changed = copy.deepcopy(self.data)
        changed["tags"][0]["address"] = "D110"
        archive = codegen.convert(changed, screens={"参数设定"})
        numeric = archive["body"]["screens"][0]["objects"][3]
        self.assertEqual(numeric["properties"]["readValue"], "Variable://Project/rTempMeas")

    def test_explicit_variable_uri_is_preserved(self):
        changed = copy.deepcopy(self.data)
        uri = "Variable://[PLC_NX502]/GlobalVariables/rTempMeas"
        changed["screen"]["elements"][3]["tag"] = uri
        archive = codegen.convert(changed, screens={"参数设定"})
        numeric = archive["body"]["screens"][0]["objects"][3]
        self.assertEqual(numeric["properties"]["readValue"], uri)

    def test_device_variable_scope_builds_device_uri(self):
        archive = codegen.convert(
            self.data, screens={"参数设定"}, variable_scope="[PLC_NX502]/GlobalVariables")
        numeric = archive["body"]["screens"][0]["objects"][3]
        self.assertEqual(
            numeric["properties"]["readValue"],
            "Variable://[PLC_NX502]/GlobalVariables/rTempMeas")

    def test_string_reference_is_preserved(self):
        changed = copy.deepcopy(self.data)
        changed["screen"]["elements"][0]["text"] = "String://Project:ID[31]"
        archive = codegen.convert(changed, screens={"参数设定"})
        text = archive["body"]["screens"][0]["objects"][0]
        self.assertEqual(text["properties"]["text"], "String://Project:ID[31]")

    def test_omit_text_and_screen_rename(self):
        archive = codegen.convert(self.data, "导入测试", screens={"参数设定"}, omit_text=True)
        screen = archive["body"]["screens"][0]
        self.assertEqual(screen["name"], "导入测试")
        for obj in screen["objects"]:
            self.assertNotIn("text", obj["properties"])

    def test_cli_default_output_stays_under_out(self):
        argv = ["ebx_native_codegen.py", str(FIXTURE), "--screens", "参数设定", "--omit-text"]
        with patch.object(codegen.sys, "argv", argv), \
                patch.object(codegen, "write_json") as write, \
                patch.object(codegen.os, "makedirs"):
            self.assertEqual(codegen.main(), 0)
        self.assertEqual(
            Path(write.call_args.args[0]).as_posix(),
            "out/ai_socket/C2_Native_Sample.native.json")

    def test_import_success_requires_all_operations_and_bindings(self):
        complete = {
            "success": True,
            "changeset_result": {
                "all_ok": True,
                "per_operation": [{"success": True, "unresolved_references": []}],
            },
        }
        self.assertTrue(codegen.import_succeeded(complete))

        top_unresolved = copy.deepcopy(complete)
        top_unresolved["unresolved_references"] = [{"path": "Variable://Project/missing"}]
        self.assertFalse(codegen.import_succeeded(top_unresolved))

        operation_unresolved = copy.deepcopy(complete)
        operation_unresolved["changeset_result"]["per_operation"][0]["unresolved_references"] = [
            {"path": "Variable://Project/missing"}
        ]
        self.assertFalse(codegen.import_succeeded(operation_unresolved))

        failed_operation = copy.deepcopy(complete)
        failed_operation["changeset_result"]["per_operation"][0]["success"] = False
        self.assertFalse(codegen.import_succeeded(failed_operation))

        failed_changeset = copy.deepcopy(complete)
        failed_changeset["changeset_result"]["all_ok"] = False
        self.assertFalse(codegen.import_succeeded(failed_changeset))

    def test_import_gate_rejects_missing_empty_and_malformed_operations(self):
        malformed = [
            None,
            [],
            "success",
            {"success": True},
            {"success": True, "changeset_result": None},
            {"success": True, "changeset_result": []},
            {"success": True, "changeset_result": {"all_ok": True}},
            {"success": True, "changeset_result": {"all_ok": True, "per_operation": None}},
            {"success": True, "changeset_result": {"all_ok": True, "per_operation": {}}},
            {"success": True, "changeset_result": {"all_ok": True, "per_operation": []}},
            {"success": True, "changeset_result": {"all_ok": True, "per_operation": [None]}},
            {"success": True, "changeset_result": {"all_ok": True, "per_operation": [[]]}},
        ]
        for imported in malformed:
            with self.subTest(imported=imported):
                self.assertFalse(codegen.import_succeeded(imported))

    def test_import_gate_requires_boolean_success_at_every_level(self):
        def complete():
            return {
                "success": True,
                "changeset_result": {
                    "all_ok": True,
                    "per_operation": [{"success": True}],
                },
            }

        for level in ("import", "changeset", "operation"):
            for value in (_UNSET, False, None, 1, "true"):
                imported = complete()
                if level == "import":
                    container = imported
                    key = "success"
                elif level == "changeset":
                    container = imported["changeset_result"]
                    key = "all_ok"
                else:
                    container = imported["changeset_result"]["per_operation"][0]
                    key = "success"
                if value is _UNSET:
                    container.pop(key)
                else:
                    container[key] = value
                with self.subTest(level=level, value=value):
                    self.assertFalse(codegen.import_succeeded(imported))

    def test_import_gate_requires_empty_reference_lists_at_every_level(self):
        def complete():
            return {
                "success": True,
                "unresolved_references": [],
                "missing_references": [],
                "changeset_result": {
                    "all_ok": True,
                    "unresolved_references": [],
                    "missing_references": [],
                    "per_operation": [{
                        "success": True,
                        "unresolved_references": [],
                        "missing_references": [],
                    }],
                },
            }

        imported = complete()
        self.assertTrue(codegen.import_succeeded(imported))
        containers = [
            imported,
            imported["changeset_result"],
            imported["changeset_result"]["per_operation"][0],
        ]
        for level, container in enumerate(containers):
            for key in ("unresolved_references", "missing_references"):
                for value in ([{"path": "Variable://Project/missing"}], None, {}, "", 0, False):
                    changed = copy.deepcopy(imported)
                    target = [
                        changed,
                        changed["changeset_result"],
                        changed["changeset_result"]["per_operation"][0],
                    ][level]
                    target[key] = value
                    with self.subTest(level=level, key=key, value=value):
                        self.assertFalse(codegen.import_succeeded(changed))

        missing = complete()
        for container in (
            missing,
            missing["changeset_result"],
            missing["changeset_result"]["per_operation"][0],
        ):
            container.pop("unresolved_references")
            container.pop("missing_references")
        self.assertTrue(codegen.import_succeeded(missing))

    def test_verify_readback_ignores_default_events(self):
        archive = codegen.convert(self.data, screens={"参数设定"}, omit_text=True)
        readback = copy.deepcopy(archive)
        readback = {"screen": readback["body"]["screens"][0]}
        for obj in readback["screen"]["objects"]:
            obj["events"].append({"id": "clicked", "statements": []})
        self.assertTrue(codegen.verify_readback(readback, archive)["ok"])

    def test_verify_readback_accepts_uniform_state_array_scalar(self):
        archive = codegen.convert(self.data, screens={"参数设定"}, omit_text=True)
        obj = archive["body"]["screens"][0]["objects"][0]
        obj["properties"]["fill"] = ["#FFFFFFFF", "#FFFFFFFF", "#FFFFFFFF"]
        readback = {"screen": copy.deepcopy(archive["body"]["screens"][0])}
        readback["screen"]["objects"][0]["properties"]["fill"] = "#FFFFFFFF"
        result = codegen.verify_readback(readback, archive)
        self.assertTrue(result["ok"], result["errors"])

    def test_verify_readback_detects_geometry_and_event_changes(self):
        archive = codegen.convert(self.data, screens={"参数设定"}, omit_text=True)
        readback = {"screen": copy.deepcopy(archive["body"]["screens"][0])}
        readback["screen"]["objects"][0]["properties"]["x"] += 1
        readback["screen"]["objects"][-1]["events"] = []
        result = codegen.verify_readback(readback, archive)
        self.assertFalse(result["ok"])
        self.assertTrue(any("x 不一致" in error for error in result["errors"]))
        self.assertTrue(any("事件 task 不一致" in error for error in result["errors"]))
    def rectangle_data(self):
        data = copy.deepcopy(self.data)
        data["tags"] = []
        data["used_tags"] = []
        data["screen"]["elements"] = [{
            "id": "rect-1", "name": "边框", "type": "rectangle", "ebx_kind": "矩形",
            "x": 10, "y": 20, "w": 120, "h": 60,
            "frame_color": "#FF112233", "fill": "#80112233", "style": "solidLine",
            "frame_radius": 4, "rotation": 0, "visible": True, "pinned": False,
            "comment": "static rectangle",
        }]
        data["screen"]["element_count"] = 1
        return data

    def ellipse_data(self):
        data = self.rectangle_data()
        element = data["screen"]["elements"][0]
        element["type"] = "ellipse"
        element["ebx_kind"] = "椭圆"
        element.pop("frame_radius")
        return data

    def test_rectangle_maps_native_properties(self):
        archive = codegen.convert(self.rectangle_data())
        obj = archive["body"]["screens"][0]["objects"][0]
        self.assertEqual(obj["objectType"], "Rectangle")
        self.assertEqual(obj["properties"], {
            "x": 10, "y": 20, "width": 120, "height": 60,
            "frameColor": "#FF112233", "fill": "#80112233", "style": "solidLine",
            "frameRadius": 4, "rotation": "0deg", "visible": True, "pinned": False,
            "comment": "static rectangle",
        })
        self.assertEqual(obj["events"], [])

    @unittest.skipUnless(LIVE_SCHEMA.exists(), LIVE_SCHEMA_REASON)
    def test_rectangle_archive_validates_against_saved_live_schema(self):
        archive = codegen.convert(self.rectangle_data())
        schema = load_live_schema()
        result = codegen.validate_native_schema(archive, schema, "1.4")
        self.assertTrue(result["ok"], result)

    def test_rectangle_rejects_unsupported_fields_directly(self):
        for key, value in (("text", "String://Project:ID[1]"), ("tag", "rTempMeas"), ("readonly", False)):
            with self.subTest(key=key):
                data = self.rectangle_data()
                data["screen"]["elements"][0][key] = value
                with self.assertRaisesRegex(ValueError, "Shape 不支持字段"):
                    codegen.convert(data)

    def test_ellipse_maps_shared_shape_properties(self):
        archive = codegen.convert(self.ellipse_data())
        obj = archive["body"]["screens"][0]["objects"][0]
        self.assertEqual(obj["objectType"], "Ellipse")
        self.assertEqual(obj["properties"]["frameColor"], "#FF112233")
        self.assertEqual(obj["properties"]["fill"], "#80112233")
        self.assertNotIn("frameRadius", obj["properties"])

    @unittest.skipUnless(LIVE_SCHEMA.exists(), LIVE_SCHEMA_REASON)
    def test_ellipse_archive_validates_against_saved_live_schema(self):
        archive = codegen.convert(self.ellipse_data())
        schema = load_live_schema()
        result = codegen.validate_native_schema(archive, schema, "1.4")
        self.assertTrue(result["ok"], result)

    def test_ellipse_rejects_rectangle_only_radius(self):
        data = self.ellipse_data()
        data["screen"]["elements"][0]["frame_radius"] = 4
        with self.assertRaisesRegex(ValueError, "Ellipse 不支持 frameRadius"):
            codegen.convert(data)

    def test_verify_readback_detects_rectangle_property_change(self):
        archive = codegen.convert(self.rectangle_data())
        readback = {"screen": copy.deepcopy(archive["body"]["screens"][0])}
        readback["screen"]["objects"][0]["properties"]["frameColor"] = "#FF000000"
        result = codegen.verify_readback(readback, archive)
        self.assertFalse(result["ok"])
        self.assertTrue(any("frameColor 不一致" in error for error in result["errors"]))

    def styled_data(self):
        data = copy.deepcopy(self.data)
        data["tags"] = []
        data["used_tags"] = []
        data["screen"]["elements"] = [
            {
                "id": "styled-text", "name": "样式文字", "type": "text_input", "ebx_kind": "文本输入",
                "x": 10, "y": 20, "w": 180, "h": 36, "text": "样式验证",
                "fill": "#00FFFFFF", "border": {"style": "noPen"},
                "font_color": "#FFFFFFFF", "font_size": 18, "font_bold": True,
                "alignment": {"horizontal": "center", "vertical": "center"},
                "visible": True, "pinned": False, "comment": "styled text",
            },
            {
                "id": "styled-button", "name": "样式按钮", "type": "text_input", "ebx_kind": "文本输入",
                "x": 10, "y": 60, "w": 180, "h": 44, "text": "按钮",
                "fill": "#2F7BFFFF", "border": {"style": "noPen"},
                "font_color": "#FFFFFFFF", "font_size": 14,
                "font_bold": True, "alignment": {"horizontal": "center", "vertical": "center"},
                "visible": True, "pinned": False, "comment": "styled button",
            },
        ]
        data["screen"]["element_count"] = 2
        return data

    def test_text_and_button_style_properties_are_mapped(self):
        archive = codegen.convert(self.styled_data())
        text_props = archive["body"]["screens"][0]["objects"][0]["properties"]
        button_props = archive["body"]["screens"][0]["objects"][1]["properties"]
        self.assertEqual(text_props["fontColor"], "#FFFFFFFF")
        self.assertEqual(text_props["fontSize"], "18px")
        self.assertTrue(text_props["fontBold"])
        self.assertEqual(text_props["alignment"], {"horizontal": "center", "vertical": "center"})
        self.assertIsNone(text_props["picture"])
        self.assertIsNone(button_props["picture"])
        self.assertEqual(button_props["fill"], "#2F7BFFFF")
        self.assertEqual(button_props["text"], "按钮")

    @unittest.skipUnless(LIVE_SCHEMA.exists(), LIVE_SCHEMA_REASON)
    def test_styled_archive_validates_against_saved_live_schema(self):
        archive = codegen.convert(self.styled_data())
        schema = load_live_schema()
        result = codegen.validate_native_schema(archive, schema, "1.4")
        self.assertTrue(result["ok"], result)

    @unittest.skipUnless(LIVE_SCHEMA.exists(), LIVE_SCHEMA_REASON)
    def test_inline_literal_static_text_is_rejected_by_native_schema(self):
        data = copy.deepcopy(self.styled_data())
        element = data["screen"]["elements"][0]
        element["type"] = "static_text"
        element["ebx_kind"] = "文本"
        schema = load_live_schema()
        result = codegen.validate_native_schema(codegen.convert(data), schema, "1.4")
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "NATIVE_SCHEMA_VALIDATION_FAILED")

    def test_verify_readback_detects_font_style_change(self):
        archive = codegen.convert(self.styled_data())
        readback = {"screen": copy.deepcopy(archive["body"]["screens"][0])}
        readback["screen"]["objects"][0]["properties"]["fontColor"] = "#FF000000"
        result = codegen.verify_readback(readback, archive)
        self.assertFalse(result["ok"])
        self.assertTrue(any("fontColor 不一致" in error for error in result["errors"]))


class NativeImportTests(unittest.TestCase):
    def setUp(self):
        with FIXTURE.open(encoding="utf-8") as f:
            self.data = json.load(f)
        self.archive = codegen.convert(self.data, "安全导入", screens={"参数设定"}, omit_text=True)
        self.schema = {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "$id": "test.screen.schema.json",
            "schema_version": "1.4",
            "type": "object",
            "required": ["header", "body"],
            "properties": {
                "header": {"type": "object", "required": ["schemaVersion", "contentType"]},
                "body": {"type": "object", "required": ["screens", "windows"]},
            },
        }

    def fake_client(self, conflicts=None, imported=_UNSET, full_screen=None, export_screen=None):
        calls = []

        case = self

        class FakeClient:
            def call(self, method, params):
                calls.append((method, copy.deepcopy(params)))
                if method == "getScreenViewJsonSchema":
                    result = copy.deepcopy(case.schema)
                elif method == "detectImportConflicts":
                    result = conflicts or {"has_conflicts": False, "conflict_count": 0, "conflicts": []}
                elif method == "importScreenView":
                    if imported is _UNSET:
                        result = {
                            "success": True,
                            "changeset_result": {
                                "all_ok": True,
                                "per_operation": [{"success": True}],
                            },
                        }
                    else:
                        result = copy.deepcopy(imported)
                elif method == "getViewByScreenName":
                    result = {"screen": copy.deepcopy(full_screen or case.archive["body"]["screens"][0])}
                elif method == "exportScreenView":
                    exported = copy.deepcopy(case.archive)
                    if export_screen is not None:
                        exported["body"]["screens"][0] = copy.deepcopy(export_screen)
                    result = {"archive": exported}
                elif method == "getDiagnostics":
                    result = {"running": True}
                else:
                    raise AssertionError(method)
                return {"ok": True, "result": result, "schema_version": "1.4"}

        return FakeClient(), calls

    def test_import_gate_failure_stops_before_readback(self):
        unresolved = {
            "success": True,
            "changeset_result": {
                "all_ok": True,
                "per_operation": [{
                    "success": True,
                    "unresolved_references": [{"path": "Variable://Project/missing"}],
                }],
            },
        }
        missing = {
            "success": True,
            "changeset_result": {
                "all_ok": True,
                "missing_references": [{"path": "Variable://Project/missing"}],
                "per_operation": [{"success": True}],
            },
        }
        for imported in (unresolved, missing, None):
            with self.subTest(imported=imported), tempfile.TemporaryDirectory(dir=BASE / "out") as temp:
                client, calls = self.fake_client(imported=imported)
                result = codegen.import_archive(client, self.archive, temp)
                self.assertFalse(result["ok"])
                self.assertEqual(result["code"], "IMPORT_FAILED")
                methods = [method for method, _ in calls]
                self.assertIn("importScreenView", methods)
                self.assertNotIn("getViewByScreenName", methods)
                self.assertNotIn("exportScreenView", methods)
                self.assertNotIn("getDiagnostics", methods)

    def test_single_anonymous_operation_is_not_compared_to_object_count(self):
        imported = {
            "success": True,
            "changeset_result": {
                "all_ok": True,
                "per_operation": [{
                    "created_entity_name": "",
                    "created_instance_name": "",
                    "error_code": "",
                    "message": "",
                    "success": True,
                    "unresolved_references": [],
                }],
            },
        }
        client, _ = self.fake_client(imported=imported)
        with tempfile.TemporaryDirectory(dir=BASE / "out") as temp:
            result = codegen.import_archive(client, self.archive, temp)
        self.assertTrue(result["ok"])
        self.assertEqual(result["verification"]["expected_objects"], 8)
        self.assertEqual(len(imported["changeset_result"]["per_operation"]), 1)
        self.assertTrue(result["save_required"])
        self.assertFalse(result["project_file_written"])
        self.assertIn("ebx_save_as", result["hint"])

    def test_full_export_mismatch_is_independent_of_primary_readback(self):
        changed = copy.deepcopy(self.archive["body"]["screens"][0])
        changed["objects"][0]["properties"]["x"] += 1
        client, _ = self.fake_client(export_screen=changed)
        with tempfile.TemporaryDirectory(dir=BASE / "out") as temp:
            result = codegen.import_archive(client, self.archive, temp)
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "READBACK_MISMATCH")
        self.assertTrue(result["verification"]["ok"])
        self.assertFalse(result["verification_full"]["ok"])

    def test_conflict_aborts_before_import(self):
        client, calls = self.fake_client(conflicts={
            "has_conflicts": True, "conflict_count": 1, "conflicts": ["安全导入"]})
        result = codegen.import_archive(client, self.archive)
        self.assertFalse(result["ok"])
        self.assertEqual(result["code"], "IMPORT_CONFLICT")
        self.assertNotIn("importScreenView", [method for method, _ in calls])

    def test_dry_run_validates_schema_and_conflicts_without_import(self):
        client, calls = self.fake_client()
        result = codegen.import_archive(client, self.archive, dry_run=True)
        self.assertTrue(result["ok"])
        self.assertEqual(result["code"], "DRY_RUN_OK")
        self.assertTrue(result["schema"]["ok"])
        self.assertEqual(result["schema"]["schema_version"], "1.4")
        self.assertFalse(result["save_required"])
        self.assertFalse(result["project_file_written"])
        self.assertNotIn("importScreenView", [method for method, _ in calls])

    def test_schema_failure_blocks_import(self):
        archive = copy.deepcopy(self.archive)
        archive["header"]["schemaVersion"] = "9.9"
        self.schema["properties"]["header"]["properties"] = {
            "schemaVersion": {"const": "1.1"}, "contentType": {"const": "view"}}
        client, calls = self.fake_client()
        result = codegen.import_archive(client, archive)
        self.assertEqual(result["code"], "NATIVE_SCHEMA_VALIDATION_FAILED")
        self.assertNotIn("detectImportConflicts", [method for method, _ in calls])

        self.schema = []
        client, calls = self.fake_client()
        result = codegen.import_archive(client, archive)
        self.assertEqual(result["code"], "INVALID_NATIVE_SCHEMA")
        self.assertNotIn("detectImportConflicts", [method for method, _ in calls])

    def test_readback_mismatch_is_failure_and_writes_evidence(self):
        changed = copy.deepcopy(self.archive["body"]["screens"][0])
        changed["objects"][0]["properties"]["x"] += 1
        client, _ = self.fake_client(full_screen=changed, export_screen=changed)
        with tempfile.TemporaryDirectory(dir=BASE / "out") as temp:
            result = codegen.import_archive(client, self.archive, temp)
            self.assertFalse(result["ok"])
            self.assertEqual(result["code"], "READBACK_MISMATCH")
            self.assertFalse(result["verification_full"]["ok"])
            self.assertTrue((Path(temp) / "native_codegen_evidence.json").is_file())
            self.assertTrue((Path(temp) / "native_codegen_archive.json").is_file())


if __name__ == "__main__":
    unittest.main()
