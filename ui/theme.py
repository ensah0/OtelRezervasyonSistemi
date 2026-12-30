import colorsys
import re

from PyQt5.QtGui import QColor, QPalette
from PyQt5.QtWidgets import QApplication, QWidget

dark = False
_sheets = []   # [widget, özgün stil, son yazılan]


def color(value, text=False):
    if not dark:
        return value
    c = QColor(value)
    h, l, s = colorsys.rgb_to_hls(c.redF(), c.greenF(), c.blueF())
    if text and l < 0.55:
        l = max(0.75, 1 - l)
    elif not text and l > 0.75:
        l = 1 - l * 0.86
    else:
        return value
    r, g, b = colorsys.hls_to_rgb(h, l, s * 0.7)
    return QColor.fromRgbF(r, g, b).name()


def css(sheet):
    def convert(m):
        is_text = m.group(1).strip().lower() == "color"
        value = re.sub(
            r"#[0-9a-fA-F]{6}\b|\bwhite\b",
            lambda c: color(c.group(0), is_text), m.group(2)
        )
        return f"{m.group(1)}:{value}"

    return re.sub(r"([-\w ]+):([^;{}]+)", convert, sheet) if dark else sheet


def register(root):
    for w in [root] + root.findChildren(QWidget):
        if w.styleSheet():
            _sheets.append([w, w.styleSheet(), w.styleSheet()])


def apply(name):
    global dark
    dark = name == "Koyu"
    app = QApplication.instance()
    palette = QPalette(app.style().standardPalette())
    if dark:
        for role, value in (
            ("Window", "#0f172a"), ("Base", "#1e293b"),
            ("AlternateBase", "#263449"), ("Button", "#334155"),
            ("WindowText", "#e2e8f0"), ("Text", "#e2e8f0"),
            ("ButtonText", "#e2e8f0")
        ):
            palette.setColor(getattr(QPalette, role), QColor(value))
    app.setPalette(palette)

    for entry in _sheets:
        widget, original, last = entry
        if widget.styleSheet() == last:
            entry[2] = css(original)
            widget.setStyleSheet(entry[2])
