"""The release check -- `.github/scripts/check_release.py`.

Run for real against a throwaway repository and its origin, with only `gh`
faked. What matters is that it never passes when a release would drop something
main has, or when it could not compare.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unicodedata
from pathlib import Path

import pytest
import yaml

from conftest import SCRIPTS

SCRIPT = SCRIPTS / "check_release.py"
WORKFLOW = SCRIPTS.parent / "workflows" / "validate-skills.yml"
INDEX = "docs/skill-versions.json"
LINES = "1\n2\n3\n4\n5\n6\n7\n8\n9\n"


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
         "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null",
         "-c", "core.precomposeunicode=false", *args],
        cwd=cwd, capture_output=True, text=True, check=True,
    ).stdout.strip()


class Release:
    """An origin with a dev, and a main holding one squash-merged promotion."""

    def __init__(self, base: Path) -> None:
        self.base = base
        self.origin = base / "origin.git"
        self.work = base / "work"
        git(base, "init", "-q", "--bare", "-b", "main", str(self.origin))
        git(base, "clone", "-q", str(self.origin), str(self.work))
        git(self.work, "checkout", "-q", "-b", "main")
        self.commit("a.txt", LINES)
        git(self.work, "push", "-q", "origin", "main", "main:dev")
        git(self.work, "branch", "-q", "dev")
        self.prs: list[dict] = []
        self.promote(1, "promote/first", "b.txt", "2026-01-01T00:00:00Z")

    def commit(self, name: str, text: str | None, message: str | None = None) -> str:
        if text is None:
            git(self.work, "rm", "-q", name)
        else:
            path = self.work / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            git(self.work, "add", name)
        git(self.work, "commit", "-q", "-m", message or name)
        return git(self.work, "rev-parse", "HEAD")

    def on_dev(self, name: str, text: str | None, message: str | None = None) -> str:
        git(self.work, "checkout", "-q", "dev")
        sha = self.commit(name, text, message)
        git(self.work, "push", "-q", "origin", "dev")
        git(self.work, "checkout", "-q", "main")
        return sha

    def straight_to_main(self, name: str, text: str | None) -> str:
        sha = self.commit(name, text)
        git(self.work, "push", "-q", "origin", "main")
        return sha

    def cut(self, branch: str, strategy: str = "ours") -> None:
        """A promotion branch: from dev's tip, with main merged in."""
        git(self.work, "checkout", "-q", "-B", branch, "dev")
        git(self.work, "merge", "-q", "--no-edit", "-s", strategy, "main")

    def candidate(self, strategy: str = "ours", fix: str | None = None) -> str:
        """The head of the next promotion, pushed and not merged."""
        self.cut("promote/next", strategy)
        head = self.commit(INDEX, "next\n")
        if fix:
            head = self.commit(fix, "fix\n")
        git(self.work, "push", "-q", "-f", "origin", "promote/next")
        git(self.work, "checkout", "-q", "main")
        return head

    def squash(self, number: int, branch: str, head: str, merged: str) -> str:
        """Merge a pull request into main; its head stays only in
        refs/pull/N/head, as after a deleted branch.
        """
        git(self.work, "push", "-q", "origin", f"{head}:refs/pull/{number}/head")
        git(self.work, "checkout", "-q", "main")
        git(self.work, "merge", "-q", "--squash", head)
        git(self.work, "commit", "-q", "-m", f"#{number}")
        git(self.work, "push", "-q", "origin", "main")
        sha = git(self.work, "rev-parse", "HEAD")
        self.prs.append({"number": number, "headRefName": branch, "headRefOid": head,
                         "mergedAt": merged, "mergeCommit": {"oid": sha}})
        return sha

    def promote(self, number: int, branch: str, name: str, merged: str,
                text: str | None = None, own: str | None = None) -> str:
        self.on_dev(name, text or f"{name}\n")
        self.cut("topic")
        head = self.commit(INDEX, f"{number}\n")
        if own:
            head = self.commit(own, "only here\n")
        return self.squash(number, branch, head, merged)

    def from_main(self, branch: str, name: str) -> str:
        """The head of a branch cut from main, as Dependabot's are."""
        git(self.work, "checkout", "-q", "-B", branch, "main")
        head = self.commit(name, f"{name}\n")
        git(self.work, "checkout", "-q", "main")
        return head

    def gitlink(self, sha: str) -> None:
        (self.work / "sub").mkdir(exist_ok=True)
        git(self.work, "update-index", "--add", "--cacheinfo", f"160000,{sha},sub")

    def check(self, head: str | None = None, gh: str | None = None,
              cwd: Path | None = None) -> subprocess.CompletedProcess:
        head = head if head is not None else self.candidate()
        bin_dir = self.base / "bin"
        bin_dir.mkdir(exist_ok=True)
        listing = self.base / "prs.json"
        listing.write_text(json.dumps(self.prs), encoding="utf-8")
        fake = bin_dir / "gh"
        fake.write_text("#!/bin/sh\n" + (gh or f"cat '{listing}'") + "\n", encoding="utf-8")
        fake.chmod(0o755)
        env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}
        return subprocess.run(
            [sys.executable, str(SCRIPT), head], cwd=cwd or self.work, env=env,
            capture_output=True, text=True,
        )


