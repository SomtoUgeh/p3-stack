#!/usr/bin/env python3
"""Build a self-contained product progress page from checked project records."""

import argparse
import json
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from string import Template
from tempfile import NamedTemporaryFile

JOBS = {"planned", "active", "merged", "returned", "blocked", "accepted"}
CHECKS = {"open", "needs-you", "blocked", "stale", "verified"}
LABEL = {
    "active": "In progress",
    "merged": "Merged, check due",
    "needs-you": "Needs you",
    "stale": "Recheck due",
}
PAGE = Path(__file__).resolve().parents[1] / "assets" / "page.html"


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate field {key}")
        result[key] = value
    return result


def require(row, *fields):
    for key in fields:
        if not isinstance(row, dict) or not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError(f"expected nonempty text for {key}")


def instant(value):
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        raise ValueError("include the time zone")
    return dt.astimezone(timezone.utc)


def stamp(value):
    return instant(value).strftime("%d %b %Y, %H:%M UTC")


def validate(row, states, reading):
    require(row, "title", "state")
    if row["state"] not in states:
        raise ValueError(f"unknown state for {row.get('id', 'walk')}")
    if row["state"] in {"accepted", "verified"}:
        require(row, "proof", "checked_at")
        if instant(row["checked_at"]) > reading:
            raise ValueError("verdict is newer than the snapshot")
    else:
        require(row, "owner", "next")


def load(path):
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    require(data, "project", "purpose", "as_of")
    reading = instant(data["as_of"])
    if not isinstance(data.get("promises"), list) or not data["promises"]:
        raise ValueError("expected at least one agreed promise")
    if not isinstance(data.get("jobs"), list) or not isinstance(data.get("walk"), dict):
        raise ValueError("expected a jobs list and final walk")

    ids = set()
    for row in data["promises"] + data["jobs"]:
        require(row, "id")
        if row["id"] in ids or row["id"].strip() != row["id"]:
            raise ValueError(f"duplicate or padded ID {row['id']}")
        ids.add(row["id"])

    validate(data["walk"], CHECKS, reading)
    for promise in data["promises"]:
        validate(promise, CHECKS, reading)
        require(promise, "goal")
        if "target" in promise or "now" in promise:
            require(promise, "target")
            if "now" in promise or promise["state"] == "verified":
                require(promise, "now")
        if "measured_at" in promise:
            require(promise, "now", "measured_at")
            measured = instant(promise["measured_at"])
            if measured > reading:
                raise ValueError("measurement is newer than the snapshot")
            if promise["state"] == "verified" and measured > instant(promise["checked_at"]):
                raise ValueError("measurement is newer than the verdict")
    promises = {p["id"] for p in data["promises"]}
    for job in data["jobs"]:
        validate(job, JOBS, reading)
        links = job.get("promises")
        if (
            not isinstance(links, list) or not links
            or any(not isinstance(p, str) or p not in promises for p in links)
            or len(set(links)) != len(links)
        ):
            raise ValueError(f"check promise IDs for {job['id']}")
    return data


def label(row):
    state = row["state"]
    return LABEL.get(state, state.capitalize())


def rows(snapshot, group):
    if group == "walk":
        return {"walk": snapshot["walk"]}
    return {row["id"]: row for row in snapshot[group]}


