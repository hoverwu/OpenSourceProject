import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


BASE = Path(__file__).resolve().parents[1]
SCRIPT = BASE / "tools" / "validate_cmtp_intermediate.py"
SCHEMA = BASE / "coordination" / "schemas" / "cmtp-intermediate-1.0.schema.json"
FIXTURE = BASE / "coordination" / "fixtures" / "cmtp-intermediate-1.0.sample.json"
SPEC = importlib.util.spec_from_file_location("validate_cmtp_intermediate", SCRIPT)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class ValidateCmtpIntermediateTests(unittest.TestCase):
    def setUp(self):
        self.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.model = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_sample_is_valid(self):
        result = validator.validate(self.model, self.schema)
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["counts"]["objects"], 6)
        self.assertEqual(result["warnings"], [])

    def test_missing_variable_reference_is_rejected(self):
        self.model["screens"][0]["objects"][1]["bindings"][0]["ref"] = "var_missing"
        result = validator.validate(self.model, self.schema)
        self.assertFalse(result["ok"])
        self.assertTrue(any("missing variable binding" in error for error in result["errors"]))

    def test_duplicate_global_id_is_rejected(self):
        self.model["variables"][0]["id"] = "dev_plc01"
        result = validator.validate(self.model, self.schema)
        self.assertFalse(result["ok"])
        self.assertTrue(any("duplicate id" in error for error in result["errors"]))

    def test_missing_navigation_target_is_rejected(self):
        self.model["screens"][0]["objects"][3]["events"][0]["actions"][0]["target"] = "scr_missing"
        result = validator.validate(self.model, self.schema)
        self.assertFalse(result["ok"])
        self.assertTrue(any("change_screen target" in error for error in result["errors"]))

    def test_coverage_counts_must_match_objects(self):
        self.model["coverage"]["mapped_count"] = 99
        result = validator.validate(self.model, self.schema)
        self.assertFalse(result["ok"])
        self.assertTrue(any("coverage.mapped_count" in error for error in result["errors"]))

    def test_unsupported_object_requires_unsupported_item(self):
        lamp = self.model["screens"][0]["objects"][2]
        lamp["mapping_status"] = "unsupported"
        lamp["target_type"] = None
        self.model["unsupported"] = []
        self.model["coverage"]["unsupported_count"] = 0
        result = validator.validate(self.model, self.schema)
        self.assertFalse(result["ok"])
        self.assertTrue(any("missing unsupported item" in error for error in result["errors"]))

    def test_property_binding_requires_object_property_form(self):
        self.model["screens"][0]["objects"][0]["bindings"][0] = {
            "property": "text",
            "direction": "read",
            "kind": "property",
            "ref": "str_title",
            "transform": None,
        }
        result = validator.validate(self.model, self.schema)
        self.assertFalse(result["ok"])
        self.assertTrue(any("object_id/property" in error for error in result["errors"]))

    def test_out_of_bounds_geometry_is_warning(self):
        self.model["screens"][0]["objects"][0]["geometry"]["x"] = 2000
        result = validator.validate(self.model, self.schema)
        self.assertTrue(result["ok"], result["errors"])
        self.assertTrue(any("geometry extends outside" in warning for warning in result["warnings"]))

    def test_main_refuses_existing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "existing.json"
            output.write_text("{}", encoding="utf-8")
            code = validator.main([str(FIXTURE), "--schema", str(SCHEMA), "--output", str(output)])
            self.assertEqual(code, 2)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), {})


if __name__ == "__main__":
    unittest.main()
