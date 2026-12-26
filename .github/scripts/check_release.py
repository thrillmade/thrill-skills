#!/usr/bin/env python3
"""Would releasing commit R drop anything that is on main?

    python3 .github/scripts/check_release.py <R>

R is the commit being released: in CI, the pull request's head. A promotion
takes main in with `git merge -s ours`, which drops everything main has and dev
does not, without a word. A commit's DEV POINT is the first commit on its
first-parent line that is also on dev's first-parent line.

1. R is a promotion when its first-parent line reaches dev before main,
   whatever its branch is called. A commit on both lines counts as dev. A line
   that reaches main first (a Dependabot security update) is merged, not
   promoted: it passes, unless it brings a commit from dev's own line that main
   does not have. Such a merge can drop main's changes, so it fails: cut the
   promotion from dev.
2. A promotion carries nothing of its own: R differs from its dev point only in
   docs/skill-versions.json.
3. Take the newest merged pull request into main that was a promotion by rule 1,
   and its dev point. R's dev point must be that commit, or come after it on the
   same first-parent line. Every other file that differs between that dev point and
   main must already be in R's dev point:
   a. the same there, or deleted in both;
   b. a regular file with the same mode, where a 3-way merge of the old dev
      point's, R's dev point's, and main's copies gives R's copy unchanged; or
   c. a commit on dev between the two dev points says `Takes main <full id>`
      for each commit on main since that promotion that touched the file (the
      promotion's own commit included, if it differs there from its dev point).

Exits 0 only when that holds. Anything it cannot find out is a failure. Needs
git, gh, and a full clone whose `origin` is this repository.

Known limits. Each needs an unusual step, and the pull request's own list of
changes still shows what it removes.

- A `Takes main <id>` line covers every file in that commit. It still counts
  after its commit is reverted on dev, or when it comes from a side branch merged
  with `-s ours`.
- A line that main removed and dev had moved counts as already inside.
- A branch cut from main with dev's files copied over it isn't a promotion by
  rule 1, so it isn't checked as one.
"""

from __future__ import annotations

import functools
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

INDEX = b"docs/skill-versions.json"
REGULAR = (b"100644", b"100755")


class CannotPass(Exception):
    pass


def git(*args: str, why: str = "") -> bytes:
    try:
        got = subprocess.run(["git", "--no-replace-objects", *args], capture_output=True)
    except OSError as error:
        raise CannotPass(f"cannot run git: {error}") from None
    if got.returncode != 0:
        said = got.stderr.decode("utf-8", "replace").strip()
        raise CannotPass(why or f"`git {args[0]}` failed: {said}")
    return got.stdout


def commit_id(name: str, why: str) -> str:
    return git(
        "rev-parse", "--verify", "--quiet", "--end-of-options", f"{name}^{{commit}}", why=why
    ).decode().strip()


def fetch(branch: str) -> str:
    """The branch as origin has it now. A stale local copy would pass."""
    git("fetch", "--quiet", "--no-tags", "origin", f"refs/heads/{branch}",
        why=f"could not fetch {branch} from origin.")
    return commit_id("FETCH_HEAD", f"fetched {branch} but cannot read its commit.")


def first_parents(rev: str) -> list[str]:
    return git("rev-list", "--first-parent", rev).decode().split()


def dev_point(rev: str, dev_line: set[str], main_line: set[str]) -> str | None:
    """None when `rev` reaches main first."""
    for commit in first_parents(rev):
        if commit in dev_line:
            return commit
        if commit in main_line:
            return None
    raise CannotPass(f"{rev} reaches neither dev nor main.")


@functools.cache
def tree(rev: str) -> dict[bytes, tuple[bytes, str]]:
    """Every file at `rev`, as path: (mode, object). Read whole, so no file name
    is ever handed back to git (macOS recomposes them), and a submodule counts
    whatever its `ignore` setting says.
    """
    files = {}
    for record in git("ls-tree", "-r", "-z", "--full-tree", rev).split(b"\0"):
        if record:
            meta, path = record.split(b"\t", 1)
            mode, _, oid = meta.split()
            files[path] = (mode, oid.decode())
    return files


def differing(old: str, new: str) -> list[bytes]:
    a, b = tree(old), tree(new)
    return sorted(p for p in a.keys() | b.keys() if a.get(p) != b.get(p))


def already_merged(base, ours, theirs) -> bool:
    """Is main's change (base to theirs) already inside dev's copy (ours)?"""
    if not all(e and e[0] in REGULAR for e in (base, ours, theirs)) or ours[0] != theirs[0]:
        return False
    with tempfile.TemporaryDirectory() as tmp:
        names = []
        for name, (_, oid) in (("ours", ours), ("base", base), ("theirs", theirs)):
            path = Path(tmp) / name
            path.write_bytes(git("cat-file", "blob", oid))
            names.append(str(path))
        got = subprocess.run(["git", "merge-file", "-p", "--quiet", *names], capture_output=True)
        # A conflict, or a file it will not merge (binary), is a non-zero exit.
        return got.returncode == 0 and got.stdout == Path(names[0]).read_bytes()


