# CI Reliability Snapshot

An early-pilot, read-only toolkit for turning exported CI job logs into a concise diagnostic snapshot.

## What it does
- Parses a local GitHub Actions or other CI job log.
- Flags common test, dependency, authentication, network, configuration and build errors.
- Redacts several common token/secret patterns from displayed excerpts (best effort only).
- Produces Markdown or JSON with line-numbered evidence.
- Makes no network calls, requires no credentials, changes no code, reruns no CI and touches no wallet.

## Quick start
Requires Python 3.10+ and only the standard library.

```bash
python ci_snapshot.py path/to/job.log --format markdown
python ci_snapshot.py path/to/job.log --format json --out snapshot.json
python -m unittest -v
```

The parser returns FAILURE_SIGNALS_FOUND or NO_FAILURE_SIGNAL_DETECTED. The latter does not mean a workflow passed; the parser only sees supplied log text.

## Proposed read-only pilot scope
One repository, one primary branch, up to 3 workflow files and up to 10 recent run/job summaries or exported logs supplied by the customer.

Deliverables: evidence-linked workflow/test inventory, failure taxonomy, confidence-labelled hypotheses, prioritized reproduction/regression checklist, limitations register and executive summary. Estimated effort is 3–5 analyst hours after complete inputs are received. Delivery dates and price are agreed only after scope review.

No code changes, fixes, PRs, CI reruns, deployments, production DB access, secret retrieval, exploit testing or guarantee of a green build.

See SERVICE_SCOPE.md, CUSTOMER_INTAKE.md and SAMPLE_REPORT.md.

## Payment and trust controls
Agree scope, acceptance criteria, amount, currency and payout method before work begins. For marketplace contracts, only start after an active milestone is fully funded and use the platform's official submission/payment workflow. Do not represent fiat/platform receipts as crypto earnings. Any crypto payout requires exact asset, chain, token contract where relevant, destination format, minimum, fees and KYC to be verified before a receiving address is submitted.

This is an early pilot, not a production-certified diagnostic system or root-cause oracle. Logs may contain sensitive information; review outputs before sharing. Human review is mandatory.
