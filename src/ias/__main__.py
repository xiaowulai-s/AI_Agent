"""python -m ias 入口。"""

from __future__ import annotations

import sys

from ias.interface.cli import app


def main() -> int:
    app()
    return 0


if __name__ == "__main__":
    sys.exit(main())
