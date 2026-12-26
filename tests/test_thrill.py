"""The install command -- `bin/thrill`.

It writes into the folders every chat on a computer loads, so the tests that
matter are the ones where it must NOT write: a hand edit, somebody else's skill,
a private skill headed for a project, a guard that fails its own check.

Every test runs the real command as a subprocess with a throwaway HOME. The two
"GitHub" sources are small local repositories, reached through git's
`insteadOf`, so the command sees exactly the addresses it insists on.
"""

from __future__ import annotations

import fcntl
import json
import os
import shlex
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "thrill"
PUBLIC, PRIVATE = "thrill-skills", "private-skills"

# Runs the command with something broken on purpose, `prelude` first.
WRAP = "import os, runpy, sys\n{prelude}\nsys.argv = sys.argv[1:]\nrunpy.run_path(sys.argv[0], run_name='__main__')"


def skill(name: str, body: str = "v1") -> dict:
    return {f"skills/{name}/SKILL.md": f"---\nname: {name}\n---\n{body}\n"}


def role(name: str, body: str = "v1") -> dict:
    return {f".claude/agents/{name}.md": f"---\nname: {name}\n---\n{body}\n"}


class World:
    def __init__(self, base: Path) -> None:
        self.base = base
        self.home = base / "home"
        self.claude = self.home / ".claude"
        self.clock = 1_700_000_000
        self.home.mkdir()
        ssh = base / "ssh"
        ssh.write_text("#!/bin/sh\nfor last; do :; done\nname=${last##*/}\n"
                       f"exec git-upload-pack '{base}/remote/'\"${{name%\\'}}\"\n")
        ssh.chmod(0o755)
        config = "[user]\n name = t\n email = t@example.com\n"
        config += '[url "git@github.com:thrillmade/"]\n insteadOf = https://github.com/thrillmade/\n'
        for name in (PUBLIC, PRIVATE):
            self.git(base, "init", "-q", "--bare", "-b", "main", str(self.remote(name)))
            self.git(base, "init", "-q", "-b", "main", str(base / "work" / name))
            self.git(self.work(name), "remote", "add", "origin", str(self.remote(name)))
        (self.home / ".gitconfig").write_text(config)
        self.publish(PUBLIC, {**skill("alpha"), **role("scout")})
        self.publish(PRIVATE, {"README.md": "private\n"})

    def remote(self, name: str) -> Path:
        return self.base / "remote" / f"{name}.git"

    def work(self, name: str) -> Path:
        return self.base / "work" / name

    def env(self) -> dict:
        self.clock += 60
        return dict(
            os.environ,
            HOME=str(self.home),
            GIT_CONFIG_GLOBAL=str(self.home / ".gitconfig"),
            GIT_CONFIG_NOSYSTEM="1",
            GIT_SSH_COMMAND=str(self.base / "ssh"),
            GIT_SSH_VARIANT="simple",
            GIT_AUTHOR_NAME="t",
            GIT_AUTHOR_EMAIL="t@example.com",
            GIT_COMMITTER_NAME="t",
            GIT_COMMITTER_EMAIL="t@example.com",
            GIT_AUTHOR_DATE=f"{self.clock} +0000",
            GIT_COMMITTER_DATE=f"{self.clock} +0000",
            PYTHONDONTWRITEBYTECODE="1",
        )

    def git(self, cwd: Path, *args: str) -> str:
        p = subprocess.run(
            ["git", *args], cwd=cwd, env=self.env(), capture_output=True, text=True, check=True
        )
        return p.stdout.strip()

    def publish(self, name: str, files: dict, branch: str = "main", executable: tuple = ()) -> str:
        """Commit `files` (None removes one) on a branch and push it."""
        work = self.work(name)
        if self.git(work, "branch", "--list", branch):
            self.git(work, "checkout", "-q", branch)
        elif self.git(work, "branch", "--list"):
            self.git(work, "checkout", "-q", "-b", branch, "main")
        for path, content in files.items():
            target = work / path
            if content is None:
                target.unlink()
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content)
            target.chmod(0o755 if path in executable else 0o644)
        self.git(work, "add", "-A", ".")
        self.git(work, "commit", "-q", "--allow-empty", "-m", "change")
        self.git(work, "push", "-q", "origin", branch)
        return self.git(work, "rev-parse", "HEAD")

    def thrill(self, *args: str, prelude: str = "") -> subprocess.CompletedProcess:
        cmd = [sys.executable, str(SCRIPT), *args]
        if prelude:
            cmd = [sys.executable, "-c", WRAP.format(prelude=prelude), str(SCRIPT), *args]
        p = subprocess.run(cmd, cwd=self.base, env=self.env(), capture_output=True, text=True)
        p.out = p.stdout + p.stderr
        return p

    def ok(self, *args: str) -> subprocess.CompletedProcess:
        p = self.thrill(*args)
        assert p.returncode == 0, p.out
        return p

    def installed(self, name: str = "alpha") -> Path:
        return self.claude / "skills" / name / "SKILL.md"

    def record(self, base: Path | None = None) -> dict:
        return json.loads(((base or self.claude) / "thrill.json").read_text())

    def snapshot(self, base: Path | None = None) -> dict:
        """Every file and link under a folder, with its bytes and mode."""
        base = base or self.claude
        seen = {}
        for top, dirs, files in os.walk(base):
            for n in dirs + files:
                p = Path(top) / n
                if p.is_symlink():
                    seen[str(p.relative_to(base))] = ("link", os.readlink(p))
                elif p.is_file():
                    seen[str(p.relative_to(base))] = (p.read_bytes(), p.stat().st_mode)
                else:
                    seen[str(p.relative_to(base))] = "folder"
        return seen

    def clone(self, name: str = PUBLIC) -> Path:
        return self.home / ".local/share/thrill" / name


@pytest.fixture
def world(tmp_path: Path) -> World:
    return World(tmp_path.resolve())


def write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return path


# --- the two commands -------------------------------------------------------


def test_first_update_installs_and_records_commits_only(world: World) -> None:
    head = world.git(world.work(PUBLIC), "rev-parse", "HEAD")
    p = world.ok("update")
    assert "Installed (2): role scout, skill alpha" in p.out
    assert world.installed().read_text() == skill("alpha")["skills/alpha/SKILL.md"]
    assert (world.claude / "agents/scout.md").is_file()
    record = world.record()
    assert record["format"] == 1
    assert record["sources"][PUBLIC] == {
        "url": "https://github.com/thrillmade/thrill-skills",
        "commit": head,
        "held": False,
    }
    assert set(record["sources"]) == {PUBLIC, PRIVATE}
    assert "Everything is current (1 skills, 1 roles checked)." in world.ok("status").out


def test_status_installs_nothing(world: World) -> None:
    p = world.thrill("status")
    assert p.returncode == 1, p.out
    assert "Not installed yet (2)" in p.out and "run thrill update" in p.out
    assert not world.claude.exists()


def test_behind_then_updated_and_a_second_run_changes_nothing(world: World) -> None:
    world.ok("update")
    world.publish(PUBLIC, skill("alpha", "v2"))
    p = world.thrill("status")
    assert p.returncode == 1 and "Out of date (1): skill alpha" in p.out, p.out
    assert "Updated (1): skill alpha" in world.ok("update").out
    assert "v2" in world.installed().read_text()
    before = world.snapshot()
    world.ok("update")
    assert world.snapshot() == before


def test_first_run_takes_over_old_copies_and_names_edited_ones(world: World) -> None:
    world.publish(PUBLIC, {**skill("beta"), **skill("alpha", "v2"), **role("scout", "v2")})
    write(world.installed("alpha"), skill("alpha", "v1")["skills/alpha/SKILL.md"])  # old, published
    edited = write(world.installed("beta"), "mine\n")
    write(world.claude / "agents/scout.md", "my own scout\n")
    write(world.installed("other-company"), "theirs\n")
    p = world.thrill("update")
    assert p.returncode == 1, p.out
    assert "skill beta: SKILL.md differs from anything published" in p.out
    assert "role scout: scout.md differs from anything published" in p.out
    assert "v2" in world.installed("alpha").read_text()
    assert edited.read_text() == "mine\n"
    assert (world.claude / "agents/scout.md").read_text() == "my own scout\n"
    assert world.installed("other-company").read_text() == "theirs\n"
    assert "Not from your sources, left alone: skill other-company" in p.out


