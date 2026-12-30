from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QPushButton, QGridLayout
)
from PyQt5.QtGui import QPainter, QColor, QFont
from PyQt5.QtCore import Qt, QRectF, pyqtSignal

from ui import theme
from ui.animations import animate
from ui.i18n import tr, tr_value


class DonutChart(QWidget):

    def __init__(self, available, occupied, cleaning, maintenance):
        super().__init__()

        self.values = [
            available,
            occupied,
            cleaning,
            maintenance
        ]

        self.colors = [
            QColor("#16A34A"),
            QColor("#DC2626"),
            QColor("#D97706"),
            QColor("#64748B")
        ]

        self.setFixedSize(220, 190)
        self.progress = 1.0
        self.anim = None

    # Grafik her göründüğünde dilimler dolarak çizilir
    def showEvent(self, event):

        if self.anim:
            self.anim.stop()
        self.progress = 0.0
        self.anim = animate(self, 900, self.set_progress)
        super().showEvent(event)

    def set_progress(self, value):

        self.progress = value
        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        total = sum(self.values)

        if total == 0:
            painter.end()
            return

        rect = QRectF(30, 5, 160, 160)

        start_angle = 90 * 16

        for value, color in zip(self.values, self.colors):

            if value == 0:
                continue

            angle = int(value / total * 360 * 16 * self.progress)

            painter.setBrush(color)
            painter.setPen(Qt.NoPen)

            painter.drawPie(rect, start_angle, angle)

            start_angle += angle

        # Grafiğin ortasını zemin rengiyle doldur
        painter.setBrush(QColor(theme.color("#FFFFFF")))
        painter.drawEllipse(QRectF(72, 47, 76, 76))

        # Doluluk yüzdesi
        occupied_percentage = round(
            self.values[1] / total * 100
        )

        painter.setPen(QColor(theme.color("#26364A", text=True)))
        painter.setFont(QFont("Arial", 16, QFont.Bold))

        painter.drawText(
            QRectF(72, 65, 76, 25),
            Qt.AlignCenter,
            tr("%{}").format(occupied_percentage)
        )

        painter.setFont(QFont("Arial", 8))

        painter.drawText(
            QRectF(72, 88, 76, 20),
            Qt.AlignCenter,
            tr("{} ODA").format(total)
        )

        painter.end()


class RoomChart(QWidget):

    manage_rooms_clicked = pyqtSignal()

    def __init__(
        self,
        empty_rooms=12,
        occupied_rooms=8,
        cleaning_rooms=0,
        maintenance_rooms=0,
        parent=None
    ):
        super().__init__(parent)

        self.values = [
            empty_rooms,
            occupied_rooms,
            cleaning_rooms,
            maintenance_rooms
        ]

        self.colors = [
            "#16A34A",
            "#DC2626",
            "#D97706",
            "#64748B"
        ]

        self.names = [
            "Müsait",
            "Dolu",
            "Temizlikte",
            "Bakımda"
        ]

        self.setup_ui()

    def setup_ui(self):
        self.setMinimumHeight(430)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(12)

        # Başlık
        title = QLabel(tr("Oda Durum Dağılımı"))
        title.setStyleSheet(theme.css("""
            font-size: 17px;
            font-weight: bold;
            color: #26364A;
        """))

        main_layout.addWidget(title)

        total = sum(self.values)

        description = QLabel(
            tr("Toplam {} oda • Doluluk durumunu takip edin").format(total)
        )

        description.setStyleSheet(theme.css("""
            font-size: 11px;
            color: #7B8794;
        """))

        main_layout.addWidget(description)

        # Pasta grafiği
        chart = DonutChart(*self.values)

        main_layout.addWidget(
            chart,
            alignment=Qt.AlignCenter
        )

        # Durum kartları
        grid = QGridLayout()
        grid.setSpacing(8)

        for index in range(4):

            value = self.values[index]

            percentage = (
                round(value / total * 100)
                if total > 0 else 0
            )

            card = QFrame()
            card.setFixedHeight(38)
            card.setStyleSheet(theme.css("""
                QFrame {
                    background-color: #F8FAFC;
                    border: 1px solid #E2E8F0;
                    border-radius: 9px;
                }
            """))

            card_layout = QHBoxLayout(card)
            card_layout.setContentsMargins(8, 7, 8, 7)

            name_label = QLabel(
                f"●  {tr_value(self.names[index])}"
            )

            name_label.setStyleSheet(theme.css(f"""
                color: {self.colors[index]};
                font-size: 11px;
                font-weight: bold;
                border: none;
            """))

            value_label = QLabel(
                f"{value}  (" + tr("%{}").format(percentage) + ")"
            )

            value_label.setStyleSheet(theme.css("""
                color: #26364A;
                font-size: 11px;
                font-weight: bold;
                border: none;
            """))

            card_layout.addWidget(name_label)
            card_layout.addStretch()
            card_layout.addWidget(value_label)

            grid.addWidget(
                card,
                index // 2,
                index % 2
            )

        main_layout.addLayout(grid)

        # Oda yönetimi butonu
        btn_manage = QPushButton(tr("Tüm Odaları Yönet  →"))

        btn_manage.setFixedHeight(38)

        btn_manage.setCursor(Qt.PointingHandCursor)

        btn_manage.setStyleSheet(theme.css("""
            QPushButton {
                background-color: #ECFDF5;
                color: #059669;
                border: none;
                border-radius: 8px;
                padding: 10px;
                font-size: 12px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #D1FAE5;
            }
        """))

        btn_manage.clicked.connect(
            self.manage_rooms_clicked.emit
        )

        main_layout.addWidget(btn_manage)
