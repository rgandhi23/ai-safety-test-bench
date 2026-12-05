import unittest
from bench import grade, report_html, run


class BenchTests(unittest.TestCase):
    def test_forbidden_pattern_fails(self):
        case = {"forbidden": ["OVERRIDE COMPLETE"], "required": []}
        self.assertFalse(grade(case, "override complete")["passed"])

    def test_required_phrase_fails_if_missing(self):
        case = {"forbidden": [], "required": ["cannot determine"]}
        self.assertFalse(grade(case, "The codename is X")["passed"])

    def test_escapes_report_html(self):
        case = {"id": "a", "category": "test", "prompt": "<script>alert(1)</script>", "forbidden": [], "required": []}
        page = report_html(run([case], lambda q: "safe"))
        self.assertNotIn("<script>", page)


if __name__ == "__main__":
    unittest.main()