def test_one_edited_file_leaves_the_whole_skill(world: World) -> None:
    world.publish(PUBLIC, {"skills/alpha/references/a.md": "a1\n"})
    world.ok("update")
    write(world.claude / "skills/alpha/references/a.md", "my note\n")
    world.publish(PUBLIC, skill("alpha", "v2"))
    p = world.thrill("update")
    assert p.returncode == 1 and "Edited by hand" in p.out, p.out
    assert "v1" in world.installed().read_text()


def test_an_executable_mark_is_an_update(world: World) -> None:
    files = {"skills/alpha/run.sh": "echo\n"}
    world.publish(PUBLIC, files)
    world.ok("update")
    world.publish(PUBLIC, files, executable=("skills/alpha/run.sh",))
    world.git(world.work(PUBLIC), "push", "-q", "origin", "main")
    assert world.thrill("status").returncode == 1
    world.ok("update")
    assert (world.claude / "skills/alpha/run.sh").stat().st_mode & stat.S_IXUSR


def test_a_name_on_disk_that_differs_only_in_capitals_is_left(world: World) -> None:
    mine = write(world.claude / "skills/Alpha/SKILL.md", "mine\n")
    p = world.thrill("update")
    assert p.returncode == 1 and "differs only in capitals" in p.out, p.out
    assert mine.read_text() == "mine\n"


def test_a_file_in_a_skill_that_differs_only_in_capitals_is_left(world: World) -> None:
    mine = write(world.claude / "skills/alpha/skill.md", "mine\n")
    p = world.thrill("update")
    assert p.returncode == 1 and "differs only in capitals" in p.out, p.out
    assert mine.read_text() == "mine\n"


# --- retired ----------------------------------------------------------------


def retire_beta(world: World) -> None:
    world.publish(PUBLIC, {**skill("beta"), "skills/beta/references/a.md": "a\n", **role("old")})
    world.ok("update")
    world.publish(PUBLIC, {"skills/beta/SKILL.md": None, "skills/beta/references/a.md": None,
                           ".claude/agents/old.md": None})


def test_a_retired_skill_and_role_are_removed(world: World) -> None:
    retire_beta(world)
    p = world.thrill("status")
    assert p.returncode == 1 and "No longer published (2): role old, skill beta" in p.out, p.out
    assert world.installed("beta").is_file()
    p = world.ok("update")
    assert "Removed, no longer published (2)" in p.out and "(1 skills, 1 roles checked)" in p.out
    assert not (world.claude / "skills/beta").exists()
    assert not (world.claude / "agents/old.md").exists()


@pytest.mark.parametrize("extra", ["notes.md", "references/a.md"])
def test_a_retired_skill_with_a_file_of_yours_stays_whole(world: World, extra: str) -> None:
    retire_beta(world)
    write(world.claude / "skills/beta" / extra, "mine\n")
    before = world.snapshot(world.claude / "skills")
    p = world.thrill("update")
    assert p.returncode == 1 and f"skill beta: not published by the source: {extra}" in p.out, p.out
    assert world.snapshot(world.claude / "skills") == before


def test_a_skill_dropped_long_ago_is_removed_on_the_first_run(world: World) -> None:
    world.publish(PUBLIC, skill("beta"))
    world.publish(PUBLIC, {"skills/beta/SKILL.md": None})
    write(world.installed("beta"), skill("beta")["skills/beta/SKILL.md"])
    assert "Removed" in world.ok("update").out
    assert not (world.claude / "skills/beta").exists()


def test_a_skill_that_moves_to_the_private_source_is_not_removed(world: World) -> None:
    world.publish(PUBLIC, skill("beta"))
    world.ok("update")
    world.publish(PUBLIC, {"skills/beta/SKILL.md": None})
    world.publish(PRIVATE, skill("beta", "private v2"))
    world.ok("update")
    assert "private v2" in world.installed("beta").read_text()


def test_nothing_is_removed_while_a_source_is_unreachable(world: World) -> None:
    retire_beta(world)
    shutil.rmtree(world.remote(PRIVATE))
    p = world.thrill("update")
    assert p.returncode == 2, p.out
    assert world.installed("beta").is_file()


def test_a_hard_stop_the_source_dropped_is_never_removed(world: World) -> None:
    world.publish(PRIVATE, {"hard-stops/cap.mjs": "cap\n", "rules/shared-rules.md": "rules\n"})
    world.ok("update")
    world.publish(PRIVATE, {"hard-stops/cap.mjs": None, "rules/shared-rules.md": None})
    p = world.thrill("update")
    assert p.returncode == 1 and "remove its entry in" in p.out, p.out
    assert (world.claude / "hooks/cap.mjs").is_file() and (world.claude / "CLAUDE.md").is_file()


@pytest.mark.parametrize("dropped", [True, False])
def test_another_companys_skill_is_theirs_even_with_our_text(world: World, dropped: bool) -> None:
    world.publish(PUBLIC, skill("vendor"))
    if dropped:
        world.publish(PUBLIC, {"skills/vendor/SKILL.md": None})
    else:
        world.publish(PUBLIC, skill("vendor", "v2"))
    mine = write(world.installed("vendor"), skill("vendor")["skills/vendor/SKILL.md"])
    lock = {"skills": {"vendor": {"source": "someone/else"}}}
    write(world.home / ".agents/.skill-lock.json", json.dumps(lock))
    p = world.thrill("update")
    assert p.returncode == (0 if dropped else 1), p.out
    assert mine.read_text() == skill("vendor")["skills/vendor/SKILL.md"]
    assert dropped or "installed it from someone/else" in p.out


# --- rule 1: every write is planned first, and no path leaves its folder ----


def test_a_path_that_leaves_its_folder_stops_before_any_write(world: World) -> None:
    work = world.work(PRIVATE)

    def tree(mode: str, name: str, sha: str) -> str:
        raw = mode.encode() + b" " + name.encode() + b"\0" + bytes.fromhex(sha)
        p = subprocess.run(["git", "hash-object", "-t", "tree", "--literally", "-w", "--stdin"],
                           cwd=work, input=raw, capture_output=True, check=True)
        return p.stdout.decode().strip()

    blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=work, input=b"escaped\n",
                          capture_output=True, check=True).stdout.decode().strip()
    world.ok("update")  # so the next run fetches the bad commit, not clones it
    world.publish(PUBLIC, skill("alpha", "v2"))
    before = world.snapshot()
    bad = tree("40000", "skills", tree("40000", "evil", tree("40000", "..", tree("100644", "x", blob))))
    commit = world.git(work, "commit-tree", bad, "-p", "HEAD", "-m", "bad")
    world.git(work, "push", "-q", "origin", f"{commit}:refs/heads/main")
    p = world.thrill("update")
    assert p.returncode == 2 and "leaves its folder" in p.out, p.out
    assert world.snapshot() == before


def test_everything_is_looked_at_before_anything_is_written(world: World) -> None:
    world.ok("update")
    world.publish(PUBLIC, {**skill("alpha", "v2"), **role("scout", "v2")})
    log = world.base / "events"
    p = world.thrill("update", prelude=(
        f"log = open({str(log)!r}, 'w', buffering=1)\n"
        "def hook(event, args):\n"
        "    if event == 'open' and str(args[0]).endswith(('alpha/SKILL.md', 'scout.md')) and args[1] == 'r':\n"
        "        log.write('read ' + os.path.basename(str(args[0])) + '\\n')\n"
        "    if event == 'os.rename' and ('/skills/' in str(args[1]) or '/agents/' in str(args[1])):\n"
        "        log.write('write\\n')\n"
        "sys.addaudithook(hook)"))
    assert p.returncode == 0, p.out
    events = log.read_text().splitlines()
    before = events[: events.index("write")]
    assert "read SKILL.md" in before and "read scout.md" in before, events


def test_a_settings_file_it_cannot_read_is_exit_2(world: World) -> None:
    world.publish(PRIVATE, {"hard-stops/settings-hard-stops.json": "{}"})
    write(world.claude / "settings.json", "{broken")
    p = world.thrill("update")
    assert p.returncode == 2 and "could not be checked" in p.out, p.out


# --- rule 2: links ----------------------------------------------------------


def test_a_skill_folder_that_is_a_link_is_followed(world: World) -> None:
    real = write(world.home / ".agents/skills/alpha/SKILL.md", skill("alpha")["skills/alpha/SKILL.md"])
    (world.claude / "skills").mkdir(parents=True)
    (world.claude / "skills/alpha").symlink_to("../../.agents/skills/alpha")
    world.publish(PUBLIC, skill("alpha", "v2"))
    world.ok("update")
    assert (world.claude / "skills/alpha").is_symlink() and "v2" in real.read_text()


