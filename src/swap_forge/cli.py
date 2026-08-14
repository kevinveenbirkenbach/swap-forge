import argparse
import sys
from subprocess import CalledProcessError

from swap_forge.core import (
    EXIT_COMMAND_FAILED,
    EXIT_MISSING_BINARY,
    MissingBinaryError,
    create_swap,
    detect_root_fs,
    get_swap_size,
    parse_size_to_mib,
    remove_swap,
    swap_path_for,
)


def build_parser():
    """Return the argument parser for the swap-forge command."""
    parser = argparse.ArgumentParser(description="SwapForge Python edition")
    parser.add_argument("size", help="Swapfile size (e.g. 2048M or 64G)")
    return parser


def main(argv=None):
    """Create or resize the system swapfile.

    Args:
        argv: Argument list, defaults to sys.argv[1:].

    Returns:
        Process exit code.
    """
    args = build_parser().parse_args(argv)

    try:
        new_size = parse_size_to_mib(args.size)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    try:
        fs = detect_root_fs()
        path = swap_path_for(fs)
        old_size = get_swap_size(path)

        if old_size == new_size and old_size > 0:
            print(
                f"Swapfile {path} already exists with correct size "
                f"({old_size} MiB). Skipping."
            )
            return 0

        if old_size > 0:
            print(
                f"Existing swapfile {path} has size {old_size} MiB, "
                f"expected {new_size} MiB. Recreating..."
            )
            remove_swap(path)

        create_swap(path, new_size, fs)
    except MissingBinaryError as error:
        print(f"Error: {error}", file=sys.stderr)
        return EXIT_MISSING_BINARY
    except CalledProcessError as error:
        command = error.cmd[0] if isinstance(error.cmd, list | tuple) else error.cmd
        print(
            f"Error: '{command}' failed with exit code {error.returncode}",
            file=sys.stderr,
        )
        return EXIT_COMMAND_FAILED

    print("Done.")
    return 0
