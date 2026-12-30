from PyQt5.QtCore import (
    QEasingCurve, QEvent, QObject, QPoint, QPointF, QPropertyAnimation,
    QRect, QRectF, Qt, QVariantAnimation
)
from PyQt5.QtGui import QColor, QPainter, QPainterPath
from PyQt5.QtWidgets import QAbstractButton, QDialog, QWidget


def animate(parent, duration, on_value, on_done=None,
            curve=QEasingCurve.OutCubic):
    anim = QVariantAnimation(parent)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setDuration(duration)
    anim.setEasingCurve(curve)
    anim.valueChanged.connect(on_value)
    if on_done:
        anim.finished.connect(on_done)
    anim.start()
    return anim


class _Overlay(QWidget):

    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.progress = 0.0

    def set_progress(self, value):
        self.progress = value
        self.update()

    def start(self, duration):
        self.show()
        self.raise_()
        animate(self, duration, self.set_progress, self.finish)

    def finish(self):
        self.hide()
        self.deleteLater()


# Eski görüntüden yeni görüntüye yumuşak geçiş
class _Transition(_Overlay):

    def __init__(self, parent, old, new, slide):
        super().__init__(parent)
        self.old, self.new, self.slide = old, new, slide
        self.setGeometry(parent.rect())

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(0, 0, self.old)
        painter.setOpacity(self.progress)
        painter.drawPixmap(
            QPointF((1 - self.progress) * self.slide, 0), self.new
        )


# change() çağrısının ekranda yaptığı değişikliği animasyonla gösterir
def transition(window, target, change, slide=40, duration=280):
    for old_overlay in target.findChildren(QWidget, "transition"):
        old_overlay.setObjectName("")
        old_overlay.finish()

    if not window.isVisible():
        change()
        return

    def snapshot():
        return window.grab(
            QRect(target.mapTo(window, QPoint(0, 0)), target.size())
        )

    old = snapshot()
    change()
    overlay = _Transition(target, old, snapshot(), slide)
    overlay.setObjectName("transition")
    overlay.start(duration)


# Tıklanan noktadan yayılan dalga
class _Ripple(_Overlay):

    def __init__(self, button, center):
        super().__init__(button)
        self.center = center
        self.setGeometry(button.rect())

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(self.rect()), 8, 8)
        painter.setClipPath(clip)
        painter.setPen(Qt.NoPen)
        # Açık ve koyu düğmelerin ikisinde de görünen gri ton
        painter.setBrush(QColor(128, 128, 128, int(110 * (1 - self.progress))))
        radius = self.progress * (self.width() + self.height())
        painter.drawEllipse(QPointF(self.center), radius, radius)


class _Effects(QObject):

    def eventFilter(self, obj, event):
        kind = event.type()
        if (kind == QEvent.MouseButtonPress and event.button() == Qt.LeftButton
                and isinstance(obj, QAbstractButton) and obj.isEnabled()):
            _Ripple(obj, event.pos()).start(450)
        elif kind == QEvent.Show and isinstance(obj, QDialog):
            fade_in(obj)
        return False


# Pencereyi saydamdan görünüre getirir
def fade_in(window, duration=250):
    anim = QPropertyAnimation(window, b"windowOpacity", window)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setDuration(duration)
    anim.start(QPropertyAnimation.DeleteWhenStopped)


def install(app):
    app.setEffectEnabled(Qt.UI_AnimateCombo, True)
    app.setEffectEnabled(Qt.UI_FadeMenu, True)
    app.setEffectEnabled(Qt.UI_FadeTooltip, True)
    app._effects = _Effects(app)
    app.installEventFilter(app._effects)