@pytest.fixture
def release(tmp_path: Path) -> Release:
    return Release(tmp_path)


def assert_passed(got: subprocess.CompletedProcess, *says: str) -> None:
    assert got.returncode == 0, got.stdout + got.stderr
    for text in says:
        assert text in got.stdout, got.stdout


def assert_failed(got: subprocess.CompletedProcess, *says: str) -> None:
    assert got.returncode != 0, got.stdout + got.stderr
    assert "OK:" not in got.stdout
    for text in says:
        assert text in got.stdout, got.stdout + got.stderr


DROPPED = "a promotion would drop these"
OWN = "carries nothing of its own"


# --- what passes and what fails at the simplest ------------------------------


def test_main_that_is_the_last_promotion_passes(release):
    assert_passed(release.check(), "last promotion: #1")


@pytest.mark.parametrize(
    "name, text, line",
    [
        ("only-on-main.txt", "security fix\n", "A\tonly-on-main.txt"),
        ("a.txt", "changed\n", "M\ta.txt"),
        ("a.txt", None, "D\ta.txt"),
    ],
)
def test_main_holding_something_dev_did_not_take_fails(release, name, text, line):
    sha = release.straight_to_main(name, text)
    assert_failed(release.check(), line, sha, DROPPED, "Takes main <full commit id>")


# --- rule 1: history says what a promotion is -------------------------------


def test_a_dependabot_branch_passes_while_main_holds_an_earlier_one(release):
    release.squash(2, "dependabot/one", release.from_main("dependabot/one", "one.txt"),
                   "2026-02-01T00:00:00Z")
    head = release.from_main("dependabot/two", "two.txt")
    assert_passed(release.check(head), "comes from main")


def test_a_pull_request_straight_to_main_cannot_vouch_for_itself(release):
    head = release.from_main("dependabot/bump", "bump.txt")
    release.squash(2, "dependabot/bump", head, "2026-02-01T00:00:00Z")
    assert_failed(release.check(), "A\tbump.txt", DROPPED)


def test_a_branch_from_main_named_promote_is_not_a_promotion(release):
    head = release.from_main("promote/not-really", "hotfix.txt")
    assert_passed(release.check(head), "comes from main")
    release.squash(2, "promote/not-really", head, "2026-02-01T00:00:00Z")
    assert_failed(release.check(), "A\thotfix.txt", "since #1")


@pytest.mark.parametrize("how", ["theirs", "clean"])
def test_a_branch_from_main_that_merges_dev_is_not_waved_through(release, how):
    if how == "theirs":  # the conflict is settled dev's way: main's line is lost
        release.straight_to_main("a.txt", LINES.replace("5", "X"))
        release.on_dev("a.txt", LINES.replace("5", "Y"))
    else:
        release.on_dev("c.txt", "c\n")
    git(release.work, "checkout", "-q", "-B", "x", "main")
    strategy = ["-X", "theirs"] if how == "theirs" else []
    git(release.work, "merge", "-q", "--no-edit", *strategy, "dev")
    head = git(release.work, "rev-parse", "HEAD")
    git(release.work, "checkout", "-q", "main")
    assert_failed(release.check(head), "brings", "Cut the promotion from dev")


