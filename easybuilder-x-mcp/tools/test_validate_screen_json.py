# -*- coding: utf-8 -*-
"""validate_screen_json regression tests (hoverwu / 0.1.0)."""
import copy
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import validate_screen_json as validator

BASE = Path(__file__).resolve().parents[1]
FIXTURE = BASE / "examples/C2_Native_Sample.screen.json"
SCREENS = {"主监控", "参数设定", "报警与趋势", "手动维护"}


class ValidateScreenJsonTests(unittest.TestCase):
    def setUp(self):
        with FIXTURE.open(encoding="utf-8") as f:
            self.data = json.load(f)

    def check(self, data, screens=SCREENS):
        with patch.object(validator, "open", return_value=io.StringIO(json.dumps(data))):
            return validator.validate("__memory__", screens)

    def test_valid_fixture(self):
        result = self.check(self.data)
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["elements"], 8)
        self.assertEqual(result["warnings"], [])

    def test_navigation_without_screen_list_warns(self):
        result = self.check(self.data, None)
        self.assertTrue(result["ok"], result["errors"])
        self.assertTrue(result["warnings"])

    def test_accepts_empty_addresses(self):
        data = copy.deepcopy(self.data)
        for tag in data["tags"]:
            tag["address"] = ""
        result = self.check(data)
        self.assertTrue(result["ok"], result["errors"])

    def test_rejects_invalid_values(self):
        cases = {
            "bad_kind": lambda d: d["screen"]["elements"][0].update(ebx_kind="BAD_KIND"),
            "missing_id": lambda d: d["screen"]["elements"][0].pop("id"),
            "zero_width": lambda d: d["screen"]["elements"][0].update(w=0),
            "negative_height": lambda d: d["screen"]["elements"][0].update(h=-1),
            "task_on_text": lambda d: d["screen"]["elements"][0].update(
                task={"type": "switch_screen", "target": "参数设定"}),
            "empty_target": lambda d: d["screen"]["elements"][-1]["task"].update(target=""),
            "unknown_target": lambda d: d["screen"]["elements"][-1]["task"].update(target="MISSING"),
            "duplicate_tag": lambda d: d["tags"].append(copy.deepcopy(d["tags"][0])),
            "duplicate_address": lambda d: d["tags"][1].update(address=d["tags"][0]["address"]),
            "bad_readonly": lambda d: d["screen"]["elements"][3].update(readonly="yes"),
        }
        for name, mutate in cases.items():
            with self.subTest(name=name):
                data = copy.deepcopy(self.data)
                mutate(data)
                result = self.check(data)
                self.assertFalse(result["ok"], name)
                self.assertTrue(result["errors"], name)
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

    def test_accepts_rectangle_with_supported_properties(self):
        result = self.check(self.rectangle_data())
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["elements"], 1)

    def test_rejects_invalid_rectangle_properties(self):
        cases = {
            "bad_color": {"frame_color": "112233"},
            "bad_fill": {"fill": "#123"},
            "bad_style": {"style": "unknown"},
            "negative_radius": {"frame_radius": -1},
            "bool_radius": {"frame_radius": True},
            "float_rotation": {"rotation": 1.5},
            "bad_visible": {"visible": 1},
            "bad_pinned": {"pinned": "false"},
            "bad_comment": {"comment": None},
            "text": {"text": "String://Project:ID[1]"},
            "tag": {"tag": "rTempMeas"},
            "readonly": {"readonly": False},
        }
        for name, values in cases.items():
            with self.subTest(name=name):
                data = self.rectangle_data()
                data["screen"]["elements"][0].update(values)
                result = self.check(data)
                self.assertFalse(result["ok"], name)
                self.assertTrue(result["errors"], name)

    def styled_data(self):
        data = copy.deepcopy(self.data)
        data["tags"] = []
        data["used_tags"] = []
        data["screen"]["elements"] = [{
            "id": "text-1", "name": "样式文字", "type": "text_input", "ebx_kind": "文本输入",
            "x": 10, "y": 20, "w": 180, "h": 36, "text": "样式验证",
            "fill": "#00FFFFFF", "border": {"style": "noPen"},
            "font_color": "#FFFFFFFF", "font_size": 18, "font_bold": True,
            "alignment": {"horizontal": "center", "vertical": "center"},
            "visible": True, "pinned": False, "comment": "styled text",
        }]
        data["screen"]["element_count"] = 1
        return data

    def test_accepts_styled_text(self):
        result = self.check(self.styled_data())
        self.assertTrue(result["ok"], result["errors"])

    def test_rejects_invalid_style_properties(self):
        cases = {
            "bad_font_color": {"font_color": "white"},
            "bad_font_size": {"font_size": 4},
            "bool_font_size": {"font_size": True},
            "bad_font_bold": {"font_bold": "yes"},
            "bad_fill": {"fill": "#FFFFFF"},
            "bad_border": {"border": {"style": "solidLine"}},
            "bad_alignment_value": {"alignment": {"horizontal": "middle", "vertical": "center"}},
            "bad_alignment_shape": {"alignment": "center"},
        }
        for name, values in cases.items():
            with self.subTest(name=name):
                data = self.styled_data()
                data["screen"]["elements"][0].update(values)
                result = self.check(data)
                self.assertFalse(result["ok"], name)
                self.assertTrue(result["errors"], name)

    def ellipse_data(self):
        data = self.rectangle_data()
        element = data["screen"]["elements"][0]
        element["type"] = "ellipse"
        element["ebx_kind"] = "椭圆"
        element.pop("frame_radius")
        return data

    def test_accepts_ellipse_with_shared_shape_properties(self):
        result = self.check(self.ellipse_data())
        self.assertTrue(result["ok"], result["errors"])

    def test_ellipse_rejects_rectangle_only_radius(self):
        data = self.ellipse_data()
        data["screen"]["elements"][0]["frame_radius"] = 4
        result = self.check(data)
        self.assertFalse(result["ok"])
        self.assertTrue(any("不支持 frame_radius" in error for error in result["errors"]))


if __name__ == "__main__":
    unittest.main()
