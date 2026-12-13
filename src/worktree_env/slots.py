"""Slots: the fixed pool of names a project's checkouts are served under.

The main checkout is slot `main`. Other worktrees are `wt1` to `wt<slots>`, each in a directory
beside the main checkout named after it: `my-app` has `my-app-wt1`, `my-app-wt2` and so on. A
slot's host is `<slot>.<project>.<domain>`, registered in advance wherever a service needs exact
URLs, such as OAuth redirects.

A checkout laid out some other way, such as a slot of an agent worktree pool, can be given its
slot and the directory name `worktree-env new` would have given it.
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import final

from worktree_env.config import Invalid

MAIN = "main"


def numbered(n: int) -> str:
    return f"wt{n}"


def slot_of(path: Path, main: Path, slots: int) -> str | None:
    """The slot of the checkout at path, or None if it's outside the pool."""
    if path == main:
        return MAIN
    if path.parent != main.parent:
        return None
    match = re.fullmatch(re.escape(main.name) + r"-wt([1-9][0-9]*)", path.name)
    if match is None or int(match[1]) > slots:
        return None
    return numbered(int(match[1]))


@final
@dataclass(frozen=True)
class Placement:
    """The slot a checkout is given, and the directory name its {dir} stands for."""

    slot: str
    directory: str


def given(slot: str | None, directory: str | None, slots: int) -> Placement | Invalid | None:
    """The placement given on the command line, or None when neither part is given, so the
    checkout's own path places it."""
    if slot is None and directory is None:
        return None
    if slot is None or directory is None:
        return Invalid(
            "Give --slot and --dir together.",
            "--dir is the directory name `worktree-env new` would give the slot: <main>-wt<n>.",
        )
    if slot != MAIN and slot not in {numbered(n) for n in range(1, slots + 1)}:
        return Invalid(f"{slot} isn't a slot.", f"Slots are main and wt1 to wt{slots}.")
    if directory in ("", ".", "..") or "/" in directory:
        return Invalid(
            f"--dir must be a directory's name, without a path: {directory!r} isn't one."
        )
    return Placement(slot, directory)


def path_for(slot: str, main: Path) -> Path:
    return main if slot == MAIN else main.parent / f"{main.name}-{slot}"


def lowest_free(used: set[str], slots: int) -> str | None:
    """The slot a new worktree takes, or None when all are in use."""
    return next((numbered(n) for n in range(1, slots + 1) if numbered(n) not in used), None)


def host(slot: str, project: str, domain: str) -> str:
    return f"{slot}.{project}.{domain}"