def test_a_dependabot_branch_that_merged_main_again_passes(release):
    release.from_main("dependabot/x", "x.txt")
    release.straight_to_main("later.txt", "later\n")
    git(release.work, "checkout", "-q", "dependabot/x")
    git(release.work, "merge", "-q", "--no-edit", "main")
    head = git(release.work, "rev-parse", "HEAD")
    git(release.work, "checkout", "-q", "main")
    assert_passed(release.check(head), "comes from main")


def test_a_commit_that_reaches_neither_dev_nor_main_fails(release):
    head = git(release.work, "commit-tree", "-m", "orphan", "HEAD^{tree}")
    assert_failed(release.check(head), "reaches neither")


def test_the_last_promotion_is_the_last_merged_not_the_last_listed(release):
    release.promote(2, "anything/at-all", "c.txt", "2026-03-01T00:00:00Z")
    release.prs.reverse()
    assert_passed(release.check(), "last promotion: #2")


# --- rule 2: a promotion carries nothing of its own -------------------------


def test_a_fix_committed_only_on_the_promotion_branch_fails(release):
    assert_failed(release.check(release.candidate(fix="fix.txt")), "fix.txt", OWN)


def test_a_promotion_branch_that_merged_mains_files_proves_nothing(release):
    release.straight_to_main("bump.txt", "bump\n")
    head = release.candidate(strategy="recursive")
    assert_failed(release.check(head), "bump.txt", OWN)


# --- rule 3: nothing on main is dropped -------------------------------------


def test_a_change_dev_took_passes_and_is_listed(release):
    release.straight_to_main("bump.txt", "bump\n")
    release.on_dev("bump.txt", "bump\n")
    assert_passed(release.check(), "A\tbump.txt\t(the same on dev)")


def test_dev_taking_it_after_the_branch_was_cut_does_not_count(release):
    release.straight_to_main("bump.txt", "bump\n")
    head = release.candidate()
    release.on_dev("bump.txt", "bump\n")
    assert_failed(release.check(head), "A\tbump.txt", DROPPED)
    assert_passed(release.check())


def test_a_deletion_dev_took_passes(release):
    release.straight_to_main("a.txt", None)
    release.on_dev("a.txt", None)
    assert_passed(release.check(), "D\ta.txt")


def test_dev_may_take_it_by_merging_main(release):
    release.straight_to_main("bump.txt", "bump\n")
    git(release.work, "checkout", "-q", "dev")
    git(release.work, "merge", "-q", "--no-edit", "-X", "theirs", "main")
    git(release.work, "push", "-q", "origin", "dev")
    git(release.work, "checkout", "-q", "main")
    assert_passed(release.check(), "A\tbump.txt")


def test_taking_only_some_of_the_files_fails_and_names_the_rest(release):
    release.straight_to_main("one.txt", "1\n")
    release.straight_to_main("two words.txt", "2\n")
    release.on_dev("one.txt", "1\n")
    got = release.check()
    assert_failed(got, "A\ttwo words.txt")
    assert "A\tone.txt\n" not in got.stdout


def test_dev_edited_the_file_first_and_then_took_mains_change(release):
    main = LINES.replace("9", "nine")
    release.on_dev("a.txt", LINES.replace("1", "one"))
    release.straight_to_main("a.txt", main)
    assert_failed(release.check(), "M\ta.txt")
    release.on_dev("a.txt", main.replace("1", "one"))
    assert_passed(release.check(), "M\ta.txt\t(main's change is inside dev's copy)")


def test_dev_went_past_the_version_main_sets(release):
    """dev went X then Y; main then sets X. Dev once held it, but Y is not X."""
    release.on_dev("a.txt", LINES.replace("5", "X"))
    release.on_dev("a.txt", LINES.replace("5", "Y"))
    release.straight_to_main("a.txt", LINES.replace("5", "X"))
    assert_failed(release.check(), "M\ta.txt", DROPPED)


def test_dev_deleted_a_file_and_put_it_back_before_main_deletes_it(release):
    release.on_dev("a.txt", None)
    release.on_dev("a.txt", LINES)
    release.straight_to_main("a.txt", None)
    assert_failed(release.check(), "D\ta.txt", DROPPED)


