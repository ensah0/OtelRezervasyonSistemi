from datetime import datetime

from PyQt5.QtCore import QPoint, Qt, QTimer
from PyQt5.QtWidgets import (
    QDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout
)

from ui.i18n import tr

AVATAR = ("background: #334155; color: #34d399; border-radius: 20px;"
          "font-size: 15px; font-weight: bold;")


def initials(name):
    words = name.replace(".", " ").replace("_", " ").split()
    text = words[0][0] + words[-1][0] if len(words) > 1 else name[:2]
    return text.upper()


def label(text, style):
    widget = QLabel(text)
    widget.setStyleSheet(f"background: transparent; border: none; {style}")
    widget.setAttribute(Qt.WA_TransparentForMouseEvents)
    return widget


def avatar(name):
    widget = label(initials(name), "")
    widget.setStyleSheet(AVATAR)
    widget.setFixedSize(40, 40)
    widget.setAlignment(Qt.AlignCenter)
    return widget


def identity(name, role):
    """Avatar, kullanıcı adı ve rol satırı."""
    row = QHBoxLayout()
    row.setSpacing(10)
    texts = QVBoxLayout()
    texts.setSpacing(1)
    picture = avatar(name)
    title = label(name, "color: white; font-size: 14px; font-weight: bold;")
    texts.addWidget(title)
    subtitle = label(role, "color: #94a3b8; font-size: 12px;")
    texts.addWidget(subtitle)
    row.addWidget(picture)
    row.addLayout(texts, 1)
    return row, picture, title, subtitle


# Sol alttaki hesap kartı
class UserCard(QPushButton):

    def __init__(self, username, role, on_logout, on_quit):
        super().__init__()
        self.username = username   # güncel adı döndüren fonksiyon
        self.role = role
        self.on_logout = on_logout
        self.on_quit = on_quit
        self.since = datetime.now()

        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(62)
        self.setStyleSheet(
            "QPushButton { background: transparent; border: none;"
            "border-top: 1px solid #1e293b; }"
            "QPushButton:hover { background: #1e293b; border-radius: 8px; }"
        )

        row, self.picture, self.title, self.subtitle = identity(
            username(), role()
        )
        row.setContentsMargins(8, 8, 8, 8)
        row.addWidget(label("●", "color: #10b981; font-size: 16px;"))
        self.setLayout(row)
        self.clicked.connect(self.open_panel)

    def refresh(self):
        self.title.setText(self.username())
        self.picture.setText(initials(self.username()))
        self.subtitle.setText(self.role())

    def panel(self):
        panel = QDialog(self.window(), Qt.Popup)
        panel.setAttribute(Qt.WA_DeleteOnClose)
        panel.setStyleSheet(
            "QDialog { background: #0f172a; border: 1px solid #334155; }"
            "QPushButton { background: #1e293b; color: white; border: none;"
            "border-radius: 8px; padding: 10px; font-weight: bold; }"
            "QPushButton:hover { background: #334155; }"
            "QPushButton#logout { background: #dc2626; }"
            "QPushButton#logout:hover { background: #b91c1c; }"
        )
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)
        layout.addLayout(identity(self.username(), self.role())[0])

        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet("background: #334155;")
        layout.addWidget(line)

        for text in (
            f"<span style='color:#10b981'>●</span> {tr('Çevrimiçi')}",
            f"{tr('Oturum açılışı')}: {self.since:%d.%m.%Y %H:%M}"
        ):
            layout.addWidget(label(text, "color: #cbd5e1; font-size: 12px;"))

        for name, text, action in (
            ("logout", "Hesaptan Çıkış Yap", self.on_logout),
            ("quit", "Uygulamayı Kapat", self.on_quit)
        ):
            button = QPushButton(tr(text), objectName=name)
            button.setCursor(Qt.PointingHandCursor)
            button.setAutoDefault(False)
            # Önce panel kapanır, sonra işlem çalışır
            button.clicked.connect(
                lambda _, a=action: (panel.close(), QTimer.singleShot(0, a))
            )
            layout.addWidget(button)

        panel.setMinimumWidth(250)
        return panel

    def open_panel(self):
        panel = self.panel()
        panel.adjustSize()
        # Panel kartın hemen üstünde açılır
        panel.move(self.mapToGlobal(QPoint(0, -panel.height() - 6)))
        panel.show()
