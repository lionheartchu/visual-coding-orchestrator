# Workflow module contracts

Use this reference as the V0.1 state machine. Keep unknown values unknown and preserve history.

## Contents

- [1. Project intake, adoption, and stage detection](#1-project-intake-adoption-and-stage-detection)
- [2. Role routing, QA independence, and failover](#2-role-routing-qa-independence-and-failover)
- [3. Planning, feasibility, criteria, and guardrails](#3-planning-feasibility-criteria-and-guardrails)
- [4. Approval, permission, and decision classification](#4-approval-permission-and-decision-classification)
- [5. Cross-tool handoff generation](#5-cross-tool-handoff-generation)
- [6. Final QA, waivers, and delivery](#6-final-qa-waivers-and-delivery)

## 1. Project intake, adoption, and stage detection

Choose one intake mode:

- `NEW_PROJECT`: build project state from the current request and exploration evidence.
- `EXISTING_PROJECT_ADOPTION`: adopt a pre-existing codebase and its current evidence.

For adoption, inspect code, documentation, visual references, demo, existing decisions, tests, and working behavior. Record an adopted baseline with current working state, current selected direction, known constraints, protected existing behavior, unresolved issues, historical completeness, and evidence for the current stage. Mark missing history `UNKNOWN`; do not ask the user to reconstruct it, invent rejected directions, or force an implemented project back to `EXPLORATION` because templates were absent.

Use `.visual-coding/` unless the user chooses another directory. Treat Markdown as canonical; create JSON only for machine use or validation.

Select the earliest applicable stage whose exit criteria remain unmet:

| Stage | Entry criteria | Exit criteria |
| --- | --- | --- |
| `EXPLORATION` | A new project lacks a confirmed foundation, or current product/visual direction is materially open | Record goal, primary scenario, selected direction, known rejected directions where applicable, and every open question as blocking or non-blocking |
| `MVP_DEFINITION` | Exploration exit is met, or an adopted baseline shows a defined direction but no approved current contract | Approve MVP/change scope, target delivery level, scoped criteria, protected scope, roles, authorities, permission policy, feasibility assessment, activated optional work, and guardrails |
| `IMPLEMENTATION` | The current plan, required criteria, and applicable approvals are approved; any optional criterion selected for execution is `ACTIVATED` | Complete every required criterion or mark it unresolved with owner and next action; complete or explicitly resolve every activated optional criterion |
| `ITERATION` | A working baseline exists and a renewed bounded change is requested | Approve and complete or resolve the renewed scope and criteria; treat as satisfied when no iteration is requested |
| `QA_DELIVERY` | Implementation or iteration exit is met and completion is claimed | Map every criterion to scope-aware evidence, resolve required waivers and approvals, and record one final disposition |

## 2. Role routing, QA independence, and failover

For each role, record owner, primary tool/context, fallback tool/context, failover conditions, whether failover changes reviewer independence, whether a new handoff is required, and whether the approved technical approach remains valid.

Record reviewer dimensions independently:

- type: `HUMAN`, `MODEL`, or `AUTOMATED_CHECK`;
- independence: `INDEPENDENT`, `REDUCED`, or `SELF_REVIEW`.

A human is not automatically independent; a model is not automatically reduced.

Medium projects require a fresh QA context when any trigger applies:

- multiple files or modules changed;
- user-visible behavior changed;
- a visual checkpoint exists;
- protected scope was involved;
- the Executor needed more than two correction rounds;
- output targets submission, public demonstration, deployment, or release.

Allow reduced or self-review only for bounded, low-risk medium work that is easy to verify and affects neither shared behavior nor consequential visual/product decisions. Large visual projects always require independent Technical QA.

Fail over without replanning only when the fallback is recorded and the plan, scope, criteria, delivery level, technical approach, expected quality, cost, and feasibility remain unchanged. Generate a new handoff. For example, move Claude Code execution to Codex when Codex is the approved fallback and can run the same task. Use `REPLAN_REQUIRED` or the applicable gate when the approach, architecture, scope, delivery level, quality, cost, or feasibility changes. Tool unavailability alone is not `BLOCKED` while a safe fallback exists.

## 3. Planning, feasibility, criteria, and guardrails

Choose one target delivery level:

- `EXPLORATION_PROTOTYPE`
- `WORKING_MVP`
- `DEMO_READY`
- `PRODUCTION_READY`

Align implementation depth and criteria with that level; do not overbuild.

Require the Analyst to record implementation complexity, major technical constraints, expected impact area, primary risks, simpler alternatives, recommended implementation depth, qualitative cost/effort, and fidelity/speed/maintainability tradeoffs. Route ordinary implementation choices automatically. Use `HUMAN_PRODUCT_DECISION` or `REPLAN_REQUIRED` when difficulty or cost materially affects product scope, delivery level, or outcome; use technical approval only for a high-risk technical boundary.

Define every acceptance criterion with:

- stable criterion ID;
- `REQUIRED` or `OPTIONAL` requiredness;
- optional lifecycle state for `OPTIONAL` criteria only; use no activation state for `REQUIRED` criteria;
- expected outcome;
- required environments, platforms, viewports, user scenarios, and technical checks;
- verification method.

Judge status only against that target scope. A macOS-only MVP that passes on its required macOS demo is `PASS`; unrequired Windows or mobile coverage does not make it `PARTIAL`. If desktop and mobile are both required and only desktop passes, use `PARTIAL`. Optional incomplete or unrun targets do not block delivery.

Give optional work one state:

- `UNACTIVATED`: listed but not executable;
- `ACTIVATED`: formally enabled and eligible for execution;
- `COMPLETED`: activated work is done;
- `DEFERRED`: intentionally not being executed.

Required criteria become executable when their plan and applicable approvals are approved. They never use optional lifecycle states. Activate optional criteria or optional work during formal plan approval or later through the recorded product authority; only `ACTIVATED` optional items are executable. Never count unactivated or deferred optional work as missing required scope.

At implementation exit, account for every criterion. Each required criterion must be completed or explicitly unresolved with an owner and next action. Each activated optional criterion must be completed or explicitly resolved. Required work may not be silently deferred, removed, or converted to optional after implementation or QA failure.

Record failure-type-specific guardrails and attempts:

| Failure type | Limit | Required next step |
| --- | --- | --- |
| Transient network/service | 3 attempts total with reasonable backoff and observed results | After attempt 3, use a safe approved alternate or `BLOCKED` |
| Deterministic implementation/test | 2 substantially similar attempts, then 1 materially different strategy | If the alternate fails, replan, block, or request the applicable decision |
| Visual/product direction | 1 failed visual checkpoint | Record failure and rejected/superseded direction; request `HUMAN_VISUAL_REVIEW` before substantial work |
| Permission/credential/authority | 1 request after denial or absence | Do not repeat; request the authority once and use `BLOCKED` if unavailable |

For every attempt, record count, error signature, strategy ID/description, previous-result summary, next allowed action, and stop condition. Treat materially equivalent failures as the same attempt sequence; prevent minor-variation loops.

## 4. Approval, permission, and decision classification

Classify workflow intent separately from tool permission.

Workflow classification precedence:

1. `BLOCKED` when no safe progress or approved fallback remains.
2. `REPLAN_REQUIRED` when evidence invalidates the plan or material scope changes.
3. The applicable visual, product, or technical human decision.
4. `AUTO_PROCEED` for approved, reversible, in-scope required work or approved, activated, reversible, in-scope optional work.

Reserve `HUMAN_TECHNICAL_APPROVAL` primarily for security, privacy/data risk, credentials, destructive actions, permissions, external effects, protected areas, difficult rollback, core architecture, major dependencies, system operations, and migrations. Do not use it for ordinary code structure, small internal refactors, or qualitative cost tradeoffs inside the plan.

Permission disposition:

- `NOT_APPLICABLE`: no tool permission is requested.
- `AUTO_PERMITTED`: the exact action satisfies every allowlist condition as a permission-policy disposition.
- `HUMAN_PERMISSION_REQUIRED`: the action is denied by policy, outside the allowlist, unclear, or needs human authority.

In V0.1, `AUTO_PERMITTED` records the policy result only. It does not claim that the Orchestrator clicked, executed, or bypassed any external tool permission interface.

The default allowlist covers project-local read/list/search, approved in-project edit/create, local build/lint/type-check/test/demo, log/output inspection, retry of an already authorized transient request within policy, and reversible local fixes. Auto-permit only when the action is exact, in the approved project/plan, local or uses an approved destination, reversible, outside protected scope, secret-free, and has no unclear external effect.

The denylist requires human permission for outside-project access; secrets, tokens, or environment variables; destructive important-file/data changes; push or external writes; deployment/publishing; authentication/payment; migrations; system installation/permissions; new/unknown destinations; protected scope; and unclear commands/effects. General plan approval is not unlimited shell authorization.

Version every decision with stable ID, explicit covered domains, kind, status (`ACTIVE`, `SUPERSEDED`, `REVOKED`), revision, rationale, `decided_by`, affected artifacts, and relationships. When replacing a decision, set `superseded_by`; when restoring history, create a new active decision with `restores_decision_id`. Preserve old rationale and artifacts.

A formal approval may cover multiple explicit domains and one artifact revision only when the approving authority is recorded for every covered domain. Record approval kind, approving authority, limitations, and excluded domains. Never infer other domains because the same person holds several roles.

## 5. Cross-tool handoff generation

Generate a handoff whenever ownership, context, tool, or failover changes. Include:

- objective, stage, target delivery level, receiving role, and exact task;
- canonical Markdown artifacts, active decision IDs/revisions, classified unknowns, and scoped criteria;
- activated optional work, protected scope, permission policy, authorities, and unresolved gates;
- primary/fallback context, failover reason, independence effect, and whether the technical approach remains valid;
- current attempt sequence, error signature, strategy, prior result, next allowed action, and stop condition;
- completed work, checks, failures, deliverables, and return format.

Never treat the handoff itself as proof of receipt or permission.

## 6. Final QA, waivers, and delivery

For every criterion, map criterion ID, requiredness, expected outcome, approved target scope, evidence, status, reviewer, reviewer type, reviewer independence, and unresolved notes.

`PARTIAL` means an approved criterion is only partly satisfied within its required target scope. It never means merely that an unrequired browser, device, platform, or environment was untested.

Delivery rules:

- Optional `PARTIAL`, `NOT_RUN`, or incomplete scope does not block `DELIVER`.
- Required `FAIL`, `NOT_RUN`, or `BLOCKED` blocks `DELIVER`.
- Required `PARTIAL` normally produces `FIX`.
- Required `PARTIAL` may permit `DELIVER` only when the final-delivery authority records an accepted-limitation waiver for the same criterion and delivery revision.
- Never silently change failed requiredness to `OPTIONAL`.

Each waiver records criterion ID, accepted limitation, user/project impact, reason, follow-up requirement if any, `decided_by`, timestamp or revision, and affected delivery revision. The waiver authority must match final delivery.

Also cover technical health, regression/protected-scope safety, product logic, and visual review. Use one disposition: `DELIVER`, `FIX`, `REPLAN`, or `BLOCKED`. Require final-delivery approval from the recorded authority and no pending required human approval.