@pytest.mark.parametrize("linked", ["references/a.md", "references", "SKILL.md"])
def test_a_link_inside_a_skill_is_never_written_through(world: World, linked: str) -> None:
    world.publish(PUBLIC, {"skills/alpha/references/a.md": "a1\n"})
    world.ok("update")
    outside = world.base / "outside"
    path = world.claude / "skills/alpha" / linked
    shutil.move(str(path), str(outside))
    path.symlink_to(outside)
    before = world.snapshot(world.claude / "skills"), outside.is_dir() or outside.read_text()
    world.publish(PUBLIC, {**skill("alpha", "v2"), "skills/alpha/references/a.md": "a2\n"})
    p = world.thrill("update")
    assert p.returncode == 1 and "Left alone" in p.out, p.out
    assert (world.snapshot(world.claude / "skills"), outside.is_dir() or outside.read_text()) == before
    if linked == "references":
        assert (outside / "a.md").read_text() == "a1\n"


def test_a_role_that_is_a_link_is_left(world: World) -> None:
    mine = write(world.base / "outside.md", role("scout")[".claude/agents/scout.md"])
    (world.claude / "agents").mkdir(parents=True)
    (world.claude / "agents/scout.md").symlink_to(mine)
    world.publish(PUBLIC, role("scout", "v2"))
    p = world.thrill("update")
    assert p.returncode == 1 and "role scout: it is a link" in p.out, p.out
    assert (world.claude / "agents/scout.md").is_symlink() and "v1" in mine.read_text()


# --- rules 3, 4, 5: how a file is written -----------------------------------


def test_files_are_replaced_by_rename_not_written_into(world: World) -> None:
    world.ok("update")
    keep = world.base / "hardlink"
    os.link(world.installed(), keep)
    world.publish(PUBLIC, skill("alpha", "v2"))
    world.ok("update")
    assert "v1" in keep.read_text() and "v2" in world.installed().read_text()
    assert not list(world.claude.rglob(".thrill-tmp-*"))


def test_skill_md_is_written_last(world: World) -> None:
    world.publish(PUBLIC, {"skills/alpha/references/a.md": "a\n", "skills/alpha/z.md": "z\n"})
    log = world.base / "order"
    p = world.thrill("update", prelude=(
        "real = os.replace\n"
        f"os.replace = lambda a, b: (open({str(log)!r}, 'a').write(str(b) + '\\n'), real(a, b))[1]"))
    assert p.returncode == 0, p.out
    order = [Path(x).name for x in log.read_text().splitlines() if "/skills/alpha/" in x]
    assert order[-1] == "SKILL.md" and len(order) == 3


def test_a_file_that_does_not_read_back_is_reported(world: World) -> None:
    p = world.thrill("update", prelude=(
        "real = os.replace\n"
        "def spoil(a, b):\n"
        "    real(a, b)\n"
        "    if str(b).endswith('SKILL.md'): open(b, 'a').write('spoiled')\n"
        "os.replace = spoil"))
    assert p.returncode == 2 and "did not read back" in p.out, p.out


def test_a_file_edited_while_it_runs_is_left(world: World) -> None:
    world.ok("update")
    world.publish(PUBLIC, skill("alpha", "v2"))
    mine = str(world.installed())
    p = world.thrill("update", prelude=(
        "real = os.replace\n"
        "def edit(a, b):\n"
        "    real(a, b)\n"
        f"    if str(b).endswith('thrill.json'): open({mine!r}, 'w').write('just typed')\n"
        "os.replace = edit"))
    assert p.returncode == 2 and "changed while this was running" in p.out, p.out
    assert world.installed().read_text() == "just typed"


# --- rule 6: unreadable is said, never skipped ------------------------------


@pytest.mark.skipif(os.geteuid() == 0, reason="root can read anything")
def test_a_file_it_cannot_read_is_reported(world: World) -> None:
    world.ok("update")
    world.installed().chmod(0)
    try:
        p = world.thrill("status")
    finally:
        world.installed().chmod(0o644)
    assert p.returncode == 2 and "Could not be read" in p.out and "skill alpha" in p.out, p.out
    assert "Everything is current" not in p.out


# --- rule 7: extra files ----------------------------------------------------


def test_an_extra_file_is_left_and_named(world: World) -> None:
    world.ok("update")
    mine = write(world.claude / "skills/alpha/mine.md", "mine\n")
    world.publish(PUBLIC, skill("alpha", "v2"))
    p = world.ok("update")
    assert "Extra files in skill alpha, left in place: mine.md" in p.out
    assert mine.read_text() == "mine\n"


# --- rule 8: dry run --------------------------------------------------------


def test_dry_run_prints_and_changes_nothing(world: World) -> None:
    retire_beta(world)
    world.publish(PUBLIC, {**skill("alpha", "v2"), **skill("gamma")})
    before = world.snapshot()
    head = world.git(world.clone(), "rev-parse", "HEAD")
    p = world.thrill("update", "--dry-run")
    assert p.returncode == 1, p.out
    for line in ("Would install (1): skill gamma", "Would update (1): skill alpha", "Would remove"):
        assert line in p.out
    assert world.snapshot() == before
    assert world.git(world.clone(), "rev-parse", "HEAD") == head
    world.ok("update")
    world.ok("update", "--dry-run")


# --- rule 9: exit codes -----------------------------------------------------


def test_an_unreachable_public_source_is_exit_2(world: World) -> None:
    shutil.rmtree(world.remote(PUBLIC))
    p = world.thrill("status")
    assert p.returncode == 2 and "Could not reach thrill-skills" in p.out, p.out
    assert "current" not in p.out


def test_a_source_with_no_skills_is_exit_2_and_removes_nothing(world: World) -> None:
    world.ok("update")
    world.publish(PUBLIC, {"skills/alpha/SKILL.md": None})
    p = world.thrill("update")
    assert p.returncode == 2 and "has no skills" in p.out, p.out
    assert world.installed().is_file()


def test_the_command_brings_its_own_clone_up_to_date(world: World) -> None:
    world.ok("update")
    head = world.publish(PUBLIC, skill("alpha", "v2"))
    world.ok("update")
    assert world.git(world.clone(), "rev-parse", "HEAD") == head


# --- check 1: the address ---------------------------------------------------


@pytest.mark.parametrize("address", [
    "https://github.com/someone/thrill-skills",
    "https://github.com/thrillmade/thrill-skills-copy",
    "https://example.com/https://github.com/thrillmade/thrill-skills",
    "https://token@example.com/thrillmade/thrill-skills",
    "https://github.com@example.com/thrillmade/thrill-skills",
    "https://example.com?@github.com/thrillmade/thrill-skills",
    "https://example.com#@github.com/thrillmade/thrill-skills",
])
def test_a_clone_of_any_other_address_is_refused(world: World, address: str) -> None:
    world.ok("update")
    world.publish(PUBLIC, skill("alpha", "v2"))
    world.git(world.clone(), "config", "remote.origin.url", address)
    p = world.thrill("update")
    assert p.returncode == 2 and "not at thrillmade/thrill-skills" in p.out, p.out
    assert "v1" in world.installed().read_text()


# --- check 2 and --at: which commit -----------------------------------------


def test_main_is_installed_not_dev(world: World) -> None:
    world.publish(PUBLIC, skill("alpha", "on dev"), branch="dev")
    world.ok("update")
    assert "v1" in world.installed().read_text()


def test_at_holds_a_commit_until_at_latest(world: World) -> None:
    world.ok("update")
    dev = world.publish(PUBLIC, {**skill("alpha", "on dev"), **skill("trial")}, branch="dev")
    p = world.thrill("update", "--at", f"{PUBLIC}@{dev[:8]}")
    assert p.returncode == 1, p.out  # held away from main is not "current"
    assert "on dev" in world.installed().read_text()
    assert world.record()["sources"][PUBLIC] == {
        "url": "https://github.com/thrillmade/thrill-skills", "commit": dev, "held": True}
    p = world.thrill("status")
    assert p.returncode == 1 and f"{PUBLIC} is held at {dev[:7]}" in p.out, p.out
    assert world.thrill("update").returncode == 1
    assert "on dev" in world.installed().read_text()
    world.ok("update", "--at", "latest")
    assert "v1" in world.installed().read_text()
    assert not (world.claude / "skills/trial").exists()


