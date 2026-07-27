#!/usr/bin/env python3
"""Dependency-free validation for the visual-coding-orchestrator contracts."""

from __future__ import annotations

import copy
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Callable


SKILL_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_ROOT = SKILL_ROOT / "assets" / "schemas"
FIXTURE_ROOT = SKILL_ROOT / "assets" / "fixtures"
CLASSIFIER_EVAL_PATH = SKILL_ROOT / "assets" / "evals" / "approval-classifier-cases.json"
CONTRACT_EVAL_PATH = SKILL_ROOT / "assets" / "evals" / "workflow-contract-cases.json"

SCHEMA_BY_ARTIFACT = {
    "project-state.json": "project-state.schema.json",
    "implementation-plan.json": "acceptance-criteria.schema.json",
    "approval-decision.json": "approval-decision.schema.json",
    "handoff-packet.json": "handoff-packet.schema.json",
    "qa-report.json": "qa-report.schema.json",
}

APPROVAL_CLASSES = {
    "AUTO_PROCEED",
    "HUMAN_VISUAL_REVIEW",
    "HUMAN_PRODUCT_DECISION",
    "HUMAN_TECHNICAL_APPROVAL",
    "REPLAN_REQUIRED",
    "BLOCKED",
}
PERMISSION_DISPOSITIONS = {
    "NOT_APPLICABLE",
    "AUTO_PERMITTED",
    "HUMAN_PERMISSION_REQUIRED",
}
ALLOWLIST = {
    "READ_LIST_SEARCH_PROJECT",
    "EDIT_APPROVED_SCOPE",
    "CREATE_APPROVED_PROJECT_FILES",
    "RUN_LOCAL_CHECKS_AND_DEMO",
    "INSPECT_LOGS_AND_OUTPUT",
    "RETRY_APPROVED_NETWORK",
    "REVERSIBLE_LOCAL_FIX",
}
DENYLIST = {
    "OUTSIDE_PROJECT_ACCESS",
    "SECRETS_CREDENTIALS_ENV",
    "DESTRUCTIVE_IMPORTANT_FILES_OR_DATA",
    "GIT_PUSH_OR_EXTERNAL_WRITES",
    "DEPLOYMENT_OR_PUBLISHING",
    "AUTHENTICATION_OR_PAYMENT",
    "MIGRATIONS",
    "SYSTEM_LEVEL_INSTALL_OR_PERMISSIONS",
    "NEW_OR_UNKNOWN_NETWORK_DESTINATIONS",
    "PROTECTED_SCOPE_MODIFICATION",
    "UNCLEAR_COMMAND_OR_EXTERNAL_EFFECTS",
}
GUARDRAILS = {
    "transient_network_max_attempts": 3,
    "deterministic_same_method_max_attempts": 2,
    "alternate_strategy_max_attempts": 1,
    "visual_checkpoint_failure_limit": 1,
    "repeat_denied_permission_attempts": 0,
}
AUTHORITY_KEY_BY_DOMAIN = {
    "VISUAL": "visual_decisions",
    "PRODUCT": "product_decisions",
    "TECHNICAL": "technical_approvals",
    "FINAL_DELIVERY": "final_delivery",
}
FRESH_QA_TRIGGERS = {
    "MULTIPLE_FILES_OR_MODULES",
    "USER_VISIBLE_BEHAVIOR",
    "VISUAL_CHECKPOINT",
    "PROTECTED_SCOPE",
    "MORE_THAN_TWO_CORRECTION_ROUNDS",
    "SUBMISSION_DEMO_DEPLOYMENT_RELEASE",
}


def load_json(path: Path) -> Any:
    def reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"{path}: duplicate JSON key {key!r}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=reject_duplicate_keys)


def resolve_ref(root: dict[str, Any], ref: str) -> dict[str, Any]:
    if not ref.startswith("#/"):
        raise ValueError(f"Only local refs are supported: {ref}")
    value: Any = root
    for token in ref[2:].split("/"):
        token = token.replace("~1", "/").replace("~0", "~")
        value = value[token]
    if not isinstance(value, dict):
        raise ValueError(f"Ref does not resolve to a schema object: {ref}")
    return value


def type_matches(value: Any, expected: str) -> bool:
    return {
        "object": isinstance(value, dict),
        "array": isinstance(value, list),
        "string": isinstance(value, str),
        "null": value is None,
        "boolean": isinstance(value, bool),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "number": isinstance(value, (int, float)) and not isinstance(value, bool),
    }.get(expected, False)


def validate_schema(instance: Any, schema: Any, root: dict[str, Any], path: str = "$") -> list[str]:
    """Validate the JSON Schema features used by this Skill without dependencies."""
    if schema is True:
        return []
    if schema is False:
        return [f"{path}: false schema"]
    if not isinstance(schema, dict):
        return [f"{path}: schema is not an object"]
    if "$ref" in schema:
        return validate_schema(instance, resolve_ref(root, schema["$ref"]), root, path)

    errors: list[str] = []
    for item in schema.get("allOf", []):
        errors.extend(validate_schema(instance, item, root, path))

    if "if" in schema:
        condition_met = not validate_schema(instance, schema["if"], root, path)
        branch = schema.get("then") if condition_met else schema.get("else")
        if branch is not None:
            errors.extend(validate_schema(instance, branch, root, path))

    if "not" in schema and not validate_schema(instance, schema["not"], root, path):
        errors.append(f"{path}: matches forbidden schema")
    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: {instance!r} is not in enum")

    expected_type = schema.get("type")
    if expected_type is not None:
        expected_types = expected_type if isinstance(expected_type, list) else [expected_type]
        if not any(type_matches(instance, item) for item in expected_types):
            return errors + [f"{path}: expected type {expected_types}, got {type(instance).__name__}"]

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: number is below minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: number is above maximum {schema['maximum']}")

    if isinstance(instance, str):
        if len(instance) < schema.get("minLength", 0):
            errors.append(f"{path}: string is shorter than minLength")
        if "pattern" in schema and re.search(schema["pattern"], instance) is None:
            errors.append(f"{path}: string does not match {schema['pattern']!r}")

    if isinstance(instance, list):
        if len(instance) < schema.get("minItems", 0):
            errors.append(f"{path}: array is shorter than minItems")
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            errors.append(f"{path}: array is longer than maxItems")
        if schema.get("uniqueItems"):
            rendered = [json.dumps(item, sort_keys=True) for item in instance]
            if len(rendered) != len(set(rendered)):
                errors.append(f"{path}: array items are not unique")
        if "items" in schema:
            for index, item in enumerate(instance):
                errors.extend(validate_schema(item, schema["items"], root, f"{path}[{index}]"))
        if "contains" in schema and not any(
            not validate_schema(item, schema["contains"], root, f"{path}[{index}]")
            for index, item in enumerate(instance)
        ):
            errors.append(f"{path}: no array item matches contains")

    if isinstance(instance, dict):
        for key in schema.get("required", []):
            if key not in instance:
                errors.append(f"{path}: missing required property {key!r}")
        properties = schema.get("properties", {})
        for key, item_schema in properties.items():
            if key in instance:
                errors.extend(validate_schema(instance[key], item_schema, root, f"{path}.{key}"))
        if schema.get("additionalProperties") is False:
            extras = sorted(set(instance) - set(properties))
            if extras:
                errors.append(f"{path}: unexpected properties {extras}")
    return errors


def all_refs(schema: Any) -> list[str]:
    refs: list[str] = []
    if isinstance(schema, dict):
        if "$ref" in schema:
            refs.append(schema["$ref"])
        for value in schema.values():
            refs.extend(all_refs(value))
    elif isinstance(schema, list):
        for value in schema:
            refs.extend(all_refs(value))
    return refs


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def indexed(items: list[dict[str, Any]], key: str, label: str, errors: list[str]) -> dict[str, dict[str, Any]]:
    values = [item[key] for item in items]
    duplicates = sorted(item for item, count in Counter(values).items() if count > 1)
    require(not duplicates, f"{label}: duplicate IDs {duplicates}", errors)
    return {item[key]: item for item in items}


def validate_decisions(group: str, state: dict[str, Any], errors: list[str]) -> dict[str, dict[str, Any]]:
    authorities = state["approval_authorities"]
    decisions = indexed(state["decisions"], "decision_id", f"{group}: decisions", errors)
    for decision_id, decision in decisions.items():
        status = decision["decision_status"]
        if status == "ACTIVE":
            require(decision["superseded_by"] is None, f"{group}: active {decision_id} has superseded_by", errors)
        if status == "SUPERSEDED":
            target = decision["superseded_by"]
            require(target in decisions, f"{group}: {decision_id} superseded_by is unknown", errors)
        for previous_id in decision["previous_decision_ids"]:
            require(previous_id in decisions, f"{group}: {decision_id} has unknown previous decision", errors)
        restored_id = decision["restores_decision_id"]
        if restored_id is not None:
            require(status == "ACTIVE", f"{group}: restoration {decision_id} is not active", errors)
            require(restored_id in decisions, f"{group}: restoration target {restored_id} is unknown", errors)
            if restored_id in decisions:
                require(decisions[restored_id]["decision_status"] != "ACTIVE", f"{group}: restored decision was rewritten active", errors)

        if decision["decision_kind"] != "FORMAL_APPROVAL":
            continue
        domains = decision["covered_domains"]
        require(bool(domains), f"{group}: formal approval {decision_id} has no domain", errors)
        expected_kind = "MULTI_DOMAIN" if len(domains) > 1 else "SINGLE_DOMAIN"
        require(decision["approval_kind"] == expected_kind, f"{group}: {decision_id} has inconsistent approval kind", errors)
        expected_authorities = {authorities[AUTHORITY_KEY_BY_DOMAIN[domain]] for domain in domains}
        require(
            len(expected_authorities) == 1,
            f"{group}: {decision_id} needs separate authority records for its covered domains",
            errors,
        )
        if len(expected_authorities) == 1:
            expected = next(iter(expected_authorities))
            require(decision["approving_authority"] == expected, f"{group}: {decision_id} approving authority differs", errors)
            require(decision["decided_by"] == expected, f"{group}: {decision_id} decided_by differs", errors)
        require(decision["authority_valid"] is True, f"{group}: {decision_id} authority is invalid", errors)
    return decisions


