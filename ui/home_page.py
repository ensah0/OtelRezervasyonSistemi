from datetime import datetime, timedelta

from PyQt5.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QTableWidgetItem,
    QPushButton
)

from models.reservation import get_all_reservations, get_today_summary
from ui.i18n import format_date, tr, tr_value


class HomePage:

    def __init__(self, ui):
        self.ui = ui
        self.on_view = lambda reservation_id: None

        self.setup_table()
        self.load_recent_reservations()

    def setup_table(self):

        self.ui.tblLast7Reservations.setColumnCount(6)

        self.retranslate()

        header = self.ui.tblLast7Reservations.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)

        self.ui.tblLast7Reservations.verticalHeader().setVisible(False)
        self.ui.tblLast7Reservations.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

    # Sütun başlıklarını etkin dilde yaz
    def retranslate(self):

        self.ui.tblLast7Reservations.setHorizontalHeaderLabels([
            tr("Rezervasyon"),
            tr("Müşteri"),
            tr("Oda"),
            tr("Tarih Aralığı"),
            tr("Durum"),
            tr("Hızlı İşlem")
        ])

    # Bugün yapılacak girişler ve çıkışlar
    def show_today(self):

        summary = get_today_summary()

        text = tr("Bugün beklenen giriş: {}  •  Bugün çıkış: {}").format(
            summary["arrivals"], summary["departures"]
        )

        if summary["overdue"]:
            text += "  •  " + tr("Geciken çıkış: {}").format(summary["overdue"])

        if summary["noshow"]:
            text += "  •  " + tr("Gelmeyen: {}").format(summary["noshow"])

        self.ui.lblWelcomeDescription.setText(text)

    def load_recent_reservations(self):

        self.show_today()

        reservations = get_all_reservations()

        self.ui.tblLast7Reservations.setRowCount(0)

        # Konaklaması son 7 güne (bugün dahil) denk gelenler
        today = datetime.now().date()
        first = str(today - timedelta(days=7))

        recent_reservations = sorted(
            (
                r for r in reservations
                if r.get("check_in", "") <= str(today)
                and r.get("check_out", "") >= first
            ),
            key=lambda r: r.get("check_in", ""),
            reverse=True
        )

        for reservation in recent_reservations:

            row = self.ui.tblLast7Reservations.rowCount()

            self.ui.tblLast7Reservations.insertRow(row)

            reservation_id = str(reservation["_id"])

            values = [
                reservation_id[-6:].upper(),
                reservation.get("customer_name", ""),
                reservation.get("room_number", ""),
                f'{format_date(reservation.get("check_in", ""))} - '
                f'{format_date(reservation.get("check_out", ""))}',
                tr_value(reservation.get("status", ""))
            ]

            for column, value in enumerate(values):

                self.ui.tblLast7Reservations.setItem(
                    row,
                    column,
                    QTableWidgetItem(str(value))
                )

            button = QPushButton(tr("Görüntüle"))

            button.clicked.connect(
                lambda _, rid=reservation_id: self.on_view(rid)
            )

            self.ui.tblLast7Reservations.setCellWidget(
                row,
                5,
                button
            )