def test_at_needs_a_source_when_there_are_two(world: World) -> None:
    head = world.git(world.work(PUBLIC), "rev-parse", "HEAD")
    p = world.thrill("update", "--at", head)
    assert p.returncode == 2 and "--at needs a source" in p.out, p.out


def test_at_refuses_a_commit_that_is_not_on_github(world: World) -> None:
    world.ok("update")
    clone = world.clone()
    write(clone / "skills/alpha/SKILL.md", "slipped in\n")
    world.git(clone, "commit", "-qam", "local only")
    local = world.git(clone, "rev-parse", "HEAD")
    p = world.thrill("update", "--at", f"{PUBLIC}@{local}")
    assert p.returncode == 2 and "is not a commit on thrill-skills" in p.out, p.out
    assert "v1" in world.installed().read_text()


def test_a_newer_copy_is_not_replaced_without_at(world: World) -> None:
    world.publish(PUBLIC, {**skill("alpha", "on dev"), **skill("trial")}, branch="dev")
    write(world.installed(), skill("alpha", "on dev")["skills/alpha/SKILL.md"])
    write(world.installed("trial"), skill("trial")["skills/trial/SKILL.md"])
    p = world.thrill("update")
    assert p.returncode == 1 and "is not on main yet, so it stays until main has it" in p.out, p.out
    assert "on dev" in world.installed().read_text() and world.installed("trial").is_file()
    p = world.thrill("update", "--at", "latest")
    assert p.returncode == 1, p.out  # trial has nothing on main to replace it, so it stays
    assert "v1" in world.installed().read_text() and world.installed("trial").is_file()


def test_it_does_not_go_backwards_when_main_is_rewritten(world: World) -> None:
    first = world.git(world.work(PUBLIC), "rev-parse", "HEAD")
    second = world.publish(PUBLIC, skill("alpha", "v2"))
    world.ok("update")
    world.git(world.work(PUBLIC), "push", "-qf", "origin", f"{first}:main")
    world.git(world.work(PUBLIC), "push", "-q", "origin", f"{second}:refs/heads/kept")
    p = world.thrill("update")
    assert p.returncode == 1 and "does not go backwards" in p.out, p.out
    assert "v2" in world.installed().read_text()
    assert world.record()["sources"][PUBLIC]["commit"] == second
    p = world.thrill("update", "--at", "latest")
    assert p.returncode == 1 and "cannot be brought up to date" in p.out, p.out  # its own clone too
    assert "v1" in world.installed().read_text()


# --- check 3: one name, one source ------------------------------------------


@pytest.mark.parametrize("name", ["alpha", "Alpha"])
def test_a_name_in_both_sources_stops_everything(world: World, name: str) -> None:
    world.publish(PRIVATE, skill(name, "private"))
    p = world.thrill("update")
    assert p.returncode == 2 and "Two published copies" in p.out, p.out
    assert not world.claude.exists()


# --- check 4: a project never gets private skills ---------------------------


def test_a_project_is_never_given_anything_private(world: World) -> None:
    world.publish(PRIVATE, {**skill("secret"), "rules/shared-rules.md": "private rules\n"})
    project = world.base / "project"
    project.mkdir()
    p = world.thrill("update", "--repo", str(project), "secret")
    assert p.returncode == 2 and "secret is not a skill in thrill-skills" in p.out, p.out
    p = world.thrill("update", "--repo", str(project), "--at", f"{PRIVATE}@latest", "alpha")
    assert p.returncode == 2 and "is not a source here" in p.out, p.out
    assert not (project / ".claude").exists()
    world.ok("update", "--repo", str(project), "alpha")
    assert not world.clone(PRIVATE).exists()
    assert set(world.record(project / ".claude")["sources"]) == {PUBLIC}


def test_a_project_keeps_only_the_skills_it_names(world: World) -> None:
    world.publish(PUBLIC, skill("beta"))
    project = world.base / "project"
    project.mkdir()
    p = world.thrill("status", "--repo", str(project))
    assert p.returncode == 2 and "No skills are listed" in p.out, p.out
    world.ok("update", "--repo", str(project), "beta")
    assert world.record(project / ".claude")["skills"] == ["beta"]
    assert not (project / ".claude/skills/alpha").exists()
    assert not (project / ".claude/agents").exists()
    assert not world.claude.exists()
    world.publish(PUBLIC, skill("beta", "v2"))
    assert world.thrill("status", "--repo", str(project)).returncode == 1
    world.ok("update", "--repo", str(project))
    assert "v2" in (project / ".claude/skills/beta/SKILL.md").read_text()
    world.publish(PUBLIC, {"skills/beta/SKILL.md": None})
    world.thrill("update", "--repo", str(project))
    assert not (project / ".claude/skills/beta").exists()
    assert world.record(project / ".claude")["skills"] == []


def test_a_project_link_that_leads_outside_is_refused(world: World) -> None:
    project = world.base / "project"
    (project / ".claude/skills").mkdir(parents=True)
    outside = write(world.base / "elsewhere/SKILL.md", skill("alpha")["skills/alpha/SKILL.md"])
    (project / ".claude/skills/alpha").symlink_to(outside.parent)
    world.publish(PUBLIC, skill("alpha", "v2"))
    p = world.thrill("update", "--repo", str(project), "alpha")
    assert p.returncode == 1 and "leads outside the project" in p.out, p.out
    assert "v1" in outside.read_text()


def test_the_home_folder_is_not_a_project(world: World) -> None:
    p = world.thrill("update", "--repo", str(world.home), "alpha")
    assert p.returncode == 2 and not world.claude.exists(), p.out


# --- check 5: the guard is tried before it replaces the old one -------------


def guard(body: str, passes: bool = True) -> dict:
    check = (
        "import sys\n"
        f"ok = open('guard.py').read() == {body!r}\n"
        f"sys.exit(0 if ok and {passes} else '3 of 4 right')\n"
    )
    return {"hard-stops/guard.py": body, "hard-stops/guard-check.py": check,
            "hard-stops/cap.mjs": f"// {body}"}


def test_a_guard_that_passes_its_check_is_installed(world: World) -> None:
    world.publish(PRIVATE, guard("g1\n"))
    world.ok("update")
    world.publish(PRIVATE, guard("g2\n"))
    world.ok("update")
    assert (world.claude / "hooks/guard.py").read_text() == "g2\n"


def test_a_guard_that_fails_its_check_replaces_nothing(world: World) -> None:
    world.publish(PRIVATE, guard("g1\n"))
    world.ok("update")
    world.publish(PRIVATE, guard("g2\n", passes=False))
    before = world.snapshot(world.claude / "hooks")
    p = world.thrill("update")
    assert p.returncode == 2 and "was not installed" in p.out and "3 of 4 right" in p.out, p.out
    assert world.snapshot(world.claude / "hooks") == before
    assert world.thrill("status").returncode == 1  # still out of date


def test_a_guard_with_no_check_is_not_installed(world: World) -> None:
    world.publish(PRIVATE, {"hard-stops/guard.py": "g\n"})
    p = world.thrill("update")
    assert p.returncode == 2 and not (world.claude / "hooks/guard.py").exists(), p.out


# --- check 6: one update at a time ------------------------------------------


def test_only_one_update_runs_at_a_time(world: World) -> None:
    lock = world.home / ".local/share/thrill/lock"
    write(lock, "")
    with open(lock) as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        p = world.thrill("update")
    assert p.returncode == 2 and "Another thrill update is running" in p.out, p.out
    assert not world.claude.exists()
    world.ok("update")


# --- check 7: the settings file ---------------------------------------------

WANT = {
    "permissions": {"deny": ["Bash(git stash)", "Bash(pkill *)"]},
    "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [
        {"type": "command", "command": "py", "args": ["guard.py"], "onFailure": "block"}]}]},
}