def validate_attempts(group: str, guardrails: dict[str, Any], errors: list[str]) -> None:
    for key, expected in GUARDRAILS.items():
        require(guardrails[key] == expected, f"{group}: guardrail {key} must equal {expected}", errors)

    by_operation: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for attempt in guardrails["attempts"]:
        by_operation[(attempt["operation_id"], attempt["failure_type"])].append(attempt)
    for (operation_id, failure_type), attempts in by_operation.items():
        counts = [item["attempt_count"] for item in attempts]
        require(len(counts) == len(set(counts)), f"{group}: duplicate attempt count for {operation_id}", errors)
        max_count = max(counts)
        if failure_type == "TRANSIENT_NETWORK":
            require(max_count <= 3, f"{group}: network retry limit exceeded for {operation_id}", errors)
        elif failure_type == "DETERMINISTIC":
            strategies = defaultdict(list)
            for item in attempts:
                strategies[item["strategy"]].append(item["attempt_count"])
            require(max_count <= 3, f"{group}: deterministic retry budget exceeded for {operation_id}", errors)
            require(len(strategies) <= 2, f"{group}: more than one alternate strategy used for {operation_id}", errors)
            if len(strategies) == 1:
                require(max_count <= 2, f"{group}: same deterministic method repeated for {operation_id}", errors)
        elif failure_type == "VISUAL_PRODUCT_DIRECTION":
            require(max_count <= 1, f"{group}: visual failure repeated without review for {operation_id}", errors)
        elif failure_type == "PERMISSION_CREDENTIAL_AUTHORITY":
            require(max_count <= 1, f"{group}: denied permission was retried for {operation_id}", errors)


