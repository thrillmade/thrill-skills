"""The release check -- `.github/scripts/check_release.sh`.

Run for real against a throwaway repository and its origin, with only `gh`
faked. What matters is that it never passes when it could not compare.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from conftest import SCRIPTS

SCRIPT = SCRIPTS / "check_release.sh"
WORKFLOW = SCRIPTS.parent / "workflows" / "validate-skills.yml"

if shutil.which("jq") is None:  # pragma: no cover
    pytest.fail("check_release.sh needs jq, and there is none on PATH")


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
         "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
        cwd=cwd, capture_output=True, text=True, check=True,
    ).stdout.strip()


class Release:
    """An origin whose main is one squash-merged promotion, and a clone of it."""

    def __init__(self, base: Path) -> None:
        self.base = base
        self.origin = base / "origin.git"
        self.work = base / "work"
        git(base, "init", "-q", "--bare", "-b", "main", str(self.origin))
        git(base, "clone", "-q", str(self.origin), str(self.work))
        git(self.work, "checkout", "-q", "-b", "main")
        self.commit("a.txt", "one\n")
        git(self.work, "push", "-q", "origin", "main", "main:dev")
        git(self.work, "branch", "-q", "dev")
        self.prs: list[dict] = []
        self.promote(1, "promote/first", "b.txt", "2026-01-01T00:00:00Z")

    def commit(self, name: str, text: str | None) -> str:
        if text is None:
            git(self.work, "rm", "-q", name)
        else:
            (self.work / name).write_text(text, encoding="utf-8")
            git(self.work, "add", name)
        git(self.work, "commit", "-q", "-m", name)
        return git(self.work, "rev-parse", "HEAD")

    def pr(self, number: int, branch: str, head: str, merged: str, fork: bool = False) -> None:
        self.prs.append({"number": number, "headRefName": branch, "headRefOid": head,
                         "mergedAt": merged, "isCrossRepository": fork})

    def on_dev(self, name: str, text: str | None) -> str:
        git(self.work, "checkout", "-q", "dev")
        sha = self.commit(name, text)
        git(self.work, "push", "-q", "origin", "dev")
        git(self.work, "checkout", "-q", "main")
        return sha

    def cut(self, branch: str, strategy: str = "ours") -> None:
        """A promotion branch: from dev's tip, with main merged in."""
        git(self.work, "checkout", "-q", "-B", branch, "dev")
        git(self.work, "merge", "-q", "--no-edit", "-s", strategy, "main")

    def promote(self, number: int, branch: str, name: str, merged: str,
                text: str | None = None) -> str:
        """Change dev, cut a promotion, squash it onto main. Its head stays
        only in refs/pull/N/head, as after a deleted branch.
        """
        self.on_dev(name, text or f"{name}\n")
        self.cut("topic")
        head = self.commit("index.txt", f"{number}\n")  # as the version index is
        git(self.work, "push", "-q", "origin", f"{head}:refs/pull/{number}/head")
        git(self.work, "checkout", "-q", "main")
        git(self.work, "merge", "-q", "--squash", "topic")
        git(self.work, "commit", "-q", "-m", f"#{number}")
        git(self.work, "push", "-q", "origin", "main")
        self.pr(number, branch, head, merged)
        return head

    def straight_to_main(self, name: str, text: str | None) -> str:
        """A commit on origin's main that no promotion carried."""
        sha = self.commit(name, text)
        git(self.work, "push", "-q", "origin", "main")
        return sha

    def check(self, gh: str | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
        bin_dir = self.base / "bin"
        bin_dir.mkdir(exist_ok=True)
        listing = self.base / "prs.json"
        listing.write_text(json.dumps(self.prs), encoding="utf-8")
        fake = bin_dir / "gh"
        fake.write_text("#!/bin/sh\n" + (gh or f"cat '{listing}'") + "\n", encoding="utf-8")
        fake.chmod(0o755)
        env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}
        return subprocess.run(
            [str(SCRIPT)], cwd=cwd or self.work, env=env, capture_output=True, text=True
        )


@pytest.fixture
def release(tmp_path: Path) -> Release:
    return Release(tmp_path)


def assert_failed(got: subprocess.CompletedProcess, *says: str) -> None:
    assert got.returncode != 0, got.stdout + got.stderr
    assert "OK:" not in got.stdout
    for text in says:
        assert text in got.stdout, got.stdout + got.stderr


def test_main_that_is_the_last_promotion_passes(release):
    got = release.check()
    assert got.returncode == 0, got.stdout + got.stderr
    assert "#1 (promote/first" in got.stdout


@pytest.mark.parametrize(
    "name, text, line",
    [
        ("only-on-main.txt", "security fix\n", "A\tonly-on-main.txt"),
        ("a.txt", "changed\n", "M\ta.txt"),
        ("a.txt", None, "D\ta.txt"),
    ],
)
def test_main_holding_something_the_promotion_did_not_fails(release, name, text, line):
    release.straight_to_main(name, text)
    assert_failed(release.check(), line, "has not taken")


def test_a_pull_request_straight_to_main_cannot_vouch_for_itself(release):
    head = release.straight_to_main("bump.txt", "bump\n")
    release.pr(2, "dependabot/bump", head, "2026-02-01T00:00:00Z")
    assert_failed(release.check(), "A\tbump.txt")


def test_a_fork_branch_named_promote_does_not_count(release):
    head = release.straight_to_main("fork.txt", "fork\n")
    release.pr(2, "promote/fork", head, "2026-02-01T00:00:00Z", fork=True)
    assert_failed(release.check(), "A\tfork.txt")


