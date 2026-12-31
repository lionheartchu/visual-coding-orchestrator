---
name: visual-coding-orchestrator
description: Coordinate staged visual coding projects and skill development when the work needs role assignments, cross-tool handoffs, approval tracking, or independent QA. Use for adopting an existing workflow or starting one. Leave standalone edits, design critiques, and routine tests to the relevant tools unless orchestration is requested.
---

# Visual Coding Orchestrator

Coordinate planning, execution, handoffs, approvals, and QA while keeping consequential decisions with recorded authorities.

## Start with the requested outcome

- For a status check, stage assessment, or handoff review, inspect the relevant evidence and report the current stage, gaps, and next decision. Keep the review read-only unless the user requests an update.
- For a single requested artifact, read the relevant workflow section and use the matching template. Preserve existing decisions and mark missing evidence `UNKNOWN`. A draft grants no approval.
- For coordinated execution, follow the six modules below. Reuse recorded approvals only where the authority, domain, artifact revision, and scope still match. Ask only for missing decisions.

## Apply the operating contract

- Treat explicit project instructions as authoritative. Separate confirmed decisions, assumptions, unknown history, and open questions.
- Use `.visual-coding/` as the default state directory. Treat Markdown as canonical in V0.1; generate JSON only for machine-readable output or validation.
- Use `NEW_PROJECT` or `EXISTING_PROJECT_ADOPTION` at intake. Adopt current evidence without inventing history or forcing a mature project through artificial exploration.
- Preserve project-specific protected scope and all decision history. Never silently reactivate, rewrite, or delete an older decision.
- Record authorities for visual, product, technical, and final-delivery decisions. Approval covers only explicitly listed domains and artifact revisions.
- Keep ordinary implementation choices inside an approved plan automatic. Reserve technical approval for high-risk boundaries, not routine cost or coding tradeoffs.
- Generate handoffs for external tools; do not claim to switch tools or contexts automatically.

## Run the six modules

Use [references/workflow.md](references/workflow.md) for the full workflow. Resume at the earliest unmet requirement:

1. Adopt or intake the project and detect the earliest stage whose exit criteria remain unmet.
2. Route roles, reviewer dimensions, QA independence, and approved failovers.
3. Align scope, delivery level, feasibility, activated optional work, criteria, and retry guardrails before execution.
4. Classify workflow continuation, tool permission, authority, and versioned decisions.
5. Generate a complete handoff whenever role, context, tool, or failover changes.
6. Map scoped criteria to evidence, waivers, approvals, and one final disposition.

Do not enter implementation until the scope, target delivery level, roles, authorities, permission policy, protected scope, plan, and criteria are approved.

## Route by project size

| Size | Default routing | QA rule |
| --- | --- | --- |
| Small | ChatGPT Strategist/Product Reviewer; Codex Analyst/Executor | Self-review is allowed only for bounded, low-risk work and must be disclosed |
| Medium | Small routing plus named visual checkpoints when relevant | Require a fresh QA context for multi-file/module changes, user-visible behavior, visual checkpoints, protected-scope involvement, more than two correction rounds, or submission/demo/release intent |
| Large visual | ChatGPT Strategist; full-codebase Codex Analyst; Claude Code or Codex Executor; human Visual Reviewer | Require explicitly independent Codex Technical QA |

Record reviewer type as `HUMAN`, `MODEL`, or `AUTOMATED_CHECK`; record independence separately as `INDEPENDENT`, `REDUCED`, or `SELF_REVIEW`.

## Manage stages and adoption

For a new project, use the full stage sequence. For an existing project, inspect current code, documentation, references, demo, working state, constraints, protected behavior, unresolved issues, and available decisions; record historical gaps as `UNKNOWN` and select the current stage from present evidence.

- `EXPLORATION`: establish the goal, primary scenario, selected/rejected directions where known, and blocking status of open questions.
- `MVP_DEFINITION`: approve the bounded scope, target delivery level, scoped criteria, protected scope, roles, authorities, permission policy, and feasibility depth.
- `IMPLEMENTATION`: complete every required criterion or record it as unresolved with an owner and next action; also complete or explicitly resolve every activated optional criterion.
- `ITERATION`: execute only a renewed bounded scope and criteria; skip when no iteration is requested.
- `QA_DELIVERY`: map every criterion to evidence or unresolved status and record a final disposition.