def changes(data, previous):
    if previous is None:
        return ""
    if data["project"] != previous["project"] or instant(data["as_of"]) < instant(previous["as_of"]):
        raise ValueError("expected the same project and a current snapshot")

    items = [] if data["purpose"] == previous["purpose"] else ["<li>Product goal changed</li>"]
    for group in ("promises", "jobs", "walk"):
        old, new = rows(previous, group), rows(data, group)
        if old.keys() - new.keys():
            raise ValueError(f"missing {group} from the previous snapshot")
        for key, row in new.items():
            prior = old.get(key)
            if prior == row:
                continue
            if prior is None:
                change = "Added"
            elif (
                row["state"] == "verified" and prior.get("target") != row.get("target")
                and row["proof"] == prior.get("proof")
            ):
                raise ValueError(f"target changed for {key}, recheck or mark stale")
            elif prior["state"] != row["state"]:
                change = f"{label(prior)} → {label(row)}"
            elif prior.get("target") != row.get("target"):
                change = "Target changed"
            elif prior.get("now") != row.get("now") or prior.get("measured_at") != row.get("measured_at"):
                change = "Reading changed"
            else:
                change = "Updated"
            items.append(f'<li>{escape(row["title"])} <b>{change}</b></li>')
    if not items:
        return '<p class="quiet">No changes since the previous update.</p>'
    return f'<section><h2>Since {stamp(previous["as_of"])}</h2><ul>{"".join(items)}</ul></section>'


def meter(rows, success, name):
    if not rows:
        return f'<div><h2>{name}</h2><p>No jobs planned</p></div>'
    count = sum(row["state"] == success for row in rows)
    return (f'<div><h2>{name}</h2><p><strong>{count}</strong> of {len(rows)}</p>'
            f'<progress aria-label="{name}" max="{len(rows)}" value="{count}"></progress></div>')


def badge(row):
    return f'<span class="badge {row["state"]}">{label(row)}</span>'


def note(row):
    if row["state"] in {"accepted", "verified"}:
        return "Checked " + stamp(row["checked_at"])
    return f'{escape(row["owner"])} · {escape(row["next"])}'


def detail(promise, jobs):
    linked = [job for job in jobs if promise["id"] in job["promises"]]
    tasks = "".join(
        f'<li>{escape(j["id"])} · {escape(j["title"])} {badge(j)}<small>{note(j)}</small></li>'
        for j in linked
    )
    reading = ""
    if "target" in promise:
        now = "Not measured"
        if "now" in promise:
            date = stamp(promise["measured_at"]) if "measured_at" in promise else "Date unknown"
            now = f'Now <b>{escape(promise["now"])}</b> · {date}'
        reading = f'<small>{now} · Target {escape(promise["target"])}</small>'
    task_list = f"<ul>{tasks}</ul>" if tasks else ""
    return (
        f'<details><summary><span><small>{escape(promise["goal"])} · {escape(promise["id"])}</small>'
        f'{escape(promise["title"])}{reading}</span>{badge(promise)}</summary>'
        f'<p>{note(promise)}</p>{task_list}</details>'
    )


def render(data, previous):
    walk = data["walk"]
    promises, jobs = data["promises"], data["jobs"]
    actions = [escape(row["next"]) for row in [*promises, walk] if row["state"] == "needs-you"]
    attention = ""
    if actions:
        attention = "<aside><h2>Needs you</h2>" + "".join(f"<p>{a}</p>" for a in dict.fromkeys(actions)) + "</aside>"
    return Template(PAGE.read_text(encoding="utf-8")).substitute(
        project=escape(data["project"]), purpose=escape(data["purpose"]), updated=stamp(data["as_of"]),
        jobs=meter(jobs, "accepted", "Changes accepted"),
        promises=meter(promises, "verified", "Promises verified"),
        changes=changes(data, previous), attention=attention,
        details="".join(detail(p, jobs) for p in promises),
        walk_title=escape(walk["title"]), walk_state=badge(walk), walk_note=note(walk),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    try:
        sources = [args.snapshot, PAGE]
        if args.previous:
            sources.append(args.previous)
        if args.output.suffix != ".html" or any(args.output.resolve() == p.resolve() for p in sources):
            raise ValueError("choose a separate .html output file")
        page = render(load(args.snapshot), load(args.previous) if args.previous else None)
        temp = NamedTemporaryFile(mode="w", encoding="utf-8", dir=args.output.parent, delete=False)
        path = Path(temp.name)
        try:
            with temp:
                temp.write(page)
            path.replace(args.output)
        finally:
            path.unlink(missing_ok=True)
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