def last_promotion(dev_line: set[str], main_line: set[str]) -> tuple[int, str, str]:
    """(pull request number, its dev point, its commit on main)."""
    try:
        got = subprocess.run(
            ["gh", "pr", "list", "--state", "merged", "--base", "main", "--limit", "1000",
             "--json", "number,headRefOid,mergedAt,mergeCommit"],
            capture_output=True,
        )
        if got.returncode != 0:
            raise CannotPass("could not list the merged pull requests into main.")
        merged = sorted(json.loads(got.stdout), key=lambda pr: pr["mergedAt"], reverse=True)
        for pr in merged:
            number, head = pr["number"], pr["headRefOid"]
            try:
                commit_id(head, "")
            except CannotPass:
                # Squashed and deleted: GitHub keeps it under the pull request.
                git("fetch", "--quiet", "--no-tags", "origin", f"refs/pull/{number}/head",
                    why=f"could not fetch the commits of pull request #{number}.")
                commit_id(head, f"commit {head}, the head of pull request #{number}, is missing.")
            point = dev_point(head, dev_line, main_line)
            if point:
                return number, point, pr["mergeCommit"]["oid"]
    except OSError as error:
        raise CannotPass(f"cannot run gh: {error}") from None
    except (ValueError, KeyError, TypeError):
        raise CannotPass("could not read the pull request list.") from None
    raise CannotPass("found no merged promotion into main to compare with.")


def show(path: bytes) -> str:
    text = path.decode("utf-8", "backslashreplace")
    return text if text.isprintable() else repr(text)


def check(release: str) -> str:
    """The message for a pass. Raises CannotPass otherwise."""
    if git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise CannotPass("this clone is shallow, so history cannot be read.")
    main, dev = fetch("main"), fetch("dev")
    release = commit_id(release, f"cannot find the commit being released: {release}")
    main_order = first_parents(main)
    main_line, dev_line = set(main_order), set(first_parents(dev))

    point = dev_point(release, dev_line, main_line)
    if point is None:
        if dev_line.intersection(git("rev-list", release, f"^{main}").decode().split()):
            raise CannotPass(
                f"{release} comes from main but brings commits from dev, so merging it "
                "could drop what main has. Cut the promotion from dev instead."
            )
        return f"{release} comes from main and brings nothing from dev."

    own = [p for p in differing(point, release) if p != INDEX]
    if own:
        print(f"Files {release} changes on its own, since its dev point {point}:")
        print("\n".join(show(p) for p in own))
        raise CannotPass(
            "a promotion carries nothing of its own. Bring the change to dev, "
            "then cut the branch again."
        )

    number, old, merge = last_promotion(dev_line, main_line)
    if merge not in main_line:
        raise CannotPass(f"#{number} was merged as {merge}, which is not on main.")
    if old not in first_parents(point):
        # An older tree can equal what main has and still lack what was shipped.
        raise CannotPass(
            f"this branch is cut from dev at {point}, which does not come after {old}, "
            f"the dev commit #{number} promoted. Cut the branch from a dev commit at or "
            "after that one."
        )
    since = main_order[: main_order.index(merge) + 1]  # newest first, merge last

    taken = set(re.findall(
        r"^Takes main ([0-9a-f]{40})[ \t\r]*$",
        git("log", "--format=%B%x00", point, f"^{old}", f"^{main}").decode("utf-8", "replace"),
        re.MULTILINE,
    ))

    passed, failed = [], []
    for path in differing(old, main):
        if path == INDEX:
            continue
        base, ours, theirs = (tree(rev).get(path) for rev in (old, point, main))
        status = "A" if base is None else "D" if theirs is None else "M"
        line = f"{status}\t{show(path)}"
        if ours == theirs:
            passed.append(f"{line}\t(the same on dev)")
            continue
        if already_merged(base, ours, theirs):
            passed.append(f"{line}\t(main's change is inside dev's copy)")
            continue
        touched = [
            c for i, c in enumerate(since[:-1])
            if tree(c).get(path) != tree(main_order[i + 1]).get(path)
        ]
        if tree(merge).get(path) != base:
            touched.append(merge)
        if touched and taken.issuperset(touched):
            passed.append(f"{line}\t(taken by name)")
        else:
            failed.append(f"{line}\n\ttouched on main by: {' '.join(touched)}")

    if failed:
        print(f"Files on main that dev at {point} has not taken, since #{number} "
              "(A = added, D = deleted, M = changed):")
        print("\n".join(failed))
        raise CannotPass(
            "a promotion would drop these. Either bring the change to dev, or, if dev "
            "has it in another form, put a line `Takes main <full commit id>` for each "
            "commit listed in the message of a commit on dev (a squash takes it from "
            "the pull request's description). Then cut the branch again."
        )
    if passed:
        print(f"Differences between #{number}'s dev point {old} and main, all on dev:")
        print("\n".join(passed))
    return (f"promoting dev at {point}: nothing on main at {main} would be dropped "
            f"(last promotion: #{number}).")


def main(argv: list[str]) -> int:
    try:
        if len(argv) != 1 or not argv[0]:
            raise CannotPass("usage: check_release.py <the commit being released>")
        print(f"OK: {check(argv[0])}")
    except CannotPass as error:
        print(f"::error::check_release: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