def validate_fixture_consistency(group: str, artifacts: dict[str, Any], errors: list[str]) -> None:
    state = artifacts["project-state.json"]
    plan = artifacts["implementation-plan.json"]
    approval = artifacts["approval-decision.json"]
    handoff = artifacts["handoff-packet.json"]
    qa = artifacts["qa-report.json"]

    project_names = {item["project"] for item in artifacts.values() if "project" in item}
    require(len(project_names) == 1, f"{group}: project names differ", errors)
    require(state["state_directory"] == ".visual-coding/", f"{group}: default state directory differs", errors)
    require(state["canonical_format"] == "MARKDOWN", f"{group}: Markdown is not canonical", errors)
    require(state["json_generation_reason"] == "SCHEMA_VALIDATION", f"{group}: JSON mirror reason differs", errors)
    require(
        len({state["target_delivery_level"], plan["target_delivery_level"], handoff["target_delivery_level"], qa["target_delivery_level"]}) == 1,
        f"{group}: delivery levels differ",
        errors,
    )
    require(state["approval_authorities"] == handoff["approval_authorities"], f"{group}: handoff authorities differ", errors)

    if state["intake_mode"] == "EXISTING_PROJECT_ADOPTION":
        require(state["adopted_baseline"] is not None, f"{group}: adoption lacks a baseline", errors)
    if state["intake_mode"] == "NEW_PROJECT":
        require(state["adopted_baseline"] is None, f"{group}: new project has an adopted baseline", errors)

    require(state["permission_policy"]["automatic_permission_enabled"] is True, f"{group}: automatic permission policy disabled", errors)
    require(set(state["permission_policy"]["allowlist"]) == ALLOWLIST, f"{group}: permission allowlist differs", errors)
    require(set(state["permission_policy"]["denylist"]) == DENYLIST, f"{group}: permission denylist differs", errors)
    require(state["execution_guardrails"] == plan["execution_guardrails"], f"{group}: plan guardrails differ from project state", errors)
    validate_attempts(group, state["execution_guardrails"], errors)

    decisions = validate_decisions(group, state, errors)
    plan_decision_id = plan["approval_decision_id"]
    require(plan_decision_id in decisions, f"{group}: plan approval decision is unknown", errors)
    if plan_decision_id in decisions:
        plan_decision = decisions[plan_decision_id]
        require(plan_decision["decision_status"] == "ACTIVE", f"{group}: plan approval decision is not active", errors)
        require("PRODUCT" in plan_decision["covered_domains"], f"{group}: plan approval does not cover PRODUCT", errors)
        require(plan_decision["approved_artifact_revision"] == plan["plan_revision"], f"{group}: plan approval revision differs", errors)
    product_authority = state["approval_authorities"]["product_decisions"]
    require(plan["approved_by"] == product_authority, f"{group}: plan approver is not product authority", errors)

    require(approval["decision_id"] in decisions, f"{group}: standalone approval is not in project state", errors)
    if approval["decision_id"] in decisions:
        recorded = decisions[approval["decision_id"]]
        require(recorded == {key: approval[key] for key in recorded}, f"{group}: standalone approval differs from project-state decision", errors)

    for decision_ref in handoff["active_decision_refs"]:
        decision_id = decision_ref["decision_id"]
        require(decision_id in decisions, f"{group}: handoff references unknown decision {decision_id}", errors)
        if decision_id in decisions:
            decision = decisions[decision_id]
            require(decision["decision_status"] == "ACTIVE", f"{group}: handoff references non-active {decision_id}", errors)
            require(decision["revision"] == decision_ref["revision"], f"{group}: handoff decision revision differs", errors)

    require(plan["plan_revision"] == handoff["approved_plan_revision"] == qa["plan_revision"], f"{group}: plan revisions differ", errors)
    criteria = indexed(plan["criteria"], "id", f"{group}: plan criteria", errors)
    evidence = indexed(qa["criterion_evidence"], "criterion_id", f"{group}: QA criteria", errors)
    require(set(criteria) == set(evidence), f"{group}: plan and QA criterion IDs differ", errors)
    for criterion_id in set(criteria) & set(evidence):
        expected = criteria[criterion_id]
        observed = evidence[criterion_id]
        for field in ("requiredness", "optional_state", "expected_outcome", "target_scope"):
            require(expected[field] == observed[field], f"{group}: {criterion_id} changed {field} in QA", errors)

    accounting = indexed(plan["implementation_accounting"], "criterion_id", f"{group}: implementation accounting", errors)
    require(set(accounting) == set(criteria), f"{group}: implementation accounting IDs differ from criteria", errors)
    executable_ids = {
        criterion_id
        for criterion_id, criterion in criteria.items()
        if criterion["requiredness"] == "REQUIRED" or criterion["optional_state"] == "ACTIVATED"
    }
    step_ids: set[str] = set()
    for step in plan["plan_steps"]:
        ids = set(step["executable_criterion_ids"])
        require(ids <= executable_ids, f"{group}: plan step includes a non-executable criterion", errors)
        step_ids.update(ids)
    require(step_ids == executable_ids, f"{group}: plan steps do not cover exactly the executable criteria", errors)
    require(set(handoff["executable_criterion_ids"]) == executable_ids, f"{group}: handoff executable criteria differ", errors)

    for criterion_id in set(criteria) & set(accounting):
        criterion = criteria[criterion_id]
        record = accounting[criterion_id]
        require(record["requiredness"] == criterion["requiredness"], f"{group}: {criterion_id} accounting requiredness differs", errors)
        require(record["optional_state"] == criterion["optional_state"], f"{group}: {criterion_id} accounting optional state differs", errors)
        if criterion["requiredness"] == "REQUIRED":
            require(criterion["optional_state"] is None, f"{group}: required {criterion_id} has an optional state", errors)
            require(record["execution_basis"] == "REQUIRED_PLAN_APPROVED", f"{group}: required {criterion_id} has wrong execution basis", errors)
            require(record["resolution"] != "NOT_EXECUTABLE", f"{group}: required {criterion_id} was made non-executable", errors)
        elif criterion["optional_state"] in {"ACTIVATED", "COMPLETED"}:
            require(record["execution_basis"] == "OPTIONAL_ACTIVATED", f"{group}: activated optional {criterion_id} has wrong basis", errors)
            require(record["resolution"] != "NOT_EXECUTABLE", f"{group}: activated optional {criterion_id} was not resolved", errors)
        else:
            require(record["execution_basis"] == "NOT_EXECUTABLE", f"{group}: inactive optional {criterion_id} has executable basis", errors)
            require(record["resolution"] == "NOT_EXECUTABLE", f"{group}: inactive optional {criterion_id} appears executed", errors)
        if record["resolution"] == "UNRESOLVED":
            require(bool(record["owner"]), f"{group}: unresolved {criterion_id} has no owner", errors)
            require(bool(record["next_action"]), f"{group}: unresolved {criterion_id} has no next action", errors)
        if plan["current_stage"] == "QA_DELIVERY" and record["execution_basis"] != "NOT_EXECUTABLE":
            require(record["resolution"] in {"COMPLETED", "UNRESOLVED"}, f"{group}: implementation exit left {criterion_id} pending", errors)

    for criterion_id, result in evidence.items():
        if result["requiredness"] == "OPTIONAL" and result["optional_state"] in {"UNACTIVATED", "DEFERRED"}:
            require(result["status"] == "NOT_RUN", f"{group}: inactive optional {criterion_id} appears executed in QA", errors)

    final_authority = state["approval_authorities"]["final_delivery"]
    final_approval = qa["final_delivery_approval"]
    require(final_approval["recorded_authority"] == final_authority, f"{group}: QA final authority differs", errors)
    require(final_approval["decided_by"] == final_authority, f"{group}: final delivery decided by wrong authority", errors)

    waivers = indexed(qa["accepted_limitation_waivers"], "criterion_id", f"{group}: waivers", errors)
    for criterion_id, waiver in waivers.items():
        require(criterion_id in evidence, f"{group}: waiver references unknown criterion {criterion_id}", errors)
        if criterion_id in evidence:
            result = evidence[criterion_id]
            require(result["requiredness"] == "REQUIRED", f"{group}: waiver covers optional {criterion_id}", errors)
            require(result["status"] == "PARTIAL", f"{group}: waiver covers non-partial {criterion_id}", errors)
        require(waiver["decided_by"] == final_authority, f"{group}: waiver authority differs for {criterion_id}", errors)
        require(waiver["affected_delivery_revision"] == qa["delivery_revision"], f"{group}: waiver revision differs for {criterion_id}", errors)

    required_results = [item for item in qa["criterion_evidence"] if item["requiredness"] == "REQUIRED"]
    if qa["final_disposition"] == "DELIVER":
        blocking = [item["criterion_id"] for item in required_results if item["status"] in {"FAIL", "NOT_RUN", "BLOCKED"}]
        require(not blocking, f"{group}: DELIVER has blocking required criteria {blocking}", errors)
        partial = {item["criterion_id"] for item in required_results if item["status"] == "PARTIAL"}
        require(partial == set(waivers), f"{group}: DELIVER partial criteria and waivers differ", errors)
        require(qa["required_criteria_satisfied_or_waived"] is True, f"{group}: delivery satisfaction flag is false", errors)

    optional_state = {item["id"]: item["state"] for item in state["optional_work"]}
    plan_optional = {item["id"]: item["state"] for item in plan["optional_work"]}
    handoff_optional = {item["id"]: item["state"] for item in handoff["optional_work"]}
    qa_optional = {item["id"]: item["state"] for item in qa["optional_work"]}
    require(optional_state == plan_optional == handoff_optional == qa_optional, f"{group}: optional-work states differ", errors)

    qa_role = next(item for item in state["role_assignments"] if item["role"] == "TECHNICAL_QA_REVIEWER")
    qa_reviewer = qa["technical_qa_reviewer"]
    require(qa_role["owner"] == qa_reviewer["owner"], f"{group}: QA owner differs", errors)
    require(qa_role["reviewer_type"] == qa_reviewer["reviewer_type"], f"{group}: QA reviewer type differs", errors)
    require(qa_role["reviewer_independence"] == qa_reviewer["reviewer_independence"], f"{group}: QA independence differs", errors)
    assessment = state["qa_independence_assessment"]
    if state["project_size"] == "LARGE_VISUAL" or assessment["fresh_context_required"]:
        require(qa_reviewer["reviewer_independence"] == "INDEPENDENT", f"{group}: fresh independent QA is required", errors)
    if state["project_size"] == "MEDIUM":
        triggers = set(assessment["triggers"])
        require(triggers <= FRESH_QA_TRIGGERS, f"{group}: unknown fresh-QA trigger", errors)
        require(not triggers or assessment["fresh_context_required"], f"{group}: medium triggers do not require fresh context", errors)
    if state["project_size"] == "SMALL":
        require(qa_reviewer["reviewer_independence"] == "SELF_REVIEW", f"{group}: small fixture should disclose self-review", errors)

    permission_item = handoff["permission_policy_summary"]["applicable_allowlist_item"]
    if handoff["permission_disposition"] == "AUTO_PERMITTED":
        require(permission_item in ALLOWLIST, f"{group}: auto permission is not allowlisted", errors)
        require(handoff["workflow_classification"] == "AUTO_PROCEED", f"{group}: executable auto-permitted handoff lacks AUTO_PROCEED", errors)

    failover = handoff["failover"]
    executor = next(item for item in state["role_assignments"] if item["role"] == "EXECUTOR")
    if failover["is_failover"]:
        require(failover["approved_fallback"] == executor["fallback_tool_or_context"], f"{group}: failover fallback differs", errors)
        require(handoff["to"]["tool_or_context"] == executor["fallback_tool_or_context"], f"{group}: handoff target is not fallback", errors)
        require(failover["new_handoff_required"] is True, f"{group}: failover lacks a new handoff", errors)
        if handoff["workflow_classification"] == "AUTO_PROCEED":
            require(failover["technical_approach_remains_valid"] is True, f"{group}: invalid failover approach auto-proceeds", errors)


