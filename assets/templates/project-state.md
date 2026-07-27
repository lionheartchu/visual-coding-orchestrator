# Project state

## Identity

- Project:
- Intake mode: `NEW_PROJECT | EXISTING_PROJECT_ADOPTION`
- State directory: `.visual-coding/`
- Canonical format: `MARKDOWN`
- Canonical artifact:
- Current stage: `EXPLORATION | MVP_DEFINITION | IMPLEMENTATION | ITERATION | QA_DELIVERY`
- Project size: `SMALL | MEDIUM | LARGE_VISUAL`
- Target delivery level: `EXPLORATION_PROTOTYPE | WORKING_MVP | DEMO_READY | PRODUCTION_READY`
- Current workflow classification:
- Current permission disposition: `NOT_APPLICABLE | AUTO_PERMITTED | HUMAN_PERMISSION_REQUIRED`

## Intake

- Goal:
- Primary scenario:
- Authoritative artifacts:
- Stage and size evidence:
- Constraints:
- Protected scope:

## Adopted baseline

Use for `EXISTING_PROJECT_ADOPTION`; otherwise mark not applicable.

- Current working state:
- Current selected direction: value or `UNKNOWN`
- Known constraints:
- Protected existing behavior:
- Unresolved issues:
- Historical completeness: `COMPLETE | PARTIAL | UNKNOWN`
- Evidence used to determine current stage:

## Stage assessment

- Entry criteria met:
- Exit criteria met:
- Unmet exit criteria:
- Iteration requested: `YES | NO`

## Knowledge and direction

### Confirmed decisions

- None recorded.

### Assumptions

- None recorded.

### Open questions

| Question | Blocking? | Owner or resolution path |
| --- | --- | --- |

### Selected direction

- Known direction or `UNKNOWN`.

### Rejected directions

- Known direction and reason, `UNKNOWN`, or not applicable. Do not invent history.

### References, MVP principles, and deferred polish

- None recorded.

## Scope and optional work

- Approved MVP/change scope:
- Renewed iteration scope:

| Optional-work ID | Description | State | Activated by | Activation decision |
| --- | --- | --- | --- | --- |

States: `UNACTIVATED | ACTIVATED | COMPLETED | DEFERRED`

These states apply only to optional criteria and optional work. Required criteria become executable through plan and approval status, not activation.

## Role assignments and failover

| Role | Owner | Primary context | Fallback context | Failover conditions | Independence effect | New handoff? | Approach remains valid? | Reviewer type | Reviewer independence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Reviewer type: `HUMAN | MODEL | AUTOMATED_CHECK`

Reviewer independence: `INDEPENDENT | REDUCED | SELF_REVIEW`

## QA independence assessment

- Fresh context required:
- Triggers: multi-file/module, user-visible behavior, visual checkpoint, protected scope, more than two correction rounds, submission/demo/release intent
- Rationale:

## Approval authorities

- Visual decisions:
- Product decisions:
- Technical approvals:
- Final delivery:

## Permission policy

- Automatic permission enabled:
- Approved project roots:
- Approved network destinations:
- Allowlist: project-local read/search; approved edit/create; local build/lint/type-check/test/demo; log/output inspection; authorized retry; reversible local fix
- Denylist: outside-project access; secrets; destructive important-data operations; external writes/push; deployment/publishing; auth/payment; migration; system operations; new destinations; protected scope; unclear effects

`AUTO_PERMITTED` records the permission-policy disposition only. It does not mean the Orchestrator operated or bypassed an external permission interface.

## Execution guardrails and attempt log

- Transient network/service: maximum 3 attempts total with backoff.
- Deterministic failure: maximum 2 similar attempts, then 1 alternate strategy.
- Visual direction: stop after 1 failed checkpoint.
- Permission/authority: do not repeat after 1 denied or unavailable request.

| Operation ID | Failure type | Attempt count | Error signature | Strategy | Previous result | Next allowed action | Stop condition |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Versioned decision register

| Decision ID | Covered domains | Kind | Status | Revision | Rationale | Decided by | Approved artifact revision | Affected artifacts | Previous decisions | Superseded by | Restores decision | Limitations/exclusions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Statuses: `ACTIVE | SUPERSEDED | REVOKED`

## Artifact index and next action

- Implementation plan and criteria:
- Current handoff:
- QA report:
- Optional JSON mirror and reason:
- Responsible role:
- Next action:
