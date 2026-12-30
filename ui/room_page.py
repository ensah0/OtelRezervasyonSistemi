from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QHeaderView,
    QTableWidgetItem,
    QMessageBox,
    QAbstractItemView
)

from models.settings import get_room_prices

from models.room import (
    check_room_change,
    add_room,
    get_all_rooms,
    update_room,
    delete_room,
    finish_cleaning,
    get_room_statistics
)
from models.reservation import is_room_in_use
from ui import currency
from ui.i18n import fold, tr, tr_value, select_value

class RoomPage:

    def __init__(self, ui):
        self.ui = ui
        self.selected_room_number = None
        self.price = 0
        self.price_text = ""

        self.table = self.ui.tblRooms

        self.clear_form()
        self.setup_table()
        self.connect_buttons()
        self.load_rooms()
        self.update_statistics()

    # Tablo ayarları
    def setup_table(self):

        self.table.setColumnCount(6)

        self.retranslate()

        self.ui.tblRooms.horizontalHeader().setVisible(True)
        self.ui.tblRooms.verticalHeader().setVisible(False)

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectRows
        )

        self.table.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.table.itemSelectionChanged.connect(
            self.select_room
        )

    # Sütun başlıklarını etkin dilde yaz
    def retranslate(self):

        self.ui.tblRooms.setHorizontalHeaderLabels([
            tr("Oda No"),
            tr("Oda Tipi"),
            tr("Kapasite"),
            tr("Fiyat"),
            tr("Durum"),
            tr("Açıklama")
        ])

    # Buton bağlantıları
    def connect_buttons(self):

        self.ui.btnAddRoom.clicked.connect(self.add)
        self.ui.btnUpdateRoom.clicked.connect(self.update)
        self.ui.btnDeleteRoom.clicked.connect(self.delete)
        self.ui.btnClearRoom.clicked.connect(self.clear_form)
        self.ui.btnFinishCleaning.clicked.connect(self.finish_cleaning)
        self.ui.cmbRoomType.activated.connect(self.type_selected)

        self.ui.txtSearchRoom.textChanged.connect(
            self.search
        )

    # Odaları tabloya yükle
    def load_rooms(self):

        # Arama kutusu doluysa süzgeç korunur
        self.search(self.ui.txtSearchRoom.text())

    # Verilen odaları tabloya yaz
    def fill_table(self, rooms):

        self.table.setRowCount(0)

        for room in rooms:

            row = self.table.rowCount()
            self.table.insertRow(row)

            values = [
                room.get("room_number", ""),
                tr_value(room.get("room_type", "")),
                str(room.get("capacity", "")),
                currency.money(room.get("price", 0)),
                tr_value(room.get("status", "")),
                room.get("description", "")
            ]

            # Formda ve kayıtta kullanılan özgün değerler
            raw_values = {
                1: room.get("room_type", ""),
                3: room.get("price", 0),
                4: room.get("status", "")
            }

            for column, value in enumerate(values):

                item = QTableWidgetItem(value)

                if column in raw_values:
                    item.setData(Qt.UserRole, raw_values[column])

                self.table.setItem(row, column, item)

    # İstatistikleri güncelle
    def update_statistics(self):

        stats = get_room_statistics()

        self.ui.lblTotalRoomsCount.setText(
            str(stats["total"])
        )

        self.ui.lblAvailableRoomsCount.setText(
            str(stats["available"])
        )

        self.ui.lblOccupiedRoomsCount.setText(
            str(stats["occupied"])
        )

        self.ui.lblMaintenanceRoomsCount.setText(
            str(stats["unavailable"])
        )

    # Yeni oda ekle
    def add(self):

        room_number = self.ui.txtRoomNumber_2.text().strip()
        room_type = self.ui.cmbRoomType.currentData()
        capacity = self.ui.cmbCapacity.currentText()
        status = self.ui.cmbRoomStatus.currentData()
        description = self.ui.txtRoomDescription.text().strip()

        if not room_number:
            QMessageBox.warning(
                self.ui,
                tr("Eksik Bilgi"),
                tr("Oda numarasını doldurun.")
            )
            return

        try:
            price = self.read_price()
            capacity = int(capacity)
        except ValueError:
            QMessageBox.warning(
                self.ui,
                tr("Hatalı Fiyat"),
                tr("Geçerli ve sıfırdan büyük bir fiyat giriniz.")
            )
            return

        result = add_room(
            room_number,
            room_type,
            capacity,
            price,
            status,
            description
        )

        if result:

            self.load_rooms()

            self.update_statistics()

            self.clear_form()

            QMessageBox.information(
                self.ui,
                tr("Başarılı"),
                tr("Oda başarıyla eklendi.")
            )

        else:
            QMessageBox.warning(
                self.ui,
                tr("Hata"),
                tr("Bu oda numarası zaten kayıtlı.")
            )

    # Tablo üzerinden oda seç
    def select_room(self):

        row = self.table.currentRow()

        if row < 0 or not self.table.selectedItems():
            return

        self.selected_room_number = self.table.item(row, 0).text()

        self.ui.txtRoomNumber_2.setText(
            self.selected_room_number
        )

        # Oda numarası kayıtlı odada değiştirilemez
        self.ui.txtRoomNumber_2.setReadOnly(True)

        self.update_status_options(
            self.table.item(row, 4).data(Qt.UserRole),
            is_room_in_use(self.selected_room_number)
        )

        select_value(
            self.ui.cmbRoomType,
            self.table.item(row, 1).data(Qt.UserRole)
        )

        self.ui.cmbCapacity.setCurrentText(
            self.table.item(row, 2).text()
        )

        self.set_price(
            self.table.item(row, 3).data(Qt.UserRole)
        )

        select_value(
            self.ui.cmbRoomStatus,
            self.table.item(row, 4).data(Qt.UserRole)
        )

        self.ui.txtRoomDescription.setText(
            self.table.item(row, 5).text()
        )

    # Oda güncelle
    def update(self):

        if not self.selected_room_number:
            QMessageBox.warning(
                self.ui,
                tr("Uyarı"),
                tr("Önce tablodan bir oda seçin.")
            )
            return

        room_type = self.ui.cmbRoomType.currentData()
        capacity = self.ui.cmbCapacity.currentText()
        status = self.ui.cmbRoomStatus.currentData()
        description = self.ui.txtRoomDescription.text().strip()

        try:
            price = self.read_price()
            capacity = int(capacity)
        except ValueError:
            QMessageBox.warning(
                self.ui,
                tr("Hatalı Fiyat"),
                tr("Geçerli ve sıfırdan büyük bir fiyat giriniz.")
            )
            return

        # Konuk varken oda zaten "Dolu" kalır
        error, warning = check_room_change(
            self.selected_room_number, capacity, status
        )

        if error:
            QMessageBox.warning(self.ui, tr("Hata"), tr(error))
            return

        if warning and QMessageBox.question(
            self.ui, tr("Uyarı"), tr(warning),
            QMessageBox.Yes | QMessageBox.No
        ) != QMessageBox.Yes:
            return

        result = update_room(
            self.selected_room_number,
            room_type,
            capacity,
            price,
            status,
            description
        )

        if result:
            QMessageBox.information(
                self.ui,
                tr("Başarılı"),
                tr("Oda bilgileri güncellendi.")
            )

            self.load_rooms()
            self.update_statistics()
            self.clear_form()

        else:
            QMessageBox.warning(
                self.ui,
                tr("Hata"),
                tr("Oda güncellenemedi.")
            )

    # Oda sil
    def delete(self):

        if not self.selected_room_number:
            QMessageBox.warning(
                self.ui,
                tr("Uyarı"),
                tr("Önce silinecek odayı seçin.")
            )
            return

        answer = QMessageBox.question(
            self.ui,
            tr("Oda Sil"),
            tr("Seçili odayı silmek istediğinize emin misiniz?"),
            QMessageBox.Yes | QMessageBox.No
        )

        if answer == QMessageBox.Yes:

            if not delete_room(self.selected_room_number):
                QMessageBox.warning(
                    self.ui,
                    tr("Silinemedi"),
                    tr("Bu odanın süren veya gelecek rezervasyonu var.")
                )
                return

            self.load_rooms()
            self.update_statistics()
            self.clear_form()

    # Arama
    def search(self, text):

        text = fold(text)

        self.fill_table([
            room for room in get_all_rooms()
            if text in fold(" ".join([
                str(room.get("room_number", "")),
                tr_value(room.get("room_type", "")),
                tr_value(room.get("status", ""))
            ]))
        ])

    # Temizliği biten odayı boşa çıkar
    def finish_cleaning(self):

        if self.selected_room_number and finish_cleaning(
            self.selected_room_number
        ):
            self.load_rooms()
            self.update_statistics()
            self.clear_form()

    # "Dolu" durumu elle seçilemez, konuk girişiyle oluşur
    def update_status_options(self, status, in_use=False):

        combo = self.ui.cmbRoomStatus
        occupied = combo.findData("Dolu")

        combo.model().item(occupied).setEnabled(False)
        combo.setEnabled(not in_use)

        self.ui.btnFinishCleaning.setEnabled(status == "Temizlikte")

    # Oda tipi seçilince tipin fiyatını ve kapasitesini getir
    def type_selected(self):

        self.set_type_price()

        capacity = {
            "Tek Kişilik": "1", "Çift Kişilik": "2", "Üç Kişilik": "3"
        }.get(self.ui.cmbRoomType.currentData())

        if capacity:
            self.ui.cmbCapacity.setCurrentText(capacity)

    # Seçili oda tipinin Ayarlar'daki fiyatı
    def set_type_price(self):

        self.set_price(
            get_room_prices()[self.ui.cmbRoomType.currentData()]
        )

    # Formdaki gecelik fiyatı ayarla (TL saklanır, seçili birimde gösterilir)
    def set_price(self, price):

        self.price = float(price or 0)
        self.price_text = currency.edit_text(self.price)
        self.ui.txtRoomPrice.setText(self.price_text)

    # Fiyata dokunulmadıysa kur yuvarlaması kayıtlı tutarı bozmasın
    def read_price(self):

        text = self.ui.txtRoomPrice.text().strip()
        price = (
            self.price if text == self.price_text
            else currency.to_try(currency.parse_price(text))
        )

        if price <= 0:
            raise ValueError

        return price

    # Formu temizle
    def clear_form(self):

        self.ui.txtRoomNumber_2.clear()
        self.ui.txtRoomDescription.clear()

        self.ui.cmbRoomType.setCurrentIndex(0)
        self.set_type_price()
        self.ui.cmbCapacity.setCurrentIndex(0)
        self.ui.cmbRoomStatus.setCurrentIndex(0)
        self.ui.txtRoomNumber_2.setReadOnly(False)
        self.update_status_options("Boş")

        self.selected_room_number = None
        self.table.clearSelection()
