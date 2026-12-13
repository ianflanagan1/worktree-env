"""`worktree-env configure`: set this checkout's .env for its slot."""

import argparse
from typing import final

from cli_kit import cli
from cli_kit.outcome import Done, NothingToDo, Precondition

from worktree_env import context, envfile, settings, slots
from worktree_env.config import Invalid
from worktree_env.context import Context
from worktree_env.slots import Placement

_DESCRIPTION = """\
Sets the variables in this checkout's .env file for its slot: its URL, its compose project and
whatever else the project's .config/ianf-worktree-env.toml lists. Every other line is kept. Run it
once in the main checkout; `worktree-env new` runs it for each new worktree.

A checkout that isn't laid out as <main>-wt<n> beside the main checkout, such as a slot of an
agent worktree pool, is given its slot with --slot and, with --dir, the directory name
`worktree-env new` would have given it, which {dir} then stands for:
`worktree-env configure --slot wt3 --dir my-app-wt3`. Give both or neither.
"""


@final
class _Arguments(argparse.Namespace):
    slot: str | None = None
    directory: str | None = None


def register(subparsers: cli.Subparsers) -> None:
    parser = subparsers.add_command(
        "configure",
        "set this checkout's .env for its slot",
        _DESCRIPTION,
        _Arguments,
        lambda args: configure(context.load(), args.slot, args.directory),
    )
    _ = parser.add_argument("--slot", help="the slot to set it for, such as wt3, wherever it is")
    _ = parser.add_argument(
        "--dir",
        dest="directory",
        help="the directory name {dir} stands for, such as my-app-wt3; given with --slot",
    )


def configure(ctx: Context, slot: str | None, directory: str | None) -> Done | NothingToDo:
    placement = _placement(ctx, slot, directory)
    slot = placement.slot
    path = ctx.here / ctx.project.env_file
    if not path.is_file():
        raise Precondition(f"No {ctx.project.env_file} in {ctx.here}.", "Create it first.")
    text = path.read_text()
    values = settings.values(ctx.project, slot, ctx.machine.domain, placement.directory)
    updated = envfile.apply(text, values)
    if updated == text:
        return NothingToDo(f"{ctx.project.env_file} is already set for {slot}.")
    _ = path.write_text(updated)
    return Done(
        f"Set {ctx.project.env_file} for {slot}.",
        f"https://{slots.host(slot, ctx.project.name, ctx.machine.domain)}",
        "Restart its stack for it to take effect.",
    )


def _placement(ctx: Context, slot: str | None, directory: str | None) -> Placement:
    """The slot and directory name given, or else those of the checkout's own path."""
    placement = slots.given(slot, directory, ctx.project.slots)
    if isinstance(placement, Invalid):
        raise Precondition(placement.message, *placement.details)
    if placement is not None:
        return placement
    own = ctx.slot_of(ctx.here)
    if own is None:
        raise Precondition(
            f"{ctx.here} isn't in a slot.",
            f"Slots are the main checkout and its siblings {ctx.main.name}-wt1 to"
            + f" {ctx.main.name}-wt{ctx.project.slots}.",
            "Give a checkout elsewhere its slot with --slot and --dir.",
        )
    return Placement(own, ctx.here.name)
