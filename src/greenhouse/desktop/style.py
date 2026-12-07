"""The desktop's look: a stylesheet from a theme's colours.

Widgets are marked by object name (``#pageTitle``, ``#faint``, ``#gardener``)
and buttons by kind (``secondary``), with :func:`set_kind`. The panel uses only
``#faint``, so an app that shows it gives it its own look.
"""

from __future__ import annotations

from PySide6.QtWidgets import QWidget
from sketchkit.palette import Palette, mix

SANS = '"Segoe UI", "Helvetica Neue", "DejaVu Sans", sans-serif'
SERIF = 'Georgia, "DejaVu Serif", serif'


def stylesheet(p: Palette) -> str:
    """Return the stylesheet for theme ``p``."""
    return f"""
    QWidget {{ font-family: {SANS}; font-size: 10pt; color: {p.text}; }}
    QMainWindow, QWidget#greenhouse {{ background: {p.bg}; }}
    QLabel#pageTitle {{ font-family: {SERIF}; font-size: 24pt; }}
    QLabel#faint {{ color: {p.faint}; font-size: 9pt; }}
    QLabel#gardener {{ color: {p.muted}; font-size: 9pt; }}
    QPushButton {{
        border-radius: 10px; padding: 8px 16px; font-weight: 600; border: 1px solid transparent;
    }}
    QPushButton:focus {{ border: 1px solid {mix(p.primary, p.surface, 0.4)}; }}
    QPushButton[kind="secondary"] {{ background: {p.primary_soft}; color: {p.primary}; }}
    QPushButton[kind="secondary"]:hover {{ background: {mix(p.primary_soft, p.primary, 0.12)}; }}
    QPushButton[size="small"] {{ padding: 5px 12px; font-size: 9pt; }}
    QMessageBox {{ background: {p.surface}; }}
    """


def set_kind(widget: QWidget, kind: str, size: str = "") -> None:
    """Mark ``widget`` with its ``kind`` (and ``size``) for the stylesheet to dress."""
    widget.setProperty("kind", kind)
    if size:
        widget.setProperty("size", size)
