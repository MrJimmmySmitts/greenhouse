"""The greenhouse to tend on the desktop: the view, how to tend it, and looking every second.

Pick up a supply from the bench and click pots to use it on them (it stays in
hand until put down, so a row of pots can be watered in turn). With empty
hands, a click looks at a pot, or harvests it once it's ripe. The greenhouse
grows in real time, so the panel looks again every second while it's open.

The panel is all of it but the frame round it: the greenhouse's own window puts
a title and the gardener's level above it; an app (Number Go Up) puts its own
way back.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from greenhouse.desktop.view import GreenhouseView
from greenhouse.drawing.layout import tool_for
from greenhouse.greenhouse import HARVEST, Act
from greenhouse.host import GreenhouseHost
from greenhouse.words import CONTROLS, harvest_text

LOOK_MS = 1000


class GreenhousePanel(QWidget):
    """The greenhouse, full size, to tend; ``host`` gives it and does what's done."""

    def __init__(self, host: GreenhouseHost, parent: QWidget | None = None) -> None:
        """Build the panel (it looks at the greenhouse once :meth:`opened`)."""
        super().__init__(parent)
        self.host = host
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        self.view = GreenhouseView(host)
        layout.addWidget(self.view, 1)
        self.controls = QLabel(CONTROLS)
        self.controls.setObjectName("faint")
        self.controls.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.controls.setWordWrap(True)
        layout.addWidget(self.controls)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self.refresh)
        self.view.tool_clicked.connect(self.pick_up)
        self.view.stand_clicked.connect(self.use_on)
        self.view.put_down.connect(self.put_down)

    # ----- showing -----

    def opened(self) -> None:
        """Look at the greenhouse, keep looking while it's open, and take the keyboard."""
        self.refresh()
        self._timer.start(LOOK_MS)
        self.view.setFocus()

    @property
    def looking(self) -> bool:
        """Return whether it's looking at the greenhouse every second (while it's open)."""
        return self._timer.isActive()

    def closing(self) -> None:
        """Stop looking (the panel is leaving)."""
        self._timer.stop()

    def refresh(self) -> None:
        """Show the greenhouse as it is now."""
        greenhouse = self.host.state()
        if greenhouse is not None:
            self.view.show_greenhouse(greenhouse, self.host.level())

    # ----- tending -----

    def pick_up(self, key: str) -> None:
        """Pick up the supply ``key`` (or put it down if it's already in hand)."""
        held = self.view.held
        self.view.held = None if held is not None and held.key == key else tool_for(key)
        self.view.update()

    def put_down(self) -> None:
        """Put down what's in hand."""
        self.view.held = None
        self.view.update()

    def use_on(self, index: int, alt: bool) -> None:
        """Use what's in hand on stand ``index``; with empty hands, look at it or harvest it."""
        self.view.selected = index
        held = self.view.held
        if alt:
            self.put_down()
            return
        greenhouse = self.view.greenhouse
        if held is not None:
            self._do(held.act(index))
        elif greenhouse is not None and greenhouse.pots[index].ripe:
            crop = greenhouse.pots[index].crop
            if self._do(Act(HARVEST, index)) and crop is not None:
                self.host.say(harvest_text(crop))
        self.view.update()

    def _do(self, act: Act) -> bool:
        done = self.host.tend(act)  # (a refusal is said by the host)
        self.refresh()
        return done
