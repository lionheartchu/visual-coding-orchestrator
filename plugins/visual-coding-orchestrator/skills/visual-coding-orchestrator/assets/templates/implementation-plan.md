# Implementation plan and acceptance criteria

## Control

- Project:
- Plan revision:
- Status: `DRAFT | APPROVED | SUPERSEDED`
- Current stage:
- Target delivery level: `EXPLORATION_PROTOTYPE | WORKING_MVP | DEMO_READY | PRODUCTION_READY`
- Prepared by:
- Approved by recorded product authority:
- Approval decision and evidence:

## Basis and scope

- Confirmed inputs:
- Assumptions:
- Constraints:
- Goal:
- Approved MVP/change scope:
- Renewed iteration scope:
- Protected scope:
- Out of scope:
- Completion definition:

## Technical feasibility

- Implementation complexity: `LOW | MEDIUM | HIGH`
- Major technical constraints:
- Expected impact area:
- Primary risks:
- Simpler alternatives:
- Recommended implementation depth:
- Expected cost or effort: `LOW | MEDIUM | HIGH`
- Fidelity, speed, and maintainability tradeoffs:

## Acceptance criteria

| Criterion ID | Requiredness | Optional state | Expected outcome | Required environments | Platforms | Viewports | User scenarios | Technical checks | Verification |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Requiredness: `REQUIRED | OPTIONAL`. Required criteria use no optional state. Optional state: `UNACTIVATED | ACTIVATED | COMPLETED | DEFERRED`. Unrequired environments do not reduce status.

## Visual direction

- Confirmed direction:
- MVP visual principles:
- References:
- Human visual review required:
- Named visual checkpoint:

## Optional work

| Optional-work ID | Description | State | Activated by | Activation decision ID |
| --- | --- | --- | --- | --- |

Only optional work in `ACTIVATED` state is eligible for execution. Required criteria do not use this lifecycle. `UNACTIVATED` and `DEFERRED` optional work do not block delivery.

## Plan

| Step | Owner | Executable criterion IDs | Inputs | Files/surfaces | Expected result | Validation | Dependencies | Approval boundary |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

## Implementation exit accounting

| Criterion ID | Requiredness | Optional state | Execution basis | Resolution | Owner | Next action |
| --- | --- | --- | --- | --- | --- | --- |

Execution basis: `REQUIRED_PLAN_APPROVED | OPTIONAL_ACTIVATED | NOT_EXECUTABLE`. Resolution: `PENDING | COMPLETED | UNRESOLVED | NOT_EXECUTABLE`. Every unresolved required criterion needs an owner and next action. Do not defer required criteria or relabel them optional.

## Execution guardrails and attempts

- Network/service maximum attempts: `3`
- Deterministic same-method maximum attempts: `2`
- Materially different strategy maximum attempts: `1`
- Failed visual checkpoint limit: `1`
- Repeated denied permission attempts: `0`

| Operation ID | Failure type | Attempt count | Error signature | Strategy | Previous result | Next allowed action | Stop condition |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Risks and rollback

| Risk | Likelihood/impact | Mitigation | Rollback |
| --- | --- | --- | --- |

## Pre-execution decision

- Workflow classification:
- Permission disposition:
- Approval kind: `SINGLE_DOMAIN | MULTI_DOMAIN | NOT_APPLICABLE`
- Covered domains:
- Approved artifact revision:
- Approving authority:
- Limitations or excluded domains:
- Next action:

`AUTO_PERMITTED` is a permission-policy disposition, not proof that the Orchestrator clicked, executed, or bypassed an external permission interface.
