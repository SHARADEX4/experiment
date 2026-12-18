import unittest
from ci_snapshot import build_snapshot, redact, to_markdown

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

    def test_redacts_basic_authorization_on_emitted_evidence(self):
        result = build_snapshot("HTTP 401 Authorization: Basic dXNlcjpwYXNzd29yZA==\n")
        excerpt = result["evidence"][0]["excerpt"]
        self.assertNotIn("dXNlcjpwYXNzd29yZA==", excerpt)
        self.assertIn("Authorization: Basic [REDACTED]", excerpt)

    def test_redacts_wrapped_basic_credential_continuation(self):
        wrapped = "Authorization: Basic dXNlcjpwYXNz\n d29yZA==\n"
        safe = redact(wrapped)
        self.assertNotIn("dXNlcjpwYXNz", safe)
        self.assertNotIn("d29yZA==", safe)
        self.assertIn("Authorization: Basic [REDACTED]", safe)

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

    def test_zero_failed_summary_is_not_failure(self):
        result = build_snapshot("10 passed, 0 failed\n")
        self.assertEqual(result["status"], "NO_FAILURE_SIGNAL_DETECTED")

    def test_zero_failed_tests_phrases_are_not_failures(self):
        for summary in ("10 passed, 0 failed tests", "The test report has 0 failed tests overall", "failed tests are listed below"):
            with self.subTest(summary=summary):
                result = build_snapshot(summary + "\n")
                self.assertEqual(result["status"], "NO_FAILURE_SIGNAL_DETECTED")

    def test_positive_failed_summary_is_failure(self):
        result = build_snapshot("9 passed, 1 failed\n")
        self.assertEqual(result["status"], "FAILURE_SIGNALS_FOUND")

    def test_timeout_in_pytest_node_name_is_not_network_failure(self):
        result = build_snapshot("FAILED tests/test_api.py::test_timeout\n")
        self.assertIn("test_failure", result["category_counts"])
        self.assertNotIn("network", result["category_counts"])

    def test_real_timeout_message_is_network_failure(self):
        result = build_snapshot("Connection timed out while contacting service\n")
        self.assertIn("network", result["category_counts"])

    def test_hyphenated_timeout_request_is_network_failure(self):
        result = build_snapshot("request timed-out: upstream\n")
        self.assertIn("network", result["category_counts"])

    def test_evidence_truncation_is_explicit(self):
        result = build_snapshot("AssertionError\n" * 13)
        self.assertEqual(result["evidence_total"], 13)
        self.assertEqual(result["evidence_emitted"], 12)
        self.assertTrue(result["evidence_truncated"])
        report = to_markdown(result)
        self.assertIn("Matching evidence lines: 12 of 13", report)
        self.assertIn("Evidence truncated: True", report)

    def test_timeout_code_inside_pytest_identifier_is_not_network_failure(self):
        result = build_snapshot("FAILED tests/test_api.py::test_ETIMEDOUT_case\n")
        self.assertIn("test_failure", result["category_counts"])
        self.assertNotIn("network", result["category_counts"])

    def test_econnreset_code_inside_identifier_is_not_network_failure(self):
        result = build_snapshot("diagnostic_name_ECONNRESET_suffix\n")
        self.assertNotIn("network", result["category_counts"])

    def test_redacts_basic_authorization_split_across_lines(self):
        result = build_snapshot("HTTP 401 Authorization: Basic\n dXNlcjpwYXNzd29yZA==\n")
        excerpts = "\n".join(item["excerpt"] for item in result["evidence"])
        self.assertNotIn("dXNlcjpwYXNzd29yZA==", excerpts)
        self.assertIn("Authorization: Basic [REDACTED]", excerpts)

    def test_detects_ansi_colored_pytest_failure(self):
        result = build_snapshot("\x1b[31mFAILED tests/test_api.py::test_x\x1b[0m\n")
        self.assertIn("test_failure", result["category_counts"])

    def test_negative_max_evidence_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "max_evidence must be a non-negative integer"):
            build_snapshot("AssertionError\\n", max_evidence=-1)

    def test_zero_max_evidence_disables_excerpts_but_counts_signals(self):
        result = build_snapshot("AssertionError\\n", max_evidence=0)
        self.assertEqual(result["evidence"], [])
        self.assertEqual(result["evidence_total"], 1)
        self.assertEqual(result["evidence_emitted"], 0)
        self.assertTrue(result["evidence_truncated"])

    def test_positive_float_max_evidence_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "max_evidence must be a non-negative integer"):
            build_snapshot("AssertionError\\n", max_evidence=1.5)

    def test_bool_max_evidence_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "max_evidence must be a non-negative integer"):
            build_snapshot("AssertionError\\n", max_evidence=True)

    def test_string_max_evidence_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "max_evidence must be a non-negative integer"):
            build_snapshot("AssertionError\\n", max_evidence="2")


if __name__ == "__main__":
    unittest.main()
