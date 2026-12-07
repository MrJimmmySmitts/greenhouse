"""The greenhouse's window: its title, the gardener's level, the theme, and the panel.

The panel (the greenhouse to tend, looking every second) is
:class:`~greenhouse.desktop.panel.GreenhousePanel`; the save is kept by a
:class:`~greenhouse.keeper.Keeper`. What's said shows in the status bar.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QCloseEvent, QKeyEvent, QShowEvent
from PySide6.QtWidgets import QHBoxLayout, QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget

from greenhouse.desktop.panel import GreenhousePanel
from greenhouse.desktop.style import set_kind, stylesheet
from greenhouse.keeper import Keeper
from greenhouse.palette import DARK, LIGHT
from greenhouse.words import GARDENER_HELP, gardener_text

SAID_MS = 8000  # how long the status bar shows what's said
TITLE = "Greenhouse"


class GreenhouseWindow(QMainWindow):
    """The greenhouse, in a window of its own; the save is kept at ``path``."""

    def __init__(self, path: Path, *, light: bool = False) -> None:
        """Open the save at ``path`` and show the greenhouse."""
        super().__init__()
        self.setWindowTitle(TITLE)
        self.resize(1100, 860)
        self.statusBar()  # (the keeper may have something to say at once)
        self.keeper = Keeper(path, LIGHT if light else DARK, self.say)
        inside = QWidget()
        inside.setObjectName("greenhouse")
        layout = QVBoxLayout(inside)
        layout.setContentsMargins(20, 16, 20, 8)

        top = QHBoxLayout()
        top.setSpacing(14)
        title = QLabel(f"🌱 {TITLE}")
        title.setObjectName("pageTitle")
        top.addWidget(title)
        self.gardener = QLabel("")
        self.gardener.setObjectName("gardener")
        self.gardener.setToolTip(GARDENER_HELP)
        top.addWidget(self.gardener)
        top.addStretch(1)
        self.theme = QPushButton("")
        set_kind(self.theme, kind="secondary", size="small")
        self.theme.clicked.connect(lambda _checked=False: self.toggle_theme())
        top.addWidget(self.theme)
        layout.addLayout(top)

        self.panel = GreenhousePanel(self.keeper)
        self.panel.view.stand_clicked.connect(lambda *_: self.show_gardener())
        layout.addWidget(self.panel, 1)
        self.setCentralWidget(inside)
        self._restyle()
        self.show_gardener()

    def say(self, message: str) -> None:
        """Show ``message`` in the status bar for a while."""
        self.statusBar().showMessage(message, SAID_MS)

    def show_gardener(self) -> None:
        """Show the gardener's level and experience."""
        self.gardener.setText(gardener_text(self.keeper.progress))

    def toggle_theme(self) -> None:
        """Swap between the dark theme and the light one."""
        self.keeper.colours = DARK if self.keeper.colours is LIGHT else LIGHT
        self._restyle()

    def _restyle(self) -> None:
        colours = self.keeper.colours
        self.setStyleSheet(stylesheet(colours))
        self.theme.setText("Dark" if colours is LIGHT else "Light")
        self.theme.setToolTip(f"Use the {self.theme.text().lower()} theme")
        self.panel.view.update()

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802 - Qt's name
        """Close on Esc."""
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            event.accept()
        else:
            super().keyPressEvent(event)

    def showEvent(self, event: QShowEvent) -> None:  # noqa: N802 - Qt's name
        """Start looking at the greenhouse once the window shows."""
        super().showEvent(event)
        self.panel.opened()

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 - Qt's name
        """Stop looking as the window closes."""
        self.panel.closing()
        super().closeEvent(event)