def test_an_older_version_put_back_fails_until_dev_does_the_same(release):
    release.promote(2, "promote/second", "a.txt", "2026-03-01T00:00:00Z", text="two\n")
    release.straight_to_main("a.txt", LINES)
    release.on_dev("unrelated.txt", "x\n")
    assert_failed(release.check(), "M\ta.txt")
    release.on_dev("a.txt", LINES)
    assert_passed(release.check(), "M\ta.txt")


def test_a_mode_dev_does_not_share_is_not_a_merge(release):
    main = LINES.replace("9", "nine")
    release.straight_to_main("a.txt", main)
    git(release.work, "checkout", "-q", "dev")
    (release.work / "a.txt").write_text(main.replace("1", "one"), encoding="utf-8")
    (release.work / "a.txt").chmod(0o755)
    git(release.work, "commit", "-q", "-a", "-m", "take it, and make it executable")
    git(release.work, "push", "-q", "origin", "dev")
    git(release.work, "checkout", "-q", "main")
    assert_failed(release.check(), "M\ta.txt", DROPPED)


def test_a_promotion_that_carried_something_dev_never_got_fails(release):
    merge = release.promote(2, "promote/second", "c.txt", "2026-03-01T00:00:00Z",
                            own="only-on-the-branch.txt")
    assert_failed(release.check(), "A\tonly-on-the-branch.txt", merge, DROPPED)
    release.on_dev("note.txt", "x\n", f"note\n\nTakes main {merge}")
    assert_passed(release.check(), "only-on-the-branch.txt\t(taken by name)")


@pytest.mark.parametrize("how", ["cut from an older commit", "a stale branch reused"])
def test_a_dev_point_older_than_the_last_promotions_fails(release, how):
    """main equals what #2 promoted, so no file differs, and `-s ours` from an
    older dev commit would delete what #2 shipped.
    """
    older = git(release.work, "rev-parse", "dev")
    if how == "a stale branch reused":
        release.cut("promote/stale")
    release.promote(2, "promote/second", "shipped.txt", "2026-03-01T00:00:00Z")
    shipped = git(release.work, "rev-parse", "dev")
    if how == "a stale branch reused":
        git(release.work, "checkout", "-q", "promote/stale")
    else:
        git(release.work, "checkout", "-q", "-B", "promote/older", older)
    git(release.work, "merge", "-q", "--no-edit", "-s", "ours", "main")
    head = git(release.work, "rev-parse", "HEAD")
    git(release.work, "checkout", "-q", "main")
    assert_failed(release.check(head), older, shipped, "at or after")


def test_a_promotion_from_the_same_dev_commit_as_the_last_passes(release):
    promoted = git(release.work, "rev-parse", "dev")
    assert_passed(release.check(), f"promoting dev at {promoted}")


def diverged(release: Release) -> str:
    """main sets line 5 to X, dev to Y: only a line naming the commit settles it."""
    sha = release.straight_to_main("a.txt", LINES.replace("5", "X"))
    release.on_dev("a.txt", LINES.replace("5", "Y"))
    return sha


def test_a_takes_main_line_on_dev_settles_it(release):
    sha = diverged(release)
    release.on_dev("note.txt", "x\n", f"Take it another way\n\nTakes main {sha}\n")
    assert_passed(release.check(), "M\ta.txt\t(taken by name)")


@pytest.mark.parametrize("wrong", ["another commit", "a short id", "not on dev", "one of two"])
def test_a_wrong_takes_main_line_does_not(release, wrong):
    sha = diverged(release)
    if wrong == "another commit":
        other = release.straight_to_main("other.txt", "o\n")
        release.on_dev("other.txt", "o\n")
        release.on_dev("note.txt", "x\n", f"n\n\nTakes main {other}")
    elif wrong == "a short id":
        release.on_dev("note.txt", "x\n", f"n\n\nTakes main {sha[:12]}")
    elif wrong == "not on dev":
        git(release.work, "checkout", "-q", "-B", "side", "dev")
        release.commit("note.txt", "x\n", f"n\n\nTakes main {sha}")
        git(release.work, "push", "-q", "origin", "side")
        git(release.work, "checkout", "-q", "main")
    else:
        release.straight_to_main("a.txt", LINES.replace("5", "Z"))
        release.on_dev("note.txt", "x\n", f"n\n\nTakes main {sha}")
    assert_failed(release.check(), "M\ta.txt", DROPPED)