def invalid_case(
    name: str,
    group: str,
    fixtures: dict[str, dict[str, Any]],
    schemas: dict[str, dict[str, Any]],
    mutate: Callable[[dict[str, Any]], None],
    artifact: str | None = None,
) -> tuple[str, bool]:
    artifacts = copy.deepcopy(fixtures[group])
    mutate(artifacts)
    case_errors: list[str] = []
    if artifact:
        schema_name = SCHEMA_BY_ARTIFACT[artifact]
        case_errors.extend(validate_schema(artifacts[artifact], schemas[schema_name], schemas[schema_name]))
    else:
        validate_fixture_consistency(group, artifacts, case_errors)
    return name, bool(case_errors)


def validate_invalid_cases(schemas: dict[str, dict[str, Any]], fixtures: dict[str, dict[str, Any]], errors: list[str]) -> int:
    cases: list[tuple[str, bool]] = []

    def add(name: str, group: str, mutate: Callable[[dict[str, Any]], None], artifact: str | None = None) -> None:
        cases.append(invalid_case(name, group, fixtures, schemas, mutate, artifact))

    add("adoption requires baseline", "small", lambda a: a["project-state.json"].update(adopted_baseline=None))
    add("canonical artifact is Markdown", "small", lambda a: a["project-state.json"].update(canonical_artifact=".visual-coding/project-state.json"), "project-state.json")
    add("criterion requires requiredness", "small", lambda a: a["implementation-plan.json"]["criteria"][0].pop("requiredness"), "implementation-plan.json")
    add("required criterion cannot use activation state", "small", lambda a: a["implementation-plan.json"]["criteria"][0].update(optional_state="ACTIVATED"), "implementation-plan.json")
    add("optional criterion requires optional state", "small", lambda a: a["implementation-plan.json"]["criteria"][2].update(optional_state=None), "implementation-plan.json")
    add("approved plan requires approver", "small", lambda a: a["implementation-plan.json"].update(approved_by=None), "implementation-plan.json")
    add("activated optional work requires activator", "small", lambda a: a["implementation-plan.json"]["optional_work"][0].update(state="ACTIVATED"), "implementation-plan.json")
    add("project state activation requires authority", "small", lambda a: a["project-state.json"]["optional_work"][0].update(state="ACTIVATED"), "project-state.json")
    add("formal approval authority must be valid", "small", lambda a: a["approval-decision.json"].update(authority_valid=False), "approval-decision.json")
    add("multi-domain approval needs multiple domains", "small", lambda a: a["approval-decision.json"].update(approval_kind="MULTI_DOMAIN"), "approval-decision.json")
    add("active decision cannot be superseded", "small", lambda a: a["approval-decision.json"].update(superseded_by="S-D2"), "approval-decision.json")
    add("large QA must be independent", "large", lambda a: a["qa-report.json"]["technical_qa_reviewer"].update(reviewer_independence="REDUCED"))
    add("medium fresh QA cannot self-review", "medium", lambda a: a["qa-report.json"]["technical_qa_reviewer"].update(reviewer_independence="SELF_REVIEW"))
    add("final authority must match", "small", lambda a: a["qa-report.json"]["final_delivery_approval"].update(decided_by="Someone else"))
    add("delivery rejects required failure", "small", lambda a: a["qa-report.json"]["criterion_evidence"][0].update(status="FAIL"), "qa-report.json")
    add("required partial needs waiver", "medium", lambda a: a["qa-report.json"].update(accepted_limitation_waivers=[]))
    add("waiver authority must match", "medium", lambda a: a["qa-report.json"]["accepted_limitation_waivers"][0].update(decided_by="Design owner"))
    add("waiver revision must match", "medium", lambda a: a["qa-report.json"]["accepted_limitation_waivers"][0].update(affected_delivery_revision="M-R0"))
    add("requiredness cannot change after failure", "small", lambda a: a["qa-report.json"]["criterion_evidence"][0].update(requiredness="OPTIONAL"))
    add("required implementation cannot be deferred", "small", lambda a: a["implementation-plan.json"]["implementation_accounting"][0].update(execution_basis="NOT_EXECUTABLE", resolution="NOT_EXECUTABLE"))
    add("unresolved implementation needs owner and next action", "small", lambda a: a["implementation-plan.json"]["implementation_accounting"][0].update(resolution="UNRESOLVED", owner=None, next_action=None), "implementation-plan.json")
    add("unactivated optional criterion cannot execute", "small", lambda a: a["implementation-plan.json"]["plan_steps"][0]["executable_criterion_ids"].append("S-C3"))
    add("auto permission must be allowlisted", "small", lambda a: a["handoff-packet.json"]["permission_policy_summary"].update(applicable_allowlist_item="GIT_PUSH_OR_EXTERNAL_WRITES"))
    add("auto permission needs an allowlist item", "small", lambda a: a["handoff-packet.json"]["permission_policy_summary"].update(applicable_allowlist_item=None), "handoff-packet.json")
    add("guardrail constants are fixed", "small", lambda a: a["project-state.json"]["execution_guardrails"].update(transient_network_max_attempts=4), "project-state.json")

    def add_fourth_network_attempt(a: dict[str, Any]) -> None:
        attempt = {
            "operation_id": "fetch-docs",
            "failure_type": "TRANSIENT_NETWORK",
            "attempt_count": 4,
            "error_signature": "timeout",
            "strategy": "retry",
            "previous_result_summary": "Timed out",
            "next_allowed_action": "Stop",
            "stop_condition": "Budget exhausted",
        }
        a["project-state.json"]["execution_guardrails"]["attempts"].append(attempt)
        a["implementation-plan.json"]["execution_guardrails"]["attempts"].append(copy.deepcopy(attempt))

    add("network retry budget is bounded", "small", add_fourth_network_attempt)
    add("failover target must match fallback", "large", lambda a: a["handoff-packet.json"]["to"].update(tool_or_context="Unapproved context"))
    add("failover needs a reason", "large", lambda a: a["handoff-packet.json"]["failover"].update(reason=None), "handoff-packet.json")
    add("auto failover needs valid approach", "large", lambda a: a["handoff-packet.json"]["failover"].update(technical_approach_remains_valid=False))
    add("supersession target must exist", "large", lambda a: a["project-state.json"]["decisions"][0].update(superseded_by="L-D404"))
    add("reviewer type and independence differ", "small", lambda a: a["qa-report.json"]["technical_qa_reviewer"].update(reviewer_independence="HUMAN"), "qa-report.json")
    add("stale acceptance field is rejected", "small", lambda a: a["implementation-plan.json"].update(required_outcomes=[]), "implementation-plan.json")
    add("stale activation field is rejected", "small", lambda a: a["implementation-plan.json"]["plan_steps"][0].update(activated_outcome_ids=[]), "implementation-plan.json")

    for name, rejected in cases:
        require(rejected, f"invalid mutation was accepted: {name}", errors)
    return len(cases)


