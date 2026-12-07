"""Starting the greenhouse on the desktop: ``python -m greenhouse`` (or ``Greenhouse.pyw``).

Option: ``--light`` for the light theme. The save is kept in
:func:`~greenhouse.save.save_dir` (``GREENHOUSE_HOME`` to try it with a throwaway
one).
"""

from __future__ import annotations

import argparse
import sys

from PySide6.QtWidgets import QApplication

from greenhouse.desktop.window import TITLE, GreenhouseWindow
from greenhouse.save import NAME, save_dir


def options(arguments: list[str]) -> argparse.Namespace:
    """Return the options in ``arguments``."""
    parser = argparse.ArgumentParser(prog="greenhouse", description=TITLE)
    parser.add_argument("--light", action="store_true", help="use the light theme")
    return parser.parse_args(arguments)


def main(arguments: list[str] | None = None) -> int:
    """Open the greenhouse's window and run until it's closed; return the exit status."""
    chosen = options(sys.argv[1:] if arguments is None else arguments)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setApplicationName(TITLE)
    window = GreenhouseWindow(save_dir() / NAME, light=chosen.light)
    window.show()
    return app.exec()
