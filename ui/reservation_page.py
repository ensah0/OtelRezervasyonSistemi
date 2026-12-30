from PyQt5.QtCore import QDate, Qt
from PyQt5.QtWidgets import (
    QHeaderView,
    QTableWidgetItem,
    QMessageBox,
    QAbstractItemView
)

from models.reservation import (
    COMPLETED,
    STAYING,
    WAITING,
    add_reservation,
    cancel_reservation,
    check_in_guest,
    check_out_guest,
    delete_reservation,
    get_all_reservations,
    get_bill,
    get_nightly_price,
    get_reservation,
    update_reservation
)
from ui.booking_form import (
    date_text, fill_customers, fill_rooms, follow_check_in,
    price_text, reset_dates, selected_customer
)
from ui.currency import money
from ui.i18n import fold, format_date, tr, tr_value


class ReservationPage:

    def __init__(self, ui):

        self.ui = ui
        self.selected = None
        self.rooms = {}
        self.loading = False
        self.on_change = lambda: None

        self.table = self.ui.tableReservations

        self.setup_table()
        self.connect_signals()
        self.load_reservations()
        self.clear_form()

    # Tablo ayarları
    def setup_table(self):

        self.table.setColumnCount(9)
        self.retranslate()

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(8, QHeaderView.Stretch)

        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)

        self.table.itemSelectionChanged.connect(self.select_reservation)

    # Sütun başlıklarını etkin dilde yaz
    def retranslate(self):

        self.table.setHorizontalHeaderLabels([
            tr("No"),
            tr("Müşteri"),
            tr("Oda"),
            tr("Kişi"),
            tr("Giriş"),
            tr("Çıkış"),
            tr("Tutar"),
            tr("Durum"),
            tr("Not")
        ])

    def connect_signals(self):

        self.ui.btnAddReservation_2.clicked.connect(self.add)
        self.ui.btnUpdateReservation_2.clicked.connect(self.update)
        self.ui.btnDeleteReservation_2.clicked.connect(self.delete)
        self.ui.btnClearReservation_2.clicked.connect(self.clear_form)
        self.ui.btnCheckIn.clicked.connect(self.check_in)
        self.ui.btnCheckOut.clicked.connect(self.check_out)
        self.ui.btnCancelReservation.clicked.connect(self.cancel)

        self.ui.txtSearchReservation.textChanged.connect(self.search)

        self.ui.dateCheckIn.dateChanged.connect(self.stay_changed)
        self.ui.dateCheckOut.dateChanged.connect(self.stay_changed)
        self.ui.spinGuestCount.valueChanged.connect(self.stay_changed)
        self.ui.cmbReservationRoom.currentIndexChanged.connect(
            self.show_total
        )

    # Rezervasyonları tabloya yükle
    def load_reservations(self):

        # Arama kutusu doluysa süzgeç korunur
        self.search(self.ui.txtSearchReservation.text())
        self.on_change()

    # Verilen rezervasyonları tabloya yaz
    def fill_table(self, reservations):

        self.table.setRowCount(0)

        for reservation in reservations:

            row = self.table.rowCount()
            self.table.insertRow(row)

            reservation_id = str(reservation["_id"])

            values = [
                reservation_id[-6:].upper(),
                reservation.get("customer_name", ""),
                reservation.get("room_number", ""),
                reservation.get("guest_count", 1),
                format_date(reservation.get("check_in", "")),
                format_date(reservation.get("check_out", "")),
                money(reservation.get("total_price", 0)),
                tr_value(reservation.get("status", "")),
                reservation.get("note", "")
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value))

                if column == 0:
                    item.setData(Qt.UserRole, reservation_id)

                self.table.setItem(row, column, item)

    # Rezervasyon arama
    def search(self, text):

        text = fold(text)

        self.fill_table([
            r for r in get_all_reservations()
            if text in fold(" ".join([
                str(r["_id"])[-6:],
                str(r.get("customer_name", "")),
                str(r.get("room_number", "")),
                tr_value(r.get("status", "")),
                str(r.get("note", ""))
            ]))
        ])

    # Tarih veya kişi sayısı değişince uygun odaları yenile
    def stay_changed(self):

        if self.loading:
            return

        self.loading = True
        follow_check_in(self.ui)
        self.loading = False

        self.load_rooms()

    def load_rooms(self):

        self.rooms = fill_rooms(
            self.ui,
            self.ui.cmbReservationRoom,
            self.selected["_id"] if self.selected else None
        )
        self.show_total()

    # Formdaki seçime göre tutarı göster
    def show_total(self):

        number = self.ui.cmbReservationRoom.currentData()

        if self.selected and number == self.selected.get("room_number"):
            # Oda değişmedikçe anlaşılan fiyat geçerlidir
            price = get_nightly_price(self.selected)
        elif number in self.rooms:
            price = float(self.rooms[number].get("price", 0))
        else:
            self.ui.lblReservationTotal.setText("")
            return

        self.ui.lblReservationTotal.setText(price_text(self.ui, price))

    # Yalnızca seçili rezervasyonun durumuna uygun işlemler açık olsun
    def update_actions(self):

        status = self.selected.get("status") if self.selected else None
        booked = status == WAITING
        staying = status == STAYING
        new = self.selected is None

        self.ui.btnAddReservation_2.setEnabled(new)
        self.ui.btnUpdateReservation_2.setEnabled(booked or staying)
        self.ui.btnDeleteReservation_2.setEnabled(
            not new and not staying and status != COMPLETED
        )
        self.ui.btnCheckIn.setEnabled(booked)
        self.ui.btnCheckOut.setEnabled(staying)
        self.ui.btnCancelReservation.setEnabled(booked)

        # Konuk oteldeyken müşteri, oda ve giriş tarihi sabittir
        for widget in (
            self.ui.cmbReservationCustomer,
            self.ui.cmbReservationRoom,
            self.ui.dateCheckIn
        ):
            widget.setEnabled(new or booked)

        for widget in (
            self.ui.dateCheckOut, self.ui.spinGuestCount, self.ui.txtNote
        ):
            widget.setEnabled(new or booked or staying)

    # Formdaki bilgileri oku; eksikse uyarıp None döndür
    def read_form(self):

        customer_id = selected_customer(self.ui.cmbReservationCustomer)
        room_number = self.ui.cmbReservationRoom.currentData()

        if not customer_id or not room_number:

            QMessageBox.warning(
                self.ui,
                tr("Eksik Bilgi"),
                tr("Listeden kayıtlı bir müşteri ve oda seçin.")
            )
            return None

        return (
            customer_id,
            room_number,
            date_text(self.ui.dateCheckIn),
            date_text(self.ui.dateCheckOut),
            self.ui.txtNote.text().strip(),
            self.ui.spinGuestCount.value()
        )

    # İşlem sonucunu göster; başarılıysa listeyi ve formu yenile
    def finish(self, result, message):

        if result:
            self.load_reservations()
            self.clear_form()
            QMessageBox.information(self.ui, tr("Başarılı"), tr(message))
        else:
            QMessageBox.warning(self.ui, tr("İşlem Başarısız"), tr(message))

    def confirm(self, title, text):

        return QMessageBox.question(
            self.ui, title, text, QMessageBox.Yes | QMessageBox.No
        ) == QMessageBox.Yes

    # Rezervasyon ekle
    def add(self):

        values = self.read_form()

        if values:
            self.finish(*add_reservation(*values))

    # Rezervasyon güncelle
    def update(self):

        values = self.read_form() if self.selected else None

        if values:
            self.finish(*update_reservation(self.selected["_id"], *values))

    # Konuk geldi
    def check_in(self):

        if self.selected:
            self.finish(*check_in_guest(self.selected["_id"]))

    # Konuk ayrılıyor: önce kalınan geceye göre tutarı göster
    def check_out(self):

        if not self.selected:
            return

        nights, total = get_bill(self.selected)

        text = tr("{} - Oda {}\nKonaklama: {} gece\nÖdenecek tutar: {}\n\nÇıkış yapılsın mı?")

        if self.confirm(tr("Konuk Çıkışı"), text.format(
            self.selected.get("customer_name", ""),
            self.selected.get("room_number", ""),
            nights,
            money(total)
        )):
            self.finish(*check_out_guest(self.selected["_id"]))

    # Rezervasyonu silmeden iptal et
    def cancel(self):

        if self.selected and self.confirm(
            tr("Rezervasyonu İptal Et"),
            tr("Seçili rezervasyonu iptal etmek istediğinize emin misiniz?")
        ):
            self.finish(*cancel_reservation(self.selected["_id"]))

    # Rezervasyon sil
    def delete(self):

        if self.selected and self.confirm(
            tr("Rezervasyon Sil"),
            tr("Seçili rezervasyonu silmek istediğinize emin misiniz?")
        ):
            self.finish(*delete_reservation(self.selected["_id"]))

    # Tablodan rezervasyon seç
    def select_reservation(self):

        row = self.table.currentRow()

        if row < 0 or not self.table.selectedItems():
            return

        reservation = get_reservation(
            self.table.item(row, 0).data(Qt.UserRole)
        )

        if not reservation:
            return

        self.selected = reservation

        # Alanlar doldurulurken oda listesi tekrar tekrar yenilenmesin
        self.loading = True

        customers = self.ui.cmbReservationCustomer
        index = customers.findData(reservation.get("customer_id"))
        customers.setCurrentIndex(index)

        # Müşteri kaydı silinmiş eski rezervasyon
        if index < 0:
            customers.setEditText(reservation.get("customer_name", ""))

        self.ui.dateCheckIn.clearMinimumDate()
        self.ui.dateCheckOut.clearMinimumDate()
        self.ui.dateCheckIn.setDate(
            QDate.fromString(reservation.get("check_in", ""), "yyyy-MM-dd")
        )
        self.ui.dateCheckOut.setDate(
            QDate.fromString(reservation.get("check_out", ""), "yyyy-MM-dd")
        )
        self.ui.spinGuestCount.setValue(int(reservation.get("guest_count", 1)))
        self.ui.txtNote.setText(reservation.get("note", ""))

        self.loading = False
        self.load_rooms()

        # Rezervasyonun kendi odası listede yoksa da gösterilir
        rooms = self.ui.cmbReservationRoom
        number = reservation.get("room_number", "")

        if rooms.findData(number) < 0:
            rooms.addItem(str(number), number)

        rooms.setCurrentIndex(rooms.findData(number))

        self.show_total()
        self.update_actions()

    # Formu temizle
    def clear_form(self):

        self.selected = None
        self.table.clearSelection()

        self.loading = True
        fill_customers(self.ui.cmbReservationCustomer)
        reset_dates(self.ui)
        self.ui.spinGuestCount.setMinimum(1)
        self.ui.spinGuestCount.setValue(1)
        self.ui.txtNote.clear()
        self.ui.cmbReservationRoom.setCurrentIndex(0)
        self.loading = False

        self.load_rooms()
        self.update_actions()

    # Verilen rezervasyonu tabloda seç
    def show_reservation(self, reservation_id):

        self.ui.txtSearchReservation.clear()
        self.load_reservations()

        for row in range(self.table.rowCount()):
            if self.table.item(row, 0).data(Qt.UserRole) == reservation_id:
                self.table.selectRow(row)
                break