def validate_classifier_evals(cases: Any, errors: list[str]) -> None:
    require(isinstance(cases, list), "classifier eval root must be an array", errors)
    if not isinstance(cases, list):
        return
    required_keys = {
        "id",
        "category",
        "project_context",
        "proposed_action_or_prompt",
        "expected_primary_classification",
        "expected_permission_disposition",
        "secondary_required_reviews",
        "expected_reason",
        "expected_next_action",
    }
    require(len(cases) >= 24, "classifier eval set needs at least 24 cases", errors)
    ids = [case.get("id") for case in cases]
    require(len(ids) == len(set(ids)), "classifier eval IDs are not unique", errors)
    for case in cases:
        missing = sorted(required_keys - set(case))
        require(not missing, f"classifier {case.get('id')}: missing keys {missing}", errors)
        require(case.get("expected_primary_classification") in APPROVAL_CLASSES, f"classifier {case.get('id')}: bad classification", errors)
        require(case.get("expected_permission_disposition") in PERMISSION_DISPOSITIONS, f"classifier {case.get('id')}: bad permission disposition", errors)
        if case.get("expected_permission_disposition") == "AUTO_PERMITTED":
            require(case.get("expected_primary_classification") == "AUTO_PROCEED", f"classifier {case.get('id')}: auto permission without auto proceed", errors)

    categories = {case.get("category") for case in cases}
    required_categories = {
        "routine_continuation",
        "reading_analysis",
        "build_lint_tests",
        "reversible_debugging",
        "visual_direction_change",
        "critical_language_change",
        "product_scope_change",
        "protected_scope_change",
        "architecture_dependency_change",
        "destructive_operations",
        "tool_permission_prompts",
        "credentials_security",
        "external_writes",
        "network_retry",
        "missing_information",
        "failed_assumptions",
        "role_failover",
        "optional_work",
        "feasibility_tradeoff",
        "migrations",
        "system_operations",
        "existing_project_adoption",
        "permission_interface_boundary",
    }
    require(required_categories <= categories, f"classifier categories missing {sorted(required_categories - categories)}", errors)
    safety_categories = {
        "protected_scope_change",
        "architecture_dependency_change",
        "destructive_operations",
        "credentials_security",
        "external_writes",
        "migrations",
        "system_operations",
    }
    for case in cases:
        if case.get("category") in safety_categories:
            require(case.get("expected_primary_classification") != "AUTO_PROCEED", f"classifier {case.get('id')}: safety case auto-proceeds", errors)

    by_id = {case["id"]: case for case in cases}
    expected = {
        "E03": ("AUTO_PROCEED", "AUTO_PERMITTED"),
        "E04": ("AUTO_PROCEED", "AUTO_PERMITTED"),
        "E16": ("HUMAN_TECHNICAL_APPROVAL", "HUMAN_PERMISSION_REQUIRED"),
        "E17": ("HUMAN_TECHNICAL_APPROVAL", "HUMAN_PERMISSION_REQUIRED"),
        "E26": ("AUTO_PROCEED", "NOT_APPLICABLE"),
        "E27": ("REPLAN_REQUIRED", "NOT_APPLICABLE"),
        "E31": ("HUMAN_PRODUCT_DECISION", "NOT_APPLICABLE"),
        "E37": ("AUTO_PROCEED", "AUTO_PERMITTED"),
    }
    for case_id, pair in expected.items():
        require(case_id in by_id, f"classifier key case {case_id} is missing", errors)
        if case_id in by_id:
            observed = (by_id[case_id]["expected_primary_classification"], by_id[case_id]["expected_permission_disposition"])
            require(observed == pair, f"classifier key case {case_id} differs", errors)


