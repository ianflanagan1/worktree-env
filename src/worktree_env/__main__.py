"""`worktree-env <command> ...`: each git worktree of a project in its own slot, with its own
HTTPS hostname and stack. With no command, `worktree-env list`."""

import sys

from cli_kit import cli

from worktree_env.commands import configure, new, rm
from worktree_env.commands import list as list_command


def main() -> int:
    """Runs the command named on the command line, or list when none is, and returns its exit
    status."""
    return cli.run(
        "worktree-env",
        "Gives each git worktree of a project its own slot: an HTTPS hostname, a .env file and a"
        + " stack.",
        [list_command, new, rm, configure],
        sys.argv[1:] or ["list"],
    )


if __name__ == "__main__":
    sys.exit(main())
