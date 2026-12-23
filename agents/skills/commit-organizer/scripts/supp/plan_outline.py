"""Render a commit plan in the standard outline shown to the user."""

APPROVAL = "**Reply `Y` to approve and create these commits, or tell me what to change.**"


def cell(text):
    return " ".join(text.split()).replace("|", "\\|")


def code_list(paths):
    return ", ".join(f"`{path}`" for path in paths)


def automatic_notes(plan):
    shared = {}
    for number, commit in enumerate(plan["commits"], 1):
        for path in commit["partial"]:
            shared.setdefault(path, []).append(str(number))
    for path, numbers in shared.items():
        if len(numbers) > 1:
            yield f"`{path}` is split across commits {', '.join(numbers)}."
        else:
            yield f"Only part of `{path}` goes into commit {numbers[0]}."
    for label, message in (("excluded", "Left out"), ("review", "Needs your review and is left out"),
                           ("allow_large", "Large files included")):
        if plan[label]:
            yield f"{message}: {code_list(plan[label])}."
    for number, commit in enumerate(plan["commits"], 1):
        if commit["near_limit"]:
            yield f"Commit {number} is close to the 2 GiB limit."
    if plan["incremental_push"]:
        yield "Together these commits reach 2 GiB, so push them in small batches."
    if plan["branch"] in (None, "(detached)"):
        yield "This checkout is not on a branch."


def describe_issue(issue):
    details = []
    for key, value in issue.items():
        if key == "message":
            continue
        values = value if isinstance(value, list) else [value]
        details.append(f"{key}: " + ", ".join(f"`{item}`" for item in values))
    return issue["message"] + (f" ({'; '.join(details)})" if details else "")


def render_outline(plan):
    sections = ["## Commits"]
    if plan["commits"]:
        rows = ["| # | Commit message | Files | What's in it |", "| --- | --- | --- | --- |"]
        for number, commit in enumerate(plan["commits"], 1):
            summary = commit.get("summary") or code_list(commit["paths"])
            rows.append(f"| {number} | {cell(commit['message'])} | {len(commit['stage_paths'])} | {cell(summary)} |")
        sections.append("\n".join(rows))
    else:
        sections.append("No commits to create.")
    notes = [*automatic_notes(plan), *plan["notes"]]
    sections += ["## Keep in mind", "\n".join(f"- {note}" for note in notes) if notes else "Nothing to flag."]
    if plan["issues"]:
        sections += ["## Fix before approval",
                     "\n".join(f"- {describe_issue(issue)}" for issue in plan["issues"])]
    elif plan["commits"]:
        sections.append(APPROVAL)
    return "\n\n".join(sections)
