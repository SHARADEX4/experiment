#!/usr/bin/env python3
"""Offline, read-only CI log triage. Standard library only."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SECRET_PATTERNS = (
    (re.compile(r"(?im)(authorization\s*:\s*basic\s+)[A-Za-z0-9+/=]+(?:\r?\n[ \t]+[A-Za-z0-9+/=]+)*"), "Authorization: Basic [REDACTED]"),
    (re.compile(r"(?i)authorization\s*:\s*bearer\s+\S+"), "Authorization: Bearer [REDACTED]"),
    (re.compile(r"(?i)(?:api[_-]?key|access[_-]?token|password|client[_-]?secret)\s*[=:]\s*[\"']?[^ \t\"'&,;]+"), "[REDACTED_SECRET_ASSIGNMENT]"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"), "[REDACTED_GITHUB_TOKEN]"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"), "[REDACTED_GITHUB_TOKEN]"),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"), "[REDACTED_API_KEY]"),
)

SIGNALS = (
    ("test_failure", re.compile(r"(?-i:\bFAILED\s+tests?)|(?i:\b[1-9][0-9]*\s+failed\b|AssertionError|Traceback \(most recent call last\)|pytest.*error)")),
    ("dependency", re.compile(r"(?i)(ModuleNotFoundError|ImportError|No module named|command not found|package.*not found)")),
    ("authentication", re.compile(r"(?i)(HTTP\s*40[13]\b|unauthorized|forbidden|permission denied|authentication failed)")),
    ("network", re.compile(r"(?i)(connection refused|connection reset|name or service not known|temporary failure in name resolution|(?<![A-Za-z0-9_])timed[- ]?out(?![A-Za-z0-9_])|(?<![A-Za-z0-9_])ETIMEDOUT(?![A-Za-z0-9_])|(?<![A-Za-z0-9_])ECONNRESET(?![A-Za-z0-9_]))")),
    ("configuration", re.compile(r"(?i)(missing required (?:environment )?variable|not set in environment|configuration error|invalid configuration|DATABASE_URL.*(missing|unset))")),
    ("build_or_typecheck", re.compile(r"(?i)(SyntaxError|TypeError|tsc.*error|error TS[0-9]+|compilation failed|build failed)")),
    ("ci_command", re.compile(r"(?i)(##\[error\]|Process completed with exit code [1-9][0-9]*|exit code: [1-9][0-9]*)")),
)

ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")

def redact(text: str) -> str:
    result = text
    for pattern, replacement in SECRET_PATTERNS:
        result = pattern.sub(replacement, result)
    return result

def classify(line: str) -> list[str]:
    normalized = ANSI_ESCAPE_RE.sub("", line)
    return [name for name, pattern in SIGNALS if pattern.search(normalized)]

def build_snapshot(log_text: str, source_name: str = "stdin", max_evidence: int = 12) -> dict[str, Any]:
    """Build a snapshot; max_evidence must be a non-negative integer (bool excluded)."""
    if isinstance(max_evidence, bool) or not isinstance(max_evidence, int):
        raise ValueError("max_evidence must be a non-negative integer")
    if max_evidence < 0:
        raise ValueError("max_evidence must be a non-negative integer")
    # Redact across physical lines before splitting so wrapped credentials cannot leak.
    safe_log_text = redact(log_text)
    lines = safe_log_text.splitlines()
    evidence: list[dict[str, Any]] = []
    evidence_total = 0
    counts: dict[str, int] = {}
    for number, line in enumerate(lines, start=1):
        categories = classify(line)
        for category in categories:
            counts[category] = counts.get(category, 0) + 1
        if categories:
            evidence_total += 1
        if categories and len(evidence) < max_evidence:
            evidence.append({
                "line": number,
                "categories": categories,
                "excerpt": redact(line)[:600],
            })
    return {
        "tool": "ci-reliability-snapshot",
        "tool_version": "0.1.0",
        "source": Path(source_name).name if source_name != "stdin" else "stdin",
        "source_line_count": len(lines),
        "status": "FAILURE_SIGNALS_FOUND" if counts else "NO_FAILURE_SIGNAL_DETECTED",
        "category_counts": counts,
        "evidence": evidence,
        "evidence_total": evidence_total,
        "evidence_emitted": len(evidence),
        "evidence_truncated": evidence_total > len(evidence),
        "limitations": [
            "Only supplied log text was inspected; this does not verify the workflow's actual status.",
            "No root cause is inferred automatically; evidence requires human review.",
            "Secret redaction is best-effort and may miss sensitive values.",
            "Absence of detected signals does not establish a successful run.",
        ],
    }

def to_markdown(snapshot: dict[str, Any]) -> str:
    lines = [
        "# CI Reliability Snapshot",
        "",
        f"- Input: {snapshot['source']}",
        f"- Lines inspected: {snapshot['source_line_count']}",
        f"- Parser result: {snapshot['status']}",
        "",
        "## Signal counts",
        "",
    ]
    if snapshot["category_counts"]:
        lines.extend(["| Category | Matching lines |", "|---|---:|"])
        for name, count in sorted(snapshot["category_counts"].items()):
            lines.append(f"| {name} | {count} |")
    else:
        lines.append("No configured failure patterns were detected in the supplied text.")
    lines.extend(["", "## Evidence excerpts", ""])
    lines.append("- Matching evidence lines: {} of {}".format(snapshot["evidence_emitted"], snapshot["evidence_total"]))
    lines.append("- Evidence truncated: {}".format(snapshot["evidence_truncated"]))
    if snapshot["evidence"]:
        for item in snapshot["evidence"]:
            lines.append(f"- Line {item['line']} — {', '.join(item['categories'])}")
            excerpt = item["excerpt"]
            fence_runs = re.findall(r"`+", excerpt)
            fence = "`" * max(3, max((len(run) for run in fence_runs), default=0) + 1)
            lines.extend([fence, excerpt, fence])
    else:
        lines.append("No excerpts to show.")
    lines.extend(["", "## Limitations", ""])
    lines.extend(f"- {item}" for item in snapshot["limitations"])
    lines.append("")
    return "\n".join(lines)

def main() -> int:
    parser = argparse.ArgumentParser(description="Create an offline, read-only CI log snapshot.")
    parser.add_argument("logfile", help="Path to an exported CI log text file")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--out", help="Output file; defaults to stdout")
    args = parser.parse_args()
    path = Path(args.logfile)
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"Unable to read log file: {exc}", file=sys.stderr)
        return 2
    snapshot = build_snapshot(raw, str(path))
    rendered = to_markdown(snapshot) if args.format == "markdown" else json.dumps(snapshot, indent=2)
    if args.out:
        try:
            Path(args.out).write_text(rendered + ("" if rendered.endswith("\n") else "\n"), encoding="utf-8")
        except OSError as exc:
            print(f"Unable to write output file: {exc}", file=sys.stderr)
            return 2
    else:
        print(rendered)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