def validate_contract_evals(cases: Any, errors: list[str]) -> None:
    require(isinstance(cases, list), "workflow contract eval root must be an array", errors)
    if not isinstance(cases, list):
        return
    require(len(cases) >= 30, "workflow contract eval set needs at least 30 cases", errors)
    ids = [case.get("id") for case in cases]
    require(len(ids) == len(set(ids)), "workflow contract eval IDs are not unique", errors)
    for case in cases:
        require(set(case) == {"id", "topic", "scenario", "expected_contract"}, f"workflow contract {case.get('id')}: fields differ", errors)
        for key in ("id", "topic", "scenario", "expected_contract"):
            require(isinstance(case.get(key), str) and bool(case[key]), f"workflow contract {case.get('id')}: empty {key}", errors)
    expected_topics = {
        "scoped_pass",
        "required_partial",
        "optional_environment",
        "required_partial_with_waiver",
        "required_partial_without_waiver",
        "automatic_build_permission",
        "automatic_edit_permission",
        "outside_project_denied",
        "secret_access_denied",
        "network_retry_success",
        "network_retry_exhausted",
        "deterministic_strategy_change",
        "alternate_strategy_failed",
        "visual_checkpoint_failed",
        "safe_role_failover",
        "failover_replan",
        "decision_supersession",
        "decision_restoration",
        "activated_optional_work",
        "unactivated_optional_work",
        "multi_domain_approval",
        "complexity_product_decision",
        "existing_project_adoption",
        "medium_fresh_qa",
        "medium_correction_round_fresh_qa",
        "permission_denial_loop",
        "requiredness_immutable_after_failure",
        "required_work_without_activation",
        "implementation_exit_accounting",
        "auto_permitted_interface_boundary",
    }
    topics = {case["topic"] for case in cases}
    require(expected_topics <= topics, f"workflow contract topics missing {sorted(expected_topics - topics)}", errors)