def test_a_decomposed_file_name_is_not_lost(release):
    name = unicodedata.normalize("NFD", "caf\u00e9.txt")
    git(release.work, "config", "core.precomposeunicode", "true")
    release.straight_to_main(name, "x\n")
    assert_failed(release.check(), f"A\t{name}", DROPPED)


def test_a_submodule_set_to_be_ignored_still_counts(release):
    git(release.work, "checkout", "-q", "dev")
    release.gitlink("1" * 40)
    release.commit(".gitmodules", '[submodule "sub"]\n\tpath = sub\n\turl = ./x\n\tignore = all\n')
    git(release.work, "checkout", "-q", "main")
    release.promote(2, "promote/second", "c.txt", "2026-03-01T00:00:00Z")
    release.gitlink("2" * 40)
    release.straight_to_main("bump.txt", "bump\n")
    release.on_dev("bump.txt", "bump\n")
    assert_failed(release.check(), "M\tsub", DROPPED)


# --- rule 5: it fails whenever it cannot tell --------------------------------


def test_a_clone_without_the_promoted_commit_fetches_it(release, tmp_path):
    head = release.candidate()
    fresh = tmp_path / "fresh"
    git(tmp_path, "clone", "-q", release.origin.as_uri(), str(fresh))
    promoted = release.prs[0]["headRefOid"]
    missing = subprocess.run(["git", "cat-file", "-e", promoted], cwd=fresh, capture_output=True)
    assert missing.returncode != 0, "control: the clone already has the commit"
    assert_passed(release.check(head, cwd=fresh))


def test_no_promotion_to_compare_with_fails(release):
    release.prs.clear()
    assert_failed(release.check(), "found no merged promotion")


@pytest.mark.parametrize("gh", ["exit 1", "echo 'not json'", "true", "echo '[{}]'"])
def test_a_list_it_cannot_get_or_read_fails(release, gh):
    assert_failed(release.check(gh=gh), "::error::")


def test_no_network_fails(release, tmp_path):
    head = release.candidate()
    git(release.work, "remote", "set-url", "origin", str(tmp_path / "unreachable"))
    assert_failed(release.check(head), "could not fetch main")


def test_no_dev_to_read_fails(release):
    head = release.candidate()
    git(release.work, "push", "-q", "origin", ":dev")
    assert_failed(release.check(head), "could not fetch dev")


def test_a_shallow_clone_fails(release, tmp_path):
    shallow = tmp_path / "shallow"
    git(tmp_path, "clone", "-q", "--depth", "1", release.origin.as_uri(), str(shallow))
    assert_failed(release.check("HEAD", cwd=shallow), "shallow")


@pytest.mark.parametrize(
    "head, says", [("0123456789" * 4, "cannot find the commit"), ("", "usage:")]
)
def test_no_commit_to_release_fails(release, head, says):
    assert_failed(release.check(head), says)


@pytest.mark.parametrize(
    "number, says",
    [(9, "could not fetch the commits of pull request #9"), (1, "is missing")],
)
def test_a_missing_promoted_commit_fails(release, number, says):
    release.prs[0].update(number=number, headRefOid="0123456789" * 4)
    assert_failed(release.check(), says)


# --- CI ----------------------------------------------------------------------


def test_ci_runs_it_on_pull_requests_into_main():
    doc = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    job = doc["jobs"]["validate"]
    assert job["name"] == "validate skills"
    assert not {"if", "continue-on-error"} & job.keys()
    (step,) = [s for s in job["steps"] if "check_release" in s.get("run", "")]
    assert step.keys() == {"name", "if", "env", "run"}, "no continue-on-error"
    assert step["if"] == "github.event_name == 'pull_request' && github.base_ref == 'main'"
    assert step["run"] == 'python .github/scripts/check_release.py "$PR_HEAD"'
    assert step["env"]["PR_HEAD"] == "${{ github.event.pull_request.head.sha }}"
    assert "GH_TOKEN" in step["env"]
    assert doc["permissions"]["pull-requests"] == "read"
    # `on:` is the YAML 1.1 boolean True.
    types = doc.get("on", doc.get(True))["pull_request"]["types"]
    # `edited`: a pull request whose base moves to main must run again.
    assert set(types) == {"opened", "synchronize", "reopened", "edited"}
