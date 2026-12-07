# Read-only CI Reliability Snapshot — Pilot Scope

## Customer problem
A software team has recurring failed or flaky CI runs and needs a quick, evidence-based view of what failed, what is known, what is only a hypothesis, and which tests should be run first.

## Bounded pilot
One repository, one primary branch, up to 3 workflow files and up to 10 recent run/job summaries or exported logs supplied by the customer.

Estimated effort: 3–5 analyst hours after complete inputs are received. Delivery timing is agreed only after input review.

## Deliverables
1. Workflow and test inventory for the supplied scope.
2. Evidence-linked failure taxonomy, with run IDs, timestamps and log line references where supplied.
3. Confidence-labelled hypotheses, separate from verified observations.
4. Prioritized reproduction and regression checklist.
5. Risk/limitations register and executive summary.
6. Local Markdown report and machine-readable JSON summary.

## Acceptance criteria
The customer receives the agreed report and JSON; each material finding cites supplied evidence or is labelled as an inference; observations, hypotheses and unknowns are separated; unreviewed areas and exclusions are listed; and no repository, workflow or production changes have been made.

## Exclusions
No code changes, fixes, PRs, CI reruns, deployments, production DB access, secret retrieval, credential handling, exploit testing, wallet actions, or guarantee of a green build. This is diagnostic triage, not a security audit or root-cause warranty.

## Commercial controls
- Agree scope, acceptance criteria, amount, currency, payout method and delivery date in writing before work begins.
- On a marketplace, start only after the exact milestone is active and fully funded.
- Submit through the platform's official payment workflow.
- Do not represent fiat/platform receipts as cryptocurrency earnings.
- For crypto payout, verify exact asset, network, token contract (if applicable), destination format, minimum, fees and KYC before a receiving address is submitted.
- No upfront payment is requested from the buyer, and no work starts on an unfunded promise.

## Delivery checklist
- [ ] Confirm buyer identity and authority to share repository/logs.
- [ ] Confirm geographic and skills eligibility.
- [ ] Agree scope, acceptance criteria, currency and payout terms.
- [ ] Confirm milestone funding before work starts.
- [ ] Receive redacted logs and workflow files.
- [ ] Run parser; inspect outputs for accidental sensitive data.
- [ ] Human-review and link findings to evidence.
- [ ] Deliver report and JSON; submit through official contract workflow.
- [ ] Record approval, released amount, fees and payout separately.