def test_the_last_promotion_is_the_last_merged_not_the_last_listed(release):
    release.promote(2, "promote/second", "c.txt", "2026-03-01T00:00:00Z")
    release.prs.reverse()
    release.prs.append(release.prs.pop(0))  # oldest last-listed
    got = release.check()
    assert got.returncode == 0, got.stdout + got.stderr
    assert "#2 (promote/second" in got.stdout


def test_a_clone_without_the_promoted_commit_fetches_it(release, tmp_path):
    fresh = tmp_path / "fresh"
    git(tmp_path, "clone", "-q", release.origin.as_uri(), str(fresh))
    head = release.prs[0]["headRefOid"]
    missing = subprocess.run(["git", "cat-file", "-e", head], cwd=fresh, capture_output=True)
    assert missing.returncode != 0, "control: the clone already has the commit"
    got = release.check(cwd=fresh)
    assert got.returncode == 0, got.stdout + got.stderr


def test_no_promotion_to_compare_with_fails(release):
    release.prs.clear()
    assert_failed(release.check(), "no merged promote/*")


@pytest.mark.parametrize("gh", ["exit 1", "echo 'not json'", "true"])
def test_a_list_it_cannot_get_or_read_fails(release, gh):
    assert_failed(release.check(gh=gh), "::error::")


def test_no_network_fails(release, tmp_path):
    git(release.work, "remote", "set-url", "origin", str(tmp_path / "unreachable"))
    assert_failed(release.check(), "could not fetch main")


@pytest.mark.parametrize(
    "number, says",
    [(9, "could not fetch the commits of pull request #9"), (1, "is missing")],
)
def test_a_missing_commit_fails(release, number, says):
    release.prs[0].update(number=number, headRefOid="0123456789" * 4)
    assert_failed(release.check(), says)


def assert_taken(got: subprocess.CompletedProcess, *lines: str) -> None:
    assert got.returncode == 0, got.stdout + got.stderr
    assert "has taken every difference" in got.stdout
    for line in lines:
        assert line in got.stdout, got.stdout


def test_a_change_dev_took_passes_and_is_listed(release):
    release.straight_to_main("bump.txt", "bump\n")
    release.on_dev("bump.txt", "bump\n")
    assert_taken(release.check(), "A\tbump.txt")


def test_dev_may_change_the_file_again_after_taking_it(release):
    release.straight_to_main("a.txt", "fixed\n")
    release.on_dev("a.txt", "fixed\n")
    release.on_dev("a.txt", "fixed, then more\n")
    assert_taken(release.check(), "M\ta.txt")


def test_a_deletion_dev_took_passes(release):
    release.straight_to_main("a.txt", None)
    release.on_dev("a.txt", None)
    assert_taken(release.check(), "D\ta.txt")


def test_dev_may_take_it_by_merging_main(release):
    release.straight_to_main("bump.txt", "bump\n")
    git(release.work, "checkout", "-q", "dev")
    git(release.work, "merge", "-q", "--no-edit", "-X", "theirs", "main")
    git(release.work, "push", "-q", "origin", "dev")
    release.on_dev("bump.txt", "later\n")
    assert_taken(release.check(), "A\tbump.txt")


def test_a_change_dev_never_took_fails(release):
    release.straight_to_main("bump.txt", "bump\n")
    release.on_dev("unrelated.txt", "x\n")
    assert_failed(release.check(), "A\tbump.txt", "has not taken")


def test_taking_only_some_of_the_files_fails_and_names_the_rest(release):
    release.straight_to_main("one.txt", "1\n")
    release.straight_to_main("two words.txt", "2\n")
    release.on_dev("one.txt", "1\n")
    got = release.check()
    assert_failed(got, "A\ttwo words.txt")
    assert "one.txt" not in got.stdout


def test_an_older_version_put_back_fails_until_dev_does_the_same(release):
    release.promote(2, "promote/second", "a.txt", "2026-03-01T00:00:00Z", text="two\n")
    release.straight_to_main("a.txt", "one\n")  # dev held this before #2
    release.on_dev("unrelated.txt", "x\n")
    assert_failed(release.check(), "M\ta.txt")
    release.on_dev("a.txt", "one\n")
    assert_taken(release.check(), "M\ta.txt")


def test_a_promotion_branch_that_already_merged_main_proves_nothing(release):
    release.straight_to_main("bump.txt", "bump\n")
    release.cut("promote/next", strategy="recursive")
    assert (release.work / "bump.txt").exists(), "control: the branch has it"
    git(release.work, "push", "-q", "origin", "promote/next")
    assert_failed(release.check(), "A\tbump.txt")


def test_a_difference_with_no_dev_to_read_fails(release):
    release.straight_to_main("bump.txt", "bump\n")
    git(release.work, "push", "-q", "origin", ":dev")
    assert_failed(release.check(), "dev could not be fetched")


def test_a_difference_in_a_shallow_clone_fails(release, tmp_path):
    release.straight_to_main("bump.txt", "bump\n")
    release.on_dev("bump.txt", "bump\n")
    shallow = tmp_path / "shallow"
    git(tmp_path, "clone", "-q", "--depth", "1", release.origin.as_uri(), str(shallow))
    assert_failed(release.check(cwd=shallow), "shallow")


def test_ci_runs_it_on_pull_requests_into_main():
    doc = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    job = doc["jobs"]["validate"]
    assert job["name"] == "validate skills"
    (step,) = [s for s in job["steps"] if "check_release.sh" in s.get("run", "")]
    assert step["if"] == "github.event_name == 'pull_request' && github.base_ref == 'main'"
    assert step["run"] == ".github/scripts/check_release.sh"
    assert "GH_TOKEN" in step["env"]
    assert doc["permissions"]["pull-requests"] == "read"