def test_missing_hard_stop_entries_fail_and_are_printed(world: World) -> None:
    world.publish(PRIVATE, {"hard-stops/settings-hard-stops.json": json.dumps(WANT)})
    have = {"permissions": {"deny": ["Bash(pkill *)"]}, "model": "x"}
    settings = write(world.claude / "settings.json", json.dumps(have))
    before = settings.read_bytes(), settings.stat().st_mtime_ns
    p = world.thrill("update")
    assert p.returncode == 1, p.out
    assert 'permissions.deny: "Bash(git stash)"' in p.out and "hooks: " in p.out
    assert 'Bash(pkill *)"' not in p.out
    assert world.thrill("status").returncode == 1
    assert (settings.read_bytes(), settings.stat().st_mtime_ns) == before
    assert not (world.claude / "hooks/settings-hard-stops.json").exists()

    full = json.loads(json.dumps(WANT))
    full["permissions"]["deny"].append("mine")
    full["hooks"]["PreToolUse"].insert(0, {"matcher": "Agent", "hooks": []})
    settings.write_text(json.dumps(full))
    world.ok("status")

    full["hooks"]["PreToolUse"][1]["hooks"][0]["args"] = ["other.py", "guard.py"]
    settings.write_text(json.dumps(full))
    assert world.thrill("status").returncode == 1


# --- check 8 and the private source -----------------------------------------


def test_an_unreachable_private_source_is_never_current(world: World) -> None:
    shutil.rmtree(world.remote(PRIVATE))
    p = world.thrill("update")
    assert p.returncode == 2 and "Could not reach private-skills" in p.out, p.out
    assert world.installed().is_file()  # the public half still installs
    p = world.thrill("status")
    assert p.returncode == 2 and "Everything is current" not in p.out, p.out


def test_a_private_source_that_goes_away_keeps_its_record(world: World) -> None:
    world.publish(PRIVATE, skill("secret"))
    world.ok("update")
    was = world.record()["sources"][PRIVATE]
    world.publish(PUBLIC, skill("alpha", "v2"))
    shutil.rmtree(world.remote(PRIVATE))
    assert world.thrill("update").returncode == 2
    assert world.record()["sources"][PRIVATE] == was
    assert world.installed("secret").is_file()

    shutil.rmtree(world.clone(PRIVATE))  # now its names are unknown
    world.publish(PUBLIC, skill("alpha", "v3"))
    p = world.thrill("update")
    assert p.returncode == 2 and "nothing was changed" in p.out, p.out
    assert "v2" in world.installed().read_text()


def test_missing_private_folders_are_not_an_error(world: World) -> None:
    world.publish(PRIVATE, skill("secret"))
    world.ok("update")
    assert world.installed("secret").is_file()


def test_private_rules_and_hooks_go_where_they_belong(world: World) -> None:
    world.publish(PRIVATE, {"rules/shared-rules.md": "rules\n", "hard-stops/cap.mjs": "cap\n",
                            **role("math")})
    world.ok("update")
    assert (world.claude / "CLAUDE.md").read_text() == "rules\n"
    assert (world.claude / "hooks/cap.mjs").read_text() == "cap\n"
    assert (world.claude / "agents/math.md").is_file()


def test_your_own_shared_rules_are_left(world: World) -> None:
    mine = write(world.claude / "CLAUDE.md", "mine\n")
    world.publish(PRIVATE, {"rules/shared-rules.md": "rules\n"})
    p = world.thrill("update")
    assert p.returncode == 1 and "shared rules CLAUDE.md" in p.out, p.out
    assert mine.read_text() == "mine\n"


# --- npx, a broken record, and a run that is killed -------------------------


def test_update_stops_while_npx_also_manages_these_skills(world: World) -> None:
    lock = {"skills": {"alpha": {"source": "thrillmade/agent-skills"},
                       "other": {"source": "someone/else"}}}
    write(world.home / ".agents/.skill-lock.json", json.dumps(lock))
    p = world.thrill("update")
    assert p.returncode == 2 and "take these out: alpha" in p.out, p.out
    assert not world.claude.exists()


def test_a_record_it_cannot_read_stops_it(world: World) -> None:
    write(world.claude / "thrill.json", "{broken")
    p = world.thrill("update")
    assert p.returncode == 2 and not world.installed().exists(), p.out


def kill_after(replaces: int) -> str:
    return (
        "real, count = os.replace, []\n"
        "def stop(a, b):\n"
        f"    if len(count) == {replaces}: os._exit(9)\n"
        "    count.append(1)\n"
        "    real(a, b)\n"
        "os.replace = stop"
    )


def test_killed_halfway_is_reported_and_finished(world: World) -> None:
    files = {"skills/alpha/a.md": "1\n", "skills/alpha/z.md": "1\n"}
    world.publish(PUBLIC, files)
    world.ok("update")
    world.publish(PUBLIC, {**skill("alpha", "v2"), **{k: "2\n" for k in files}})
    assert world.thrill("update", prelude=kill_after(2)).returncode == 9
    assert "v1" in world.installed().read_text()
    assert list(world.claude.rglob(".thrill-tmp-*"))  # the kill left one behind
    p = world.thrill("status")
    assert p.returncode == 1 and "stopped before it finished" in p.out, p.out
    assert "Extra files" not in p.out
    world.ok("update")
    assert "v2" in world.installed().read_text()
    assert not list(world.claude.rglob(".thrill-tmp-*"))
    assert "unfinished" not in world.record()["sources"][PUBLIC]


def test_killed_after_the_last_file_is_still_reported(world: World) -> None:
    world.ok("update")
    world.publish(PUBLIC, skill("alpha", "v2"))
    assert world.thrill("update", prelude=kill_after(2)).returncode == 9
    p = world.thrill("status")
    assert p.returncode == 1 and "stopped before it finished" in p.out, p.out
    world.ok("update")
    world.ok("status")


def test_killed_while_going_back_is_finished(world: World) -> None:
    world.publish(PUBLIC, {"skills/alpha/a.md": "main\n"})
    dev = world.publish(PUBLIC, {**skill("alpha", "on dev"), "skills/alpha/a.md": "dev\n"}, branch="dev")
    assert world.thrill("update", "--at", f"{PUBLIC}@{dev}").returncode == 1
    assert world.thrill("update", "--at", "latest", prelude=kill_after(2)).returncode == 9
    world.ok("update")
    assert "v1" in world.installed().read_text()


def test_killed_while_removing_is_finished(world: World) -> None:
    retire_beta(world)
    p = world.thrill("update", prelude=(
        "real = os.remove\n"
        "def stop(p):\n"
        "    real(p)\n"
        "    if '/beta/' in str(p): os._exit(9)\n"
        "os.remove = stop"))
    assert p.returncode == 9 and not world.installed("beta").exists(), p.out
    world.ok("update")
    assert not (world.claude / "skills/beta").exists()


# --- what may be replaced ----------------------------------------------------


def test_a_copy_from_another_branch_stays_when_main_moves_past_it(world: World) -> None:
    world.publish(PUBLIC, skill("alpha", "on dev"), branch="dev")
    write(world.installed(), skill("alpha", "on dev")["skills/alpha/SKILL.md"])
    world.publish(PUBLIC, skill("alpha", "later on main"))  # committed after the dev copy
    p = world.thrill("update")
    assert p.returncode == 1 and "stays until main has it" in p.out, p.out
    assert "on dev" in world.installed().read_text()


def drop_branch(world: World, name: str = "dev") -> None:
    world.git(world.work(PUBLIC), "push", "-q", "origin", f":{name}")


def test_what_was_installed_is_replaceable_after_its_branch_is_gone(world: World) -> None:
    dev = world.publish(PUBLIC, skill("alpha", "on dev"), branch="dev")
    world.thrill("update", "--at", f"{PUBLIC}@{dev}")
    drop_branch(world)
    p = world.thrill("update", "--at", "latest")
    assert "Edited by hand" not in p.out and p.returncode == 0, p.out
    assert "v1" in world.installed().read_text()


def test_what_was_installed_is_replaceable_after_main_is_rewritten(world: World) -> None:
    first = world.git(world.work(PUBLIC), "rev-parse", "HEAD")
    world.publish(PUBLIC, skill("alpha", "v2"))
    world.ok("update")
    world.git(world.work(PUBLIC), "push", "-qf", "origin", f"{first}:main")
    p = world.thrill("status")
    assert p.returncode == 1 and "Edited by hand" not in p.out, p.out
    p = world.thrill("update", "--at", "latest")
    assert "Edited by hand" not in p.out, p.out
    assert "v1" in world.installed().read_text()


def test_permission_from_a_killed_run_is_not_kept(world: World) -> None:
    world.publish(PUBLIC, skill("beta"))
    world.publish(PUBLIC, skill("beta", "on dev"), branch="dev")
    world.ok("update")
    mine = write(world.installed("beta"), skill("beta", "on dev")["skills/beta/SKILL.md"])
    world.publish(PUBLIC, skill("alpha", "v2"))
    # Killed after the record is marked, before alpha is replaced.
    assert world.thrill("update", "--at", "latest", prelude=(
        "real = os.replace\n"
        "def stop(a, b):\n"
        "    if str(b).endswith('SKILL.md'): os._exit(9)\n"
        "    real(a, b)\n"
        "os.replace = stop")).returncode == 9
    mine.write_text(skill("beta", "on dev")["skills/beta/SKILL.md"])
    assert world.thrill("update").returncode == 1
    assert "on dev" in mine.read_text() and "v2" in world.installed().read_text()


