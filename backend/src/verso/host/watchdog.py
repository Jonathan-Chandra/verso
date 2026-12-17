import os
import sys


def exit_when_parent_dies() -> None:
    sys.stdin.read()
    os._exit(0);