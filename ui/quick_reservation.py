from PyQt5.QtWidgets import QMessageBox

from models.reservation import add_reservation, count_nights
from ui.booking_form import (
    date_text, fill_customers, fill_rooms, follow_check_in,
    reset_dates, selected_customer
)
from ui.currency import money
from ui.i18n import tr


class QuickReservation:

    def __init__(self, ui):
        self.ui = ui
        self.rooms = {}

        self.setup_form()
        self.connect_signals()

    # Formu her açılışta güncel verilerle sıfırla
    def setup_form(self):

        fill_customers(self.ui.txtCustomerChoose)

        reset_dates(self.ui)
        self.ui.spinGuestCount.setMinimum(1)
        self.ui.spinGuestCount.setValue(1)

        self.ui.txtInitialState.clear()
        self.ui.txtInitialState.addItem(tr("Daha sonra gelecek"), "Beklemede")
        self.ui.txtInitialState.addItem(tr("Şimdi giriş yapıyor"), "Konaklıyor")

        self.ui.txtRoomChose.setCurrentIndex(0)
        self.load_rooms()

    # Sinyal bağlantıları
    def connect_signals(self):

        self.ui.dateCheckIn.dateChanged.connect(
            lambda: follow_check_in(self.ui)
        )
        self.ui.dateCheckIn.dateChanged.connect(self.load_rooms)
        self.ui.dateCheckOut.dateChanged.connect(self.load_rooms)
        self.ui.spinGuestCount.valueChanged.connect(self.load_rooms)

        self.ui.txtRoomChose.currentIndexChanged.connect(
            self.calculate_price
        )

        self.ui.pushButton.clicked.connect(self.ui.reject)
        self.ui.pushButton_2.clicked.connect(self.save_reservation)

    # Seçilen tarihlerde boş olan odaları listele
    def load_rooms(self):

        self.rooms = fill_rooms(self.ui, self.ui.txtRoomChose)
        self.calculate_price()

    # Fiyat ve konaklama günü hesaplama
    def calculate_price(self):

        room = self.rooms.get(self.ui.txtRoomChose.currentData(), {})

        nights = count_nights(
            date_text(self.ui.dateCheckIn), date_text(self.ui.dateCheckOut)
        )

        self.ui.lblPrice.setText(money(nights * float(room.get("price", 0))))
        self.ui.lblStayDays.setText(tr("{} gece").format(nights))

    # Rezervasyonu kaydet
    def save_reservation(self):

        customer_id = selected_customer(self.ui.txtCustomerChoose)
        room_number = self.ui.txtRoomChose.currentData()

        if not customer_id or not room_number:
            QMessageBox.warning(
                self.ui,
                tr("Eksik Bilgi"),
                tr("Listeden kayıtlı bir müşteri ve oda seçin.")
            )
            return

        result, message = add_reservation(
            customer_id,
            room_number,
            date_text(self.ui.dateCheckIn),
            date_text(self.ui.dateCheckOut),
            "",
            self.ui.spinGuestCount.value(),
            self.ui.txtInitialState.currentData()
        )

        if result:

            QMessageBox.information(self.ui, tr("Başarılı"), tr(message))
            self.ui.accept()

        else:

            QMessageBox.warning(
                self.ui, tr("Rezervasyon Hatası"), tr(message)
            )