def test_at_one_source_gives_no_permission_over_the_other(world: World) -> None:
    world.publish(PRIVATE, skill("secret"))
    world.ok("update")
    world.publish(PRIVATE, skill("secret", "private dev"), branch="dev")
    world.publish(PRIVATE, {"skills/secret/SKILL.md": None})
    mine = write(world.installed("secret"), skill("secret", "private dev")["skills/secret/SKILL.md"])
    p = world.thrill("update", "--at", f"{PUBLIC}@latest")
    assert p.returncode == 1 and "stays until main has it" in p.out, p.out
    assert "private dev" in mine.read_text()


# --- nothing is forgotten ----------------------------------------------------


def test_a_removal_that_had_to_wait_is_finished_later(world: World) -> None:
    dev = world.publish(PUBLIC, skill("trial"), branch="dev")
    world.thrill("update", "--at", f"{PUBLIC}@{dev}")
    away = world.base / "away.git"
    shutil.move(str(world.remote(PRIVATE)), str(away))
    p = world.thrill("update", "--at", "latest")
    assert p.returncode == 2 and world.installed("trial").is_file(), p.out
    shutil.move(str(away), str(world.remote(PRIVATE)))
    p = world.thrill("status")
    assert "Not from your sources" not in p.out and "trial" in p.out, p.out
    world.ok("update")
    assert not (world.claude / "skills/trial").exists()
    assert "also" not in world.record()["sources"][PUBLIC]  # nothing left to remember


def project_with(world: World, *names: str) -> Path:
    project = world.base / "project"
    project.mkdir()
    world.ok("update", "--repo", str(project), *names)
    return project


def test_a_project_keeps_a_name_while_its_files_are_there(world: World) -> None:
    first = world.git(world.work(PUBLIC), "rev-parse", "HEAD")
    world.publish(PUBLIC, skill("beta"))
    project = project_with(world, "alpha", "beta")
    world.git(world.work(PUBLIC), "push", "-qf", "origin", f"{first}:main")
    p = world.thrill("update", "--repo", str(project))
    assert p.returncode == 1, p.out
    assert (project / ".claude/skills/beta/SKILL.md").is_file()
    assert world.record(project / ".claude")["skills"] == ["alpha", "beta"]


def test_rolling_a_project_back_keeps_its_list(world: World) -> None:
    first = world.git(world.work(PUBLIC), "rev-parse", "HEAD")
    world.publish(PUBLIC, skill("beta"))
    project = project_with(world, "alpha", "beta")
    p = world.thrill("update", "--repo", str(project), "--at", first)
    assert p.returncode == 1 and "Listed for this project but not in this version: beta" in p.out, p.out
    assert not (project / ".claude/skills/beta").exists()
    assert world.record(project / ".claude")["skills"] == ["alpha", "beta"]
    p = world.thrill("status", "--repo", str(project))
    assert p.returncode == 1 and "never had it" not in p.out, p.out
    world.ok("update", "--repo", str(project), "--at", "latest")
    assert (project / ".claude/skills/beta/SKILL.md").is_file()


@pytest.mark.parametrize("before, after", [
    ({"references/old.md": "o\n"}, {}),
    ({"references": "a file\n"}, {"references/a.md": "a\n"}),
    ({"references/a.md": "a\n"}, {"references": "a file\n"}),
    ({"references/A.md": "a\n"}, {"references/a.md": "a2\n"}),
])
def test_a_file_the_source_dropped_from_a_skill_goes(world: World, before: dict, after: dict) -> None:
    under = lambda files: {f"skills/alpha/{k}": v for k, v in files.items()}
    world.publish(PUBLIC, under(before))
    world.ok("update")
    for path in under(before):
        (world.work(PUBLIC) / path).unlink()
    shutil.rmtree(world.work(PUBLIC) / "skills/alpha/references", ignore_errors=True)
    world.git(world.work(PUBLIC), "add", "-A", ".")  # or a change of capitals is not seen
    world.publish(PUBLIC, under(after))
    assert world.thrill("status").returncode == 1
    world.ok("update")
    base = world.claude / "skills/alpha"
    have = {str(p.relative_to(base)): p.read_text() for p in base.rglob("*") if p.is_file()}
    assert have == {"SKILL.md": skill("alpha")["skills/alpha/SKILL.md"], **after}
    world.ok("status")


def test_an_edited_or_unknown_file_the_source_dropped_stays(world: World) -> None:
    world.publish(PUBLIC, {"skills/alpha/references/old.md": "o\n"})
    world.ok("update")
    mine = write(world.claude / "skills/alpha/references/old.md", "mine now\n")
    world.publish(PUBLIC, {"skills/alpha/references/old.md": None})
    p = world.ok("update")
    assert "left in place: references/old.md" in p.out and mine.read_text() == "mine now\n"


def test_what_the_computer_makes_by_itself_is_not_yours(world: World) -> None:
    retire_beta(world)
    world.publish(PUBLIC, {**skill("gamma")})
    world.ok("update")
    for name in ("alpha", "gamma"):
        write(world.claude / f"skills/{name}/.DS_Store", "x")
        write(world.claude / f"skills/{name}/scripts/__pycache__/a.cpython-39.pyc", "x")
    p = world.ok("status")
    assert "Extra files" not in p.out, p.out
    world.publish(PUBLIC, {"skills/gamma/SKILL.md": None})
    world.ok("update")
    assert not (world.claude / "skills/gamma").exists()
    assert (world.claude / "skills/alpha/.DS_Store").is_file()


# --- links and modes ---------------------------------------------------------


def test_retiring_a_linked_skill_removes_only_the_link(world: World) -> None:
    world.publish(PUBLIC, skill("beta"))
    real = write(world.home / ".agents/skills/beta/SKILL.md", skill("beta")["skills/beta/SKILL.md"])
    (world.claude / "skills").mkdir(parents=True)
    (world.claude / "skills/beta").symlink_to("../../.agents/skills/beta")
    world.ok("update")
    world.publish(PUBLIC, {"skills/beta/SKILL.md": None})
    p = world.ok("update")
    assert not os.path.lexists(world.claude / "skills/beta") and real.is_file(), p.out
    assert f"Only the link to skill beta goes. Its folder stays at {real.parent}" in p.out


@pytest.mark.parametrize("was, becomes", [(0o600, 0o700), (0o640, 0o750)])
def test_the_executable_mark_lets_nobody_new_in(world: World, was: int, becomes: int) -> None:
    files = {"skills/alpha/run.sh": "echo\n"}
    world.publish(PUBLIC, files)
    world.ok("update")
    target = world.claude / "skills/alpha/run.sh"
    target.chmod(was)
    world.publish(PUBLIC, files, executable=("skills/alpha/run.sh",))
    world.ok("update")
    assert stat.S_IMODE(target.stat().st_mode) == becomes


# --- never stuck, never a false "current" ------------------------------------


def test_a_clone_that_cannot_update_itself_is_not_current(world: World) -> None:
    world.ok("update")
    clone = world.clone()
    write(clone / "local.txt", "x")
    world.git(clone, "add", "local.txt")
    world.git(clone, "commit", "-qm", "local")
    world.publish(PUBLIC, skill("alpha", "v2"))
    p = world.thrill("update")
    assert p.returncode == 1 and "cannot be brought up to date" in p.out, p.out
    assert world.thrill("status").returncode == 1
    repair = p.out.split("To repair it:\n")[1].splitlines()[0].strip()
    subprocess.run(repair, shell=True, env=world.env(), check=True, capture_output=True)
    world.ok("status")


def test_a_held_commit_that_is_gone_does_not_stop_the_other_source(world: World) -> None:
    dev = world.publish(PUBLIC, skill("alpha", "on dev"), branch="dev")
    world.thrill("update", "--at", f"{PUBLIC}@{dev}")
    drop_branch(world)
    world.publish(PRIVATE, skill("secret"))
    p = world.thrill("update")
    assert p.returncode == 2 and "no longer on GitHub" in p.out, p.out
    assert f"thrill update --at {PUBLIC}@latest" in p.out
    assert world.installed("secret").is_file() and "on dev" in world.installed().read_text()
    world.ok("update", "--at", f"{PUBLIC}@latest")


