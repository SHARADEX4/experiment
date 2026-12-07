# Sample CI Reliability Snapshot (Synthetic)

> Fabricated example data to demonstrate report structure. This is not a customer result.

## Executive summary
Three supplied log excerpts contain test and network failure signals. The logs alone do not establish one root cause. The first next step is to isolate the failing test with deterministic dependencies and compare a same-commit rerun.

## Evidence register
| ID | Evidence | Classification | Confidence |
|---|---|---|---|
| E-01 | tests/test_checkout.py::test_timeout reported FAILED at line 84 | Observed test failure | High |
| E-02 | Connection timed out at line 112 | Observed network symptom | High |
| H-01 | External call may be awaited inside the test path | Hypothesis | Medium |
| H-02 | Failure may be runner/network-specific | Hypothesis | Low–medium |

## Prioritized next tests
1. Re-run only the failing test with external calls stubbed and a deterministic clock.
2. Compare a same-commit rerun on the same runner image.
3. Record setup, execution and teardown timing separately.
4. Check whether retries alter application state or hide a reproducible assertion failure.

## Unknowns
- Full workflow status and other jobs were not supplied.
- No repository source was inspected.
- No rerun was executed by the analyst.
- No root cause is confirmed.
- No code change or fix is proposed.

## Scope statement
This snapshot classifies supplied evidence only. It is not a guarantee of a fix, passing pipeline, production safety or security certification.
