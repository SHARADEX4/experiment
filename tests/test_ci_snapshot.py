import unittest
from ci_snapshot import build_snapshot, to_markdown

class SnapshotTests(unittest.TestCase):
    def test_detects_test_failure(self):
        result = build_snapshot("FAILED tests/test_api.py::test_timeout\n")
        self.assertEqual(result["status"], "FAILURE_SIGNALS_FOUND")
        self.assertEqual(result["category_counts"]["test_failure"], 1)

    def test_redacts_bearer_secret_on_emitted_evidence(self):
        result = build_snapshot("HTTP 401 Authorization: Bearer abc.def.ghi\n")
        excerpt = result["evidence"][0]["excerpt"]
        self.assertNotIn("abc.def.ghi", excerpt)
        self.assertIn("[REDACTED]", excerpt)

    def test_no_signal_is_not_success(self):
        result = build_snapshot("All tasks completed.\n")
        self.assertEqual(result["status"], "NO_FAILURE_SIGNAL_DETECTED")
        self.assertTrue(any("does not establish" in item for item in result["limitations"]))

    def test_untrusted_excerpt_is_fenced_as_code(self):
        report = to_markdown(build_snapshot("AssertionError: <img src=x onerror=alert(1)>\n", "build.log"))
        self.assertIn("AssertionError: <img src=x onerror=alert(1)>", report)
        self.assertIn("```\nAssertionError: <img src=x onerror=alert(1)>\n```", report)

    def test_markdown_has_evidence_and_limitations(self):
        report = to_markdown(build_snapshot("Error: connection timed out\n", "build.log"))
        self.assertIn("build.log", report)
        self.assertIn("Line 1", report)
        self.assertIn("Limitations", report)

if __name__ == "__main__":
    unittest.main()
