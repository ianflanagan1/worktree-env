"""Reading `git worktree list --porcelain`."""

from dataclasses import dataclass
from pathlib import Path
from typing import final


@final
@dataclass(frozen=True)
class Worktree:
    path: Path
    head: str
    branch: str | None  # None when detached


def parse(porcelain: str) -> list[Worktree]:
    worktrees: list[Worktree] = []
    for block in porcelain.strip().split("\n\n"):
        fields = {
            key: value for key, _, value in (line.partition(" ") for line in block.splitlines())
        }
        if "worktree" not in fields:
            continue
        branch = fields.get("branch")
        worktrees.append(
            Worktree(
                Path(fields["worktree"]),
                fields.get("HEAD", ""),
                branch.removeprefix("refs/heads/") if branch else None,
            )
        )
    return worktrees