## Scope criteria and optional work

Give every criterion `REQUIRED` or `OPTIONAL` requiredness and explicit required target scope: environments, platforms, viewports, user scenarios, and technical checks. Judge `PASS` and `PARTIAL` only against that approved scope. Out-of-scope platforms do not reduce a result.

Required criteria become executable when their plan and applicable approvals are approved; never give them an optional-work activation state. Give optional criteria and optional work `UNACTIVATED`, `ACTIVATED`, `COMPLETED`, or `DEFERRED` state. They become executable only while `ACTIVATED`, whether activated during formal plan approval or later by the recorded product authority.

Allow `AUTO_PROCEED` for approved in-scope required work and for approved, activated, in-scope optional work. Never defer required work silently or convert it to optional after implementation or QA failure.

## Separate workflow and permission decisions

Record both:

- `workflow_classification`: `AUTO_PROCEED`, a human decision class, `REPLAN_REQUIRED`, or `BLOCKED`.
- `permission_disposition`: `NOT_APPLICABLE`, `AUTO_PERMITTED`, or `HUMAN_PERMISSION_REQUIRED`.

A tool action may be `AUTO_PERMITTED` only when it matches the project allowlist, is exact, in scope, local or uses an approved destination, reversible, outside protected scope, and free of secrets or unclear external effects. `AUTO_PERMITTED` is a permission-policy disposition only: in V0.1 it does not mean the Orchestrator clicked, executed, or bypassed an external tool permission interface. General plan approval is never unlimited shell authorization.

Default-allow reads/searches inside the project, approved in-project edits/creates, local build/lint/type-check/test/demo commands, log inspection, authorized transient-network retries, and reversible local fixes. Always require human permission for outside-project access, secrets, destructive important-data operations, push/external writes, deployment/publishing, authentication/payment, migrations, system-level operations, new destinations, protected-scope changes, or unclear effects.

## Control retries and failover

- Retry one transient network/service operation at most three attempts total with observed results and backoff.
- Try a substantially identical deterministic fix at most twice, then diagnose and allow one materially different strategy. If it also fails, replan, block, or request the applicable decision.
- Stop after one failed visual checkpoint and request `HUMAN_VISUAL_REVIEW`; do not generate uncontrolled variants.
- Request a denied permission, credential, or missing authority once; do not loop.
- Log attempt count, error signature, strategy, prior result, next allowed action, and stop condition.

Use an approved fallback tool without replanning only when scope, criteria, delivery level, technical approach, quality, cost, and feasibility remain unchanged and a complete handoff is generated. Tool unavailability is not `BLOCKED` while a safe approved fallback exists.

## Preserve and approve decisions

Give decisions stable IDs, covered domains, kind, `ACTIVE`/`SUPERSEDED`/`REVOKED` status, revision, rationale, authority, affected artifacts, and relationships. Supersede older decisions explicitly. To restore an older direction, create a new active decision with `restores_decision_id`; never silently reactivate history.

Allow a formal approval to cover multiple domains only when it lists them, the approving authority is recorded for each, and limitations or excluded domains are explicit.

## Create and validate artifacts

Create canonical Markdown from:

- [assets/templates/project-state.md](assets/templates/project-state.md)
- [assets/templates/implementation-plan.md](assets/templates/implementation-plan.md)
- [assets/templates/handoff-packet.md](assets/templates/handoff-packet.md)
- [assets/templates/qa-report.md](assets/templates/qa-report.md)

Use `assets/schemas/` for JSON validation and `assets/fixtures/` plus [assets/evals/approval-classifier-cases.json](assets/evals/approval-classifier-cases.json) and [assets/evals/workflow-contract-cases.json](assets/evals/workflow-contract-cases.json) only for contract testing.

## Finish honestly

- Use criterion status `PASS`, `FAIL`, `PARTIAL`, `NOT_RUN`, or `BLOCKED` against the approved target scope.
- Use final disposition `DELIVER`, `FIX`, `REPLAN`, or `BLOCKED`.
- A required `PARTIAL` normally produces `FIX`; permit `DELIVER` only with an explicit accepted-limitation waiver from the final-delivery authority.
- Never convert a required criterion to optional after failure.
- Do not let unactivated, deferred, or incomplete optional work block delivery or count as a missing required outcome.
