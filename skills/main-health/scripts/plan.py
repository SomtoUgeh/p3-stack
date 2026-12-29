"""Preview GitHub event selection offline. No credentials or service access."""

import argparse
import json
import re
from pathlib import Path

TRIGGERS = ["push", "schedule", "workflow_dispatch"]


def validate(profile):
    fields = {"repository", "branch", "workflows", "status", "releaseMerge", "progress"}
    if not isinstance(profile, dict) or profile.keys() - fields:
        raise ValueError("use only the fields in the sample profile")
    for field in ("repository", "branch", "status", "releaseMerge"):
        if field in ("status", "releaseMerge") and field not in profile:
            continue
        value = profile.get(field)
        if not isinstance(value, str) or not value.strip() or not value.isprintable():
            raise ValueError(f"expected a nonempty {field}")
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", profile["repository"], re.ASCII):
        raise ValueError("expected repository in owner/name form")
    branch = profile["branch"]
    if (branch.startswith("-") or ".." in branch or "@{" in branch or branch == "@"
            or any(c in branch for c in " ~^:?*[\\")
            or any(not part or part.startswith(".") or part.endswith((".", ".lock"))
                   for part in branch.split("/"))):
        raise ValueError("expected a branch name")
    files = profile.get("workflows")
    if not isinstance(files, (dict, list)) or not files or not all(
        isinstance(name, str) and re.fullmatch(r"[\w.-]+\.ya?ml", name) for name in files
    ):
        raise ValueError("expected workflow filenames ending in .yml or .yaml")
    if len(files) != len(set(files)):
        raise ValueError("duplicate workflow")
    if isinstance(files, dict):
        for triggers in files.values():
            if (not isinstance(triggers, list) or not triggers
                    or any(event not in TRIGGERS for event in triggers)
                    or len(triggers) != len(set(triggers))):
                raise ValueError("give each workflow distinct supported triggers")
    if "releaseMerge" in profile and profile["releaseMerge"] not in files:
        raise ValueError("releaseMerge must name a monitored workflow")
    if not isinstance(profile.get("progress", False), bool):
        raise ValueError("progress must be true or false")


def propose(profile):
    validate(profile)
    branch = profile["branch"]
    common = {"body.repository.full_name": profile["repository"]}
    workflow = {
        **common,
        "headers.x-github-event": "workflow_run",
        "body.action": "completed",
        "body.workflow_run.head_branch": branch,
    }
    files = profile["workflows"]
    groups = {"workflow-failure": (files, TRIGGERS)}
    if isinstance(files, dict):
        groups = {f"workflow-failure:{name}": ([name], events) for name, events in files.items()}
    routes = {
        key: {
            **workflow,
            "body.workflow_run.event": triggers,
            "body.workflow_run.path": [f".github/workflows/{file}" for file in paths],
            "body.workflow_run.conclusion": ["failure", "timed_out", "startup_failure"],
        }
        for key, (paths, triggers) in groups.items()
    }
    if "status" in profile:
        routes["status-failure"] = {
            **common,
            "headers.x-github-event": "status",
            "body.branches.[].name": branch,
            "body.context": profile["status"],
            "body.state": ["error", "failure"],
        }
    if "releaseMerge" in profile:
        release = profile["releaseMerge"]
        routes["release-check"] = {
            **workflow,
            "body.workflow_run.event": files[release] if isinstance(files, dict) else ["schedule", "workflow_dispatch"],
            "body.workflow_run.path": ".github/workflows/" + release,
            "body.workflow_run.conclusion": "success",
        }
    periodic = {"reconcile": "coordinator"}
    if profile.get("progress"):
        periodic["refresh"] = "publisher"
    return {
        "mode": "observe only",
        "webhookOwner": "main-health",
        "replayKey": "headers.x-github-delivery",
        "filters": {
            name: [{"path": key, "op": "in" if isinstance(value, list) else "equals", "value": value}
                   for key, value in conditions.items()]
            for name, conditions in routes.items()
        },
        "periodicChecks": periodic,
    }


def values(event, path):
    items = [event]
    for part in path.split("."):
        if part == "[]":
            items = [entry for group in items if isinstance(group, list) for entry in group]
        else:
            items = [obj[part] for obj in items if isinstance(obj, dict) and part in obj]
    return items


def matches(event, condition):
    allowed = condition["value"] if condition["op"] == "in" else [condition["value"]]
    return any(value in allowed for value in values(event, condition["path"]))


def replay(plan, events):
    if not isinstance(events, list) or not events:
        raise ValueError("expected an array of sample deliveries")
    seen = set()
    decisions = []
    for event in events:
        ids = values(event, plan["replayKey"])
        if (not ids or not isinstance(ids[0], str) or not ids[0].strip()
                or not isinstance(event.get("body"), dict)
                or not isinstance(event["headers"].get("x-github-event"), str)):
            raise ValueError("each delivery needs an event header, delivery ID and body")
        if ids[0] in seen:
            decisions.append("duplicate")
            continue
        seen.add(ids[0])
        match = next((name for name, filters in plan["filters"].items()
                      if all(matches(event, rule) for rule in filters)), "ignore")
        decisions.append(match.partition(":")[0])
    return decisions


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def read(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError("cannot read JSON input") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("--events", type=Path, help="synthetic deliveries in JSON")
    args = parser.parse_args()
    try:
        plan = propose(read(args.profile))
        if args.events:
            plan["replay"] = replay(plan, read(args.events))
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(plan, indent=2))


if __name__ == "__main__":
    main()