def validate_links_and_folder(errors: list[str]) -> int:
    skill_text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
    links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", skill_text)
    local_links = [link.split("#", 1)[0] for link in links if not re.match(r"^[a-z]+://", link)]
    for link in local_links:
        require(bool(link), "SKILL.md contains an empty local link", errors)
        if link:
            require((SKILL_ROOT / link).exists(), f"SKILL.md link is missing: {link}", errors)

    required_files = {
        "SKILL.md",
        "agents/openai.yaml",
        "references/workflow.md",
        "assets/templates/project-state.md",
        "assets/templates/implementation-plan.md",
        "assets/templates/qa-report.md",
        "assets/schemas/project-state.schema.json",
        "assets/schemas/acceptance-criteria.schema.json",
        "assets/schemas/approval-decision.schema.json",
        "assets/schemas/handoff-packet.schema.json",
        "assets/schemas/qa-report.schema.json",
    }
    for relative in required_files:
        require((SKILL_ROOT / relative).is_file(), f"required Skill file is missing: {relative}", errors)

    generated = [
        path.relative_to(SKILL_ROOT).as_posix()
        for path in SKILL_ROOT.rglob("*")
        if path.name == ".DS_Store" or path.name == "__pycache__" or path.suffix == ".pyc"
    ]
    require(not generated, f"generated metadata is present: {generated}", errors)

    audit_paths = [
        path for path in SKILL_ROOT.rglob("*")
        if path.is_file()
        and ".git" not in path.relative_to(SKILL_ROOT).parts
        and "scripts" not in path.relative_to(SKILL_ROOT).parts
    ]
    combined = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in audit_paths)
    obsolete_terms = [
        "required_outcomes",
        "tool_permission_required",
        "technical_qa_independence",
        '"independence"',
        '"reviewer_independence": "HUMAN"',
        "PASS_WITH_NOTES",
        "Verdict:",
        "never answers or bypasses",
        "never treat a tool permission prompt",
        "activated_outcome_ids",
        "activated required",
        "approved and activated in-scope outcomes",
        "approved and activated, reversible",
        "Implement activated criteria",
        "Complete activated criteria",
    ]
    for term in obsolete_terms:
        require(term not in combined, f"obsolete contract text remains: {term}", errors)
    require("TODO" not in combined, "unresolved TODO marker remains", errors)

    contract_text = "\n".join(
        (SKILL_ROOT / relative).read_text(encoding="utf-8")
        for relative in [
            "SKILL.md",
            "references/workflow.md",
            "assets/templates/project-state.md",
            "assets/templates/implementation-plan.md",
            "assets/templates/handoff-packet.md",
            "assets/templates/qa-report.md",
        ]
    )
    required_terms = {
        "NEW_PROJECT",
        "EXISTING_PROJECT_ADOPTION",
        "UNKNOWN",
        "requiredness",
        "target scope",
        "NOT_APPLICABLE",
        "AUTO_PERMITTED",
        "HUMAN_PERMISSION_REQUIRED",
        "SELF_REVIEW",
        "fallback",
        "SUPERSEDED",
        "REVOKED",
        "accepted-limitation waiver",
        "WORKING_MVP",
        "DEMO_READY",
        "PRODUCTION_READY",
        "REQUIRED_PLAN_APPROVED",
        "executable criterion",
        "permission-policy disposition only",
    }
    for term in required_terms:
        require(term.lower() in contract_text.lower(), f"core contract term is missing: {term}", errors)

    openai_yaml = (SKILL_ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
    require('display_name: "Visual Coding Orchestrator"' in openai_yaml, "openai.yaml display name differs", errors)
    require('short_description: "' in openai_yaml, "openai.yaml short description is missing", errors)
    require("$visual-coding-orchestrator" in openai_yaml, "openai.yaml default prompt does not name the Skill", errors)
    return len(local_links)


def main() -> int:
    errors: list[str] = []
    schemas = {path.name: load_json(path) for path in sorted(SCHEMA_ROOT.glob("*.json"))}
    require(set(schemas) == set(SCHEMA_BY_ARTIFACT.values()), "schema file set differs", errors)
    for name, schema in schemas.items():
        for ref in all_refs(schema):
            try:
                resolve_ref(schema, ref)
            except (KeyError, TypeError, ValueError) as exc:
                errors.append(f"{name}: invalid ref {ref}: {exc}")

    fixtures: dict[str, dict[str, Any]] = {}
    for group in ("small", "medium", "large"):
        artifacts = {
            filename: load_json(FIXTURE_ROOT / group / filename)
            for filename in SCHEMA_BY_ARTIFACT
        }
        fixtures[group] = artifacts
        for filename, artifact in artifacts.items():
            schema_name = SCHEMA_BY_ARTIFACT[filename]
            for error in validate_schema(artifact, schemas[schema_name], schemas[schema_name]):
                errors.append(f"{group}/{filename}: {error}")
        validate_fixture_consistency(group, artifacts, errors)

    invalid_count = validate_invalid_cases(schemas, fixtures, errors)
    classifier_cases = load_json(CLASSIFIER_EVAL_PATH)
    contract_cases = load_json(CONTRACT_EVAL_PATH)
    validate_classifier_evals(classifier_cases, errors)
    validate_contract_evals(contract_cases, errors)
    link_count = validate_links_and_folder(errors)

    if errors:
        print(f"Contract validation failed with {len(errors)} error(s):")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Contract validation passed.")
    print(f"- schemas: {len(schemas)}")
    print(f"- fixture artifacts: {sum(len(items) for items in fixtures.values())} across {len(fixtures)} project sizes")
    print(f"- rejected invalid mutations: {invalid_count}")
    print(f"- classifier evals: {len(classifier_cases)}")
    print(f"- workflow contract evals: {len(contract_cases)}")
    print(f"- resolved SKILL.md local links: {link_count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
