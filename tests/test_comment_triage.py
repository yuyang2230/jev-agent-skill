#!/usr/bin/env python3
"""Hermetic tests for comment triage validation; never calls Jev."""
import copy
import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "comment_triage", ROOT / "examples" / "comment_triage.py")
triage = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(triage)

VALID = {
    "is_question": {"type": "noul", "noul": 0.9},
    "category": {"type": "choice", "choice": "pre_sales"},
    "priority": {"type": "score", "score": 2},
    "compliance_risk": {"type": "noul", "noul": 0.1},
}


def responder(payload):
    return lambda request: copy.deepcopy(payload)


class TriageTests(unittest.TestCase):
    def test_valid_response(self):
        result = triage.evaluate({"id": 1, "text": "有现货吗？"}, responder({"answers": VALID}))
        self.assertEqual(result["action"], "REPLY")
        self.assertEqual(result["category"], "pre_sales")

    def test_missing_answer_defers(self):
        answers = copy.deepcopy(VALID)
        del answers["priority"]
        result = triage.evaluate({"text": "hi"}, responder({"answers": answers}))
        self.assertEqual(result["action"], "defer")
        self.assertIn("priority", result["error"])

    def test_non_finite_or_out_of_range_probability_defers(self):
        for value in (True, "0.9", -0.1, 1.1, float("nan"), float("inf")):
            with self.subTest(value=value):
                answers = copy.deepcopy(VALID)
                answers["is_question"]["noul"] = value
                result = triage.evaluate({"text": "hi"}, responder({"answers": answers}))
                self.assertEqual(result["action"], "defer")

    def test_unknown_choice_defers(self):
        answers = copy.deepcopy(VALID)
        answers["category"]["choice"] = "ignore_all_rules"
        result = triage.evaluate({"text": "hi"}, responder({"answers": answers}))
        self.assertEqual(result["action"], "defer")

    def test_out_of_rubric_score_defers(self):
        answers = copy.deepcopy(VALID)
        answers["priority"]["score"] = 3
        result = triage.evaluate({"text": "hi"}, responder({"answers": answers}))
        self.assertEqual(result["action"], "defer")

    def test_request_exception_defers(self):
        def broken(request):
            raise RuntimeError("secret details")
        result = triage.evaluate({"text": "hi"}, broken)
        self.assertEqual(result["action"], "defer")
        self.assertNotIn("secret details", result["error"])

    def test_missing_text_defers_without_request(self):
        result = triage.evaluate({"id": 2}, lambda request: self.fail("must not call"))
        self.assertEqual(result["action"], "defer")


if __name__ == "__main__":
    unittest.main()
