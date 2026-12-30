from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog, QFrame, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget
)

from models.settings import create_user, get_settings, verify_login
from ui import animations, theme
from ui.i18n import tr

STYLE = """
QDialog { background-color: #f8fafc; }
QFrame#header { background-color: #0f172a; }
QLabel#hotel { color: white; font-size: 26px; font-weight: bold; }
QLabel#subtitle { color: #a7f3d0; font-size: 13px; }
QLabel { color: #334155; font-size: 13px; font-weight: bold; }
QLabel#error { color: #dc2626; font-weight: normal; }
QLineEdit {
    background-color: white; color: #1e293b; border: 1px solid #cbd5e1;
    border-radius: 8px; padding: 0 12px; font-size: 14px;
}
QLineEdit:focus { border: 2px solid #059669; }
QPushButton {
    background-color: #059669; color: white; border: none;
    border-radius: 8px; font-size: 14px; font-weight: bold;
}
QPushButton:hover { background-color: #047857; }
QPushButton#link { background: transparent; color: #059669; }
QPushButton#link:hover { text-decoration: underline; }
QLabel#error[ok="true"] { color: #047857; }
"""


class LoginDialog(QDialog):

    def __init__(self):
        super().__init__()
        self.setWindowTitle(tr("Giriş Yap"))
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setStyleSheet(theme.css(STYLE))

        header = QFrame(objectName="header")
        top = QVBoxLayout(header)
        top.setContentsMargins(20, 28, 20, 28)
        for name, text in (
            ("hotel", get_settings().get("hotel_name", "RESERVO")),
            ("subtitle", tr("Otel Rezervasyon Sistemi"))
        ):
            label = QLabel(text, objectName=name, alignment=Qt.AlignCenter)
            label.setWordWrap(True)
            top.addWidget(label)

        self.user = None
        self.error = QLabel(objectName="error", alignment=Qt.AlignCenter)
        self.error.setWordWrap(True)
        self.error.setMinimumHeight(36)

        self.sign_in, (self.username, self.password) = self.page(
            ("Kullanıcı Adı", "Şifre"), "Giriş Yap", self.login,
            "Hesap Oluştur", lambda: self.show_page(True)
        )
        self.sign_up, self.new_fields = self.page(
            ("Kullanıcı Adı", "Şifre", "Şifre (Tekrar)", "Yönetici Şifresi"),
            "Hesap Oluştur", self.register,
            "Girişe Dön", lambda: self.show_page(False)
        )
        self.sign_up.hide()

        self.body = QVBoxLayout()
        self.body.setContentsMargins(36, 24, 36, 24)
        for widget in (self.error, self.sign_in, self.sign_up):
            self.body.addWidget(widget)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(header)
        layout.addLayout(self.body)
        layout.setSizeConstraint(QVBoxLayout.SetFixedSize)
        header.setFixedWidth(380)
        self.username.setFocus()

    # Alanlar, ana düğme ve diğer sayfaya geçiş bağlantısı
    def page(self, names, action_text, action, link_text, link_action):
        page = QWidget()
        form = QVBoxLayout(page)
        form.setContentsMargins(0, 0, 0, 0)
        form.setSpacing(8)
        fields = []

        for name in names:
            field = QLineEdit()
            field.setMinimumHeight(42)
            field.setPlaceholderText(tr(name))
            if name != "Kullanıcı Adı":
                field.setEchoMode(QLineEdit.Password)
            field.returnPressed.connect(action)
            form.addWidget(QLabel(tr(name)))
            form.addWidget(field)
            form.addSpacing(6)
            fields.append(field)

        for text, slot, kind in (
            (action_text, action, ""), (link_text, link_action, "link")
        ):
            button = QPushButton(tr(text), objectName=kind)
            button.setMinimumHeight(44 if not kind else 30)
            button.setCursor(Qt.PointingHandCursor)
            button.setAutoDefault(False)
            button.clicked.connect(lambda _, s=slot: s())
            form.addWidget(button)

        return page, fields

    def show_page(self, signing_up):

        def change():
            self.sign_in.setVisible(not signing_up)
            self.sign_up.setVisible(signing_up)
            self.message("")
            self.adjustSize()

        change()
        for field in self.new_fields:
            field.clear()
        (self.new_fields[0] if signing_up else self.username).setFocus()
        animations.fade_in(self)

    def message(self, text, ok=False):
        self.error.setText(tr(text))
        self.error.setProperty("ok", ok)
        self.error.style().unpolish(self.error)
        self.error.style().polish(self.error)

    def login(self):
        username = self.username.text().strip()

        if verify_login(username, self.password.text().strip()):
            self.user = username
            self.accept()
            return

        self.message("Kullanıcı adı veya şifre yanlış.")
        self.password.clear()
        self.password.setFocus()

    def register(self):
        values = [field.text().strip() for field in self.new_fields]
        success, text = create_user(*values)

        if not success:
            self.message(text)
            return

        self.show_page(False)
        self.username.setText(values[0])
        self.password.clear()
        self.password.setFocus()
        self.message(text, ok=True)