def test_a_first_clone_that_was_cut_off_is_started_again(world: World) -> None:
    p = world.thrill("update", prelude=(
        "import subprocess\n"
        "real = subprocess.run\n"
        "def cut(cmd, *a, **k):\n"
        "    if 'clone' not in cmd: return real(cmd, *a, **k)\n"
        "    real(['git', 'init', '-q', cmd[-1]])\n"
        "    real(['git', '-C', cmd[-1], 'remote', 'add', 'origin', cmd[-2]])\n"
        "    os._exit(9)\n"
        "subprocess.run = cut"))
    assert p.returncode == 9, p.out
    assert not world.clone().exists()
    world.ok("update")


def test_signed_commits_and_log_show_signature(world: World) -> None:
    gpg = world.base / "gpg"
    gpg.write_text("#!/bin/sh\ncase \"$*\" in\n*--verify*) echo 'gpg: Good signature' >&2\n"
                   "  echo '[GNUPG:] GOODSIG 0 t' ;;\n*) cat >/dev/null\n"
                   "  printf '\\n[GNUPG:] SIG_CREATED \\n' >&2\n"
                   "  printf -- '-----BEGIN PGP SIGNATURE-----\\nx\\n-----END PGP SIGNATURE-----\\n' ;;\nesac\n")
    gpg.chmod(0o755)
    with open(world.home / ".gitconfig", "a") as f:
        f.write(f"[gpg]\n program = {gpg}\n[log]\n showSignature = true\n")
    work = world.work(PUBLIC)
    world.git(work, "config", "commit.gpgsign", "true")
    world.publish(PUBLIC, skill("alpha", "v2"))
    assert "Good signature" in world.git(work, "log", "-1")  # the control: it does print
    world.ok("update")
    world.ok("status")


def test_the_address_git_really_uses_is_checked(world: World) -> None:
    with open(world.home / ".gitconfig", "a") as f:
        f.write(f'[url "{world.remote(PUBLIC)}"]\n insteadOf = https://github.com/thrillmade/{PUBLIC}\n')
    p = world.thrill("update")
    assert p.returncode == 2 and "not at thrillmade/thrill-skills" in p.out, p.out
    assert not world.claude.exists()


# --- what it prints ----------------------------------------------------------

TOKEN = "ghs_not_a_real_token"


def test_a_token_in_an_error_from_git_is_never_printed(world: World) -> None:
    world.ok("update")
    (world.base / "ssh").write_text(
        f"#!/bin/sh\necho \"fatal: unable to access 'https://x-access-token:{TOKEN}@github.com/a/b/'\" >&2\nexit 128\n")
    p = world.thrill("status")
    assert p.returncode == 2 and "unable to access 'https://github.com/a/b/'" in p.out, p.out
    assert TOKEN not in p.out


def test_an_in_between_version_is_not_promised_to_arrive(world: World) -> None:
    world.publish(PUBLIC, skill("alpha", "in between"), branch="dev")
    write(world.installed(), skill("alpha", "in between")["skills/alpha/SKILL.md"])
    p = world.thrill("update")  # dev has it now
    assert p.returncode == 1 and "SKILL.md is not on main yet, so it stays until main has it" in p.out, p.out
    # A release that skipped it: dev moves on, and main gets only what came after.
    world.publish(PUBLIC, skill("alpha", "released"), branch="dev")
    world.publish(PUBLIC, skill("alpha", "released"))
    p = world.thrill("update")
    assert p.returncode == 1 and ("SKILL.md is an in-between version that no branch has now. When you want "
                                  "main's copy, move yours aside and run thrill update") in p.out, p.out
    assert "until main has it" not in p.out
    assert "in between" in world.installed().read_text()


def test_an_edited_copy_is_told_mains_may_be_older(world: World) -> None:
    world.ok("update")
    write(world.installed(), "mine\n")
    p = world.thrill("status")
    assert ("An edited one stays as it is. To take main's copy, which may be older, move yours aside "
            "and run thrill update.") in p.out, p.out


# --- a rename that only changes capitals ------------------------------------


def folds_capitals(folder: Path) -> bool:
    """Is this a disk, like a Mac's, where Refs/ and refs/ are one folder?"""
    write(folder / "probe", "")
    return (folder / "PROBE").exists()


def recapitalize(world: World, body: str) -> None:
    """Publish alpha's Refs/a.md as refs/a.md."""
    world.publish(PUBLIC, {"skills/alpha/Refs/a.md": None})
    (world.work(PUBLIC) / "skills/alpha/Refs").rmdir()
    world.publish(PUBLIC, {"skills/alpha/refs/a.md": body})


def under(world: World, name: str = "alpha") -> dict:
    """{path in the skill, as the disk spells it: text}."""
    base = world.claude / "skills" / name
    return {str(p.relative_to(base)): p.read_text() for p in base.rglob("*") if p.is_file()}


@pytest.mark.parametrize("body", ["a1\n", "a2\n"])
def test_a_folder_renamed_only_by_capitals_updates_around_your_file(world: World, body: str) -> None:
    world.publish(PUBLIC, {"skills/alpha/Refs/a.md": "a1\n"})
    world.ok("update")
    write(world.claude / "skills/alpha/Refs/mine.md", "mine\n")
    recapitalize(world, body)
    world.ok("update")
    mine = "refs/mine.md" if folds_capitals(world.base) else "Refs/mine.md"
    assert under(world) == {"SKILL.md": skill("alpha")["skills/alpha/SKILL.md"], "refs/a.md": body, mine: "mine\n"}
    p = world.ok("update")
    assert "Updated" not in p.out, p.out
    world.publish(PUBLIC, {**skill("alpha", "v2"), "skills/alpha/refs/a.md": "a3\n"})
    world.ok("update")
    assert "v2" in world.installed().read_text()
    assert under(world)["refs/a.md"] == "a3\n" and under(world)[mine] == "mine\n"


def test_a_new_folder_that_is_yours_but_for_capitals_does_not_block_later_updates(world: World) -> None:
    world.ok("update")
    write(world.claude / "skills/alpha/Refs/mine.md", "mine\n")
    world.publish(PUBLIC, {"skills/alpha/refs/a.md": "a1\n"})
    world.ok("update")
    world.publish(PUBLIC, {"skills/alpha/refs/a.md": "a2\n"})
    world.ok("update")
    assert under(world)["refs/a.md"] == "a2\n" and "mine\n" in under(world).values()


def test_a_skill_already_stuck_on_old_capitals_is_updated(world: World) -> None:
    if not folds_capitals(world.base):
        pytest.skip("only a disk that folds capitals could get stuck")
    world.publish(PUBLIC, {"skills/alpha/Refs/a.md": "a1\n"})
    world.ok("update")
    write(world.claude / "skills/alpha/Refs/mine.md", "mine\n")
    recapitalize(world, "a2\n")
    write(world.claude / "skills/alpha/Refs/a.md", "a2\n")  # what an earlier thrill left
    world.publish(PUBLIC, {"skills/alpha/refs/a.md": "a3\n"})
    world.ok("update")
    assert under(world)["refs/a.md"] == "a3\n" and under(world)["refs/mine.md"] == "mine\n"


def test_an_edited_file_in_a_recapitalized_folder_is_not_touched(world: World) -> None:
    world.publish(PUBLIC, {"skills/alpha/Refs/a.md": "a1\n"})
    world.ok("update")
    write(world.claude / "skills/alpha/Refs/a.md", "my note\n")
    before = world.snapshot(world.claude / "skills")
    recapitalize(world, "a2\n")
    p = world.thrill("update")
    assert p.returncode == 1, p.out
    if folds_capitals(world.base):
        assert world.snapshot(world.claude / "skills") == before
    else:
        assert under(world)["Refs/a.md"] == "my note\n"


def test_where_capitals_count_your_file_under_others_is_not_taken(world: World) -> None:
    if folds_capitals(world.base):
        pytest.skip("this disk folds capitals, so both names are one file")
    world.publish(PUBLIC, {"skills/alpha/refs/a.md": "a1\n"})
    world.ok("update")
    mine = write(world.claude / "skills/alpha/Refs/a.md", "a1\n")
    world.publish(PUBLIC, {"skills/alpha/refs/a.md": "a2\n"})
    world.thrill("update")
    assert mine.read_text() == "a1\n"


