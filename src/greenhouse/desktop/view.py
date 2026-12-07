"""The greenhouse on the desktop: the wide layout drawn to fit, and clicks passed on.

The drawing is shared with the phone (:mod:`greenhouse.drawing.draw`). Clicks
are passed on as a stand or a supply (right-click: put down what's in hand).
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QMouseEvent, QPainter, QPaintEvent
from PySide6.QtWidgets import QSizePolicy, QWidget
from sketchkit.fit import Fit
from sketchkit.qt.sketch import MARGIN, QtSketch

from greenhouse.drawing.draw import draw
from greenhouse.drawing.layout import WIDE, Tool
from greenhouse.greenhouse import Greenhouse
from greenhouse.host import GreenhouseHost


class GreenhouseView(QWidget):
    """The greenhouse, drawn to fit."""

    stand_clicked = Signal(int, bool)
    """A stand was clicked: its index, and whether with the second button."""
    tool_clicked = Signal(str)
    """A supply on the bench was clicked: its key."""
    put_down = Signal()
    """The second button was clicked away from the stands: put down what's in hand."""

    def __init__(self, host: GreenhouseHost, parent: QWidget | None = None) -> None:
        """Make an empty view; :meth:`show_greenhouse` fills it."""
        super().__init__(parent)
        self.host = host
        self.greenhouse: Greenhouse | None = None
        self.level = 1
        self.selected: int | None = None
        self.held: Tool | None = None
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(480, 360)

    def show_greenhouse(self, greenhouse: Greenhouse, level: int) -> None:
        """Draw ``greenhouse`` at the gardener's ``level``."""
        self.greenhouse = greenhouse
        self.level = level
        self.update()

    def fit(self) -> Fit:
        """Return how the greenhouse's units sit on the view."""
        return Fit.of(WIDE.width, WIDE.height, self.width(), self.height(), MARGIN)

    # ----- input -----

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802 - Qt's name
        """Pass on a click on a stand or a supply."""
        self.setFocus()
        at = self.fit().to_game(event.position().x(), event.position().y())
        alt = event.button() == Qt.MouseButton.RightButton
        index = WIDE.stand_at(at.x, at.y)
        tool = WIDE.tool_at(at.x, at.y)
        if index is not None:
            self.stand_clicked.emit(index, alt)
        elif tool is not None and not alt:
            self.tool_clicked.emit(tool.key)
        elif alt:
            self.put_down.emit()

    # ----- drawing -----

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802 - Qt's name
        """Draw the greenhouse (the drawing is shared: :mod:`greenhouse.drawing.draw`)."""
        del event
        if self.greenhouse is None:
            return
        painter = QPainter(self)
        try:
            sketch = QtSketch(painter, self.fit(), self.host.colours)
            draw(
                sketch,
                self.greenhouse,
                WIDE,
                selected=self.selected,
                held=self.held,
                level=self.level,
            )
        finally:
            painter.end()
