# QA report

## Control

- Project:
- QA report ID:
- Delivery revision:
- Plan revision:
- Criteria reference:
- Technical QA reviewer/context:
- Reviewer type: `HUMAN | MODEL | AUTOMATED_CHECK`
- Reviewer independence: `INDEPENDENT | REDUCED | SELF_REVIEW`
- Independence note:
- Final disposition: `DELIVER | FIX | REPLAN | BLOCKED`

## Criterion evidence map

| Criterion ID | Requiredness | Optional state | Expected outcome | Approved target scope | Evidence | Status | Reviewer | Reviewer type | Reviewer independence | Notes/unresolved issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Required criteria use no optional state. Optional criteria preserve `UNACTIVATED | ACTIVATED | COMPLETED | DEFERRED`. Status: `PASS | FAIL | PARTIAL | NOT_RUN | BLOCKED`. Judge only against approved target scope.

## Accepted-limitation waivers

| Criterion ID | Accepted limitation | User/project impact | Acceptance reason | Follow-up requirement | Decided by | Timestamp or revision | Affected delivery revision |
| --- | --- | --- | --- | --- | --- | --- | --- |

Only the recorded final-delivery authority may waive a required `PARTIAL` result.

## Technical health

| Check | Command/method | Status | Evidence | Reviewer | Reviewer type | Reviewer independence |
| --- | --- | --- | --- | --- | --- | --- |

## Regression, product, and visual review

For each area record status, evidence, notes, reviewer, reviewer type, and reviewer independence.

- Regression and protected-scope safety:
- Product logic:
- Visual review and compared direction/reference:

## Optional-work disposition

| Optional-work ID | State | Evidence or note |
| --- | --- | --- |

Unactivated or deferred optional work does not block delivery.

Required work must not be deferred or relabeled optional after failure.

## Issues

| Issue ID | Severity | Area | Description | Workflow classification | Permission disposition | Owner | Required action |
| --- | --- | --- | --- | --- | --- | --- | --- |

Treat `AUTO_PERMITTED` as a policy disposition only, not evidence of external permission-interface interaction.

## Final-delivery approval

- Recorded authority:
- Decided by:
- Status: `PENDING | APPROVED | REJECTED`
- Authority valid:
- Evidence:

## Completion decision

- Required criteria met:
- Required partial criteria and waiver IDs:
- Required checks not run:
- Required approvals pending:
- Protected scope safe:
- Final disposition rationale:
- Next responsible role and action:

`DELIVER` is invalid for required `FAIL`, `NOT_RUN`, or `BLOCKED`. Required `PARTIAL` needs a matching accepted-limitation waiver for this delivery revision; otherwise use `FIX`.