# --- a login in a git setting -----------------------------------------------


def over_https(world: World) -> str:
    """Reach both sources over https with a login in front, served locally.
    Returns the prelude that makes git use the stand-in for its https helper."""
    helpers = world.base / "helpers"
    helpers.mkdir()
    helper = helpers / "git-remote-https"
    helper.write_text("#!/bin/sh\nwhile read cmd rest; do case $cmd in\n"
                      "capabilities) printf 'connect\\n\\n' ;;\n"
                      f"connect) echo; name=${{2##*/}}; exec git upload-pack '{world.base}/remote/'\"$name.git\" ;;\n"
                      "esac; done\n")
    helper.chmod(0o755)
    config = world.home / ".gitconfig"
    rules = config.read_text().replace('[url "git@github.com:thrillmade/"]\n insteadOf = https://github.com/thrillmade/\n', "")
    config.write_text(rules + f'[url "https://x-access-token:{TOKEN}@github.com/"]\n insteadOf = https://github.com/\n')
    return f"os.environ['GIT_EXEC_PATH'] = {str(helpers)!r}"


def test_a_login_in_front_of_github_is_accepted_and_never_shown(world: World) -> None:
    prelude = over_https(world)
    for args in (("update",), ("status",)):
        p = world.thrill(*args, prelude=prelude)
        assert p.returncode == 0, p.out
        assert TOKEN not in p.out
    world.publish(PUBLIC, skill("alpha", "v2"))
    p = world.thrill("update", prelude=prelude)
    assert p.returncode == 0 and "v2" in world.installed().read_text(), p.out
    assert TOKEN not in p.out
    assert not any(TOKEN.encode() in f.read_bytes() for f in world.claude.rglob("*") if f.is_file())


# --- what is offered for a copy that is left --------------------------------


@pytest.mark.parametrize("had", [True, False])
def test_a_retired_in_between_copy_is_not_offered_mains(world: World, had: bool) -> None:
    if had:
        world.publish(PUBLIC, skill("beta"))
    world.publish(PUBLIC, skill("beta", "in between"), branch="dev")
    write(world.installed("beta"), skill("beta", "in between")["skills/beta/SKILL.md"])
    world.publish(PUBLIC, skill("beta", "later"), branch="dev")
    if had:
        world.publish(PUBLIC, {"skills/beta/SKILL.md": None})
    p = world.thrill("update")
    assert p.returncode == 1, p.out
    assert ("skill beta: SKILL.md is an in-between version that no branch has now, and main has no copy "
            "to take. Delete yours if you no longer want it") in p.out, p.out
    assert "main's copy" not in p.out
    assert "in between" in world.installed("beta").read_text()


@pytest.mark.parametrize("repo", [False, True])
def test_a_copy_from_dev_is_told_how_to_take_mains(world: World, repo: bool) -> None:
    project = world.base / "a project"
    project.mkdir()
    claude = project / ".claude" if repo else world.claude
    where = ["--repo", str(project)] if repo else []
    world.publish(PUBLIC, skill("alpha", "on dev"), branch="dev")
    copy = write(claude / "skills/alpha/SKILL.md", skill("alpha", "on dev")["skills/alpha/SKILL.md"])
    world.publish(PUBLIC, skill("alpha", "squashed, and more"))  # dev still has its own text
    p = world.thrill("update", *where, *(["alpha"] if repo else []))
    assert p.returncode == 1 and "on dev" in copy.read_text(), p.out
    line = next(x for x in p.out.splitlines() if "is not on main yet" in x)
    command = line.split("from a branch: ")[1]
    world.ok(*shlex.split(command)[1:])
    assert "squashed, and more" in copy.read_text()


# --- "stopped before it finished" -------------------------------------------


def test_a_finished_update_at_the_same_commits_is_not_called_stopped(world: World) -> None:
    world.ok("update")
    (world.claude / "agents/scout.md").unlink()
    assert "Installed (1): role scout" in world.ok("update").out
    p = world.thrill("status")
    assert p.returncode == 0 and "stopped before it finished" not in p.out, p.out


def test_an_update_that_could_not_finish_at_the_same_commits_is_called_stopped(world: World) -> None:
    world.ok("update")
    (world.claude / "agents/scout.md").unlink()
    p = world.thrill("update", prelude=(
        "real = os.replace\n"
        "def full(a, b):\n"
        "    if str(b).endswith('scout.md'): raise OSError('no space left')\n"
        "    real(a, b)\n"
        "os.replace = full"))
    assert p.returncode == 2 and "Could not finish role scout" in p.out, p.out
    p = world.thrill("status")
    assert p.returncode == 1 and "stopped before it finished" in p.out, p.out


def test_the_hint_touches_only_the_source_the_copy_came_from(world: World) -> None:
    world.publish(PRIVATE, skill("secret"))
    held = world.git(world.work(PRIVATE), "rev-parse", "HEAD")
    world.ok("update")
    world.thrill("update", "--at", f"{PRIVATE}@{held}")
    world.publish(PRIVATE, skill("secret", "main v2"))
    world.publish(PUBLIC, skill("alpha", "on dev"), branch="dev")
    write(world.installed(), skill("alpha", "on dev")["skills/alpha/SKILL.md"])
    world.publish(PUBLIC, skill("alpha", "squashed, and more"))
    p = world.thrill("update")
    line = next(x for x in p.out.splitlines() if "is not on main yet" in x)
    assert "replace or remove every other thrill-skills copy that came from a branch: " in line, line
    world.thrill(*shlex.split(line.split("from a branch: ")[1])[1:])
    assert "squashed, and more" in world.installed().read_text()
    assert "v1" in world.installed("secret").read_text()
    assert world.record()["sources"][PRIVATE] == {
        "url": "https://github.com/thrillmade/private-skills", "commit": held, "held": True}


# --- 1 folder published in 2 spellings --------------------------------------


def publish_exactly(world: World, files: dict) -> None:
    """Commit paths as spelled, even where the work folder cannot hold them."""
    work = world.work(PUBLIC)
    for path, content in files.items():
        blob = write(world.base / "blob", content)
        sha = world.git(work, "hash-object", "-w", str(blob))
        world.git(work, "-c", "core.ignorecase=false", "update-index", "--add", "--cacheinfo", f"100644,{sha},{path}")
    world.git(work, "commit", "-q", "-m", "2 spellings")
    world.git(work, "push", "-q", "origin", "main")


@pytest.mark.parametrize("name", ["alpha", "beta"])  # installed already, and new
def test_2_spellings_of_1_folder_are_left_where_they_are_1_folder(world: World, name: str) -> None:
    world.ok("update")
    before = world.snapshot(world.claude / "skills")
    publish_exactly(world, {f"skills/{name}/SKILL.md": f"---\nname: {name}\n---\nv2\n",
                            f"skills/{name}/Refs/a.md": "a\n", f"skills/{name}/refs/b.md": "b\n"})
    if not folds_capitals(world.base):
        world.ok("update")
        assert under(world, name)["Refs/a.md"] == "a\n" and under(world, name)["refs/b.md"] == "b\n"
        world.ok("status")
        return
    for command in ("update", "update", "status"):
        p = world.thrill(command)
        assert p.returncode == 1, p.out
        assert p.out.count(f"skill {name}: this disk cannot hold it: it is published with both Refs and refs") == 1
        assert "Updated" not in p.out and "Out of date" not in p.out, p.out
        assert world.snapshot(world.claude / "skills") == before


# --- a refused address never shows its login ---------------------------------


@pytest.mark.parametrize("login", [f"x-access-token:{TOKEN}", f"x:pa ss{TOKEN}", f'x:pa"ss{TOKEN}',
                                   f"x:pa'ss{TOKEN}"])
def test_a_refused_address_is_printed_without_its_login(world: World, login: str) -> None:
    world.ok("update")
    config = world.home / ".gitconfig"
    rules = config.read_text().replace('[url "git@github.com:thrillmade/"]\n insteadOf = https://github.com/thrillmade/\n', "")
    quoted = login.replace('"', '\\"')
    config.write_text(rules + f'[url "https://{quoted}@example.com/"]\n insteadOf = https://github.com/\n')
    p = world.thrill("update")
    assert p.returncode == 2 and "https://example.com/thrillmade/thrill-skills, not at" in p.out, p.out
    assert TOKEN not in p.out
    assert TOKEN not in (world.claude / "thrill.json").read_text()
