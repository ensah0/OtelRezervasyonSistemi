from PyQt5.QtCore import QDate, Qt
from PyQt5.QtWidgets import QComboBox, QCompleter

from database import customers_collection
from models.reservation import count_nights, get_busy_rooms, today_text
from models.room import get_all_rooms
from ui.currency import money
from ui.i18n import tr, tr_value


def date_text(widget):
    return widget.date().toString("yyyy-MM-dd")


def fill_customers(combo):
    combo.clear()
    combo.setEditable(True)
    combo.setInsertPolicy(QComboBox.NoInsert)
    for c in customers_collection.find().sort("full_name", 1):
        combo.addItem(
            f"{c.get('full_name', '')} - {c.get('identity_number', '')}",
            str(c["_id"])
        )
    combo.completer().setCompletionMode(QCompleter.PopupCompletion)
    combo.completer().setFilterMode(Qt.MatchContains)
    combo.setCurrentIndex(-1)
    combo.clearEditText()


def selected_customer(combo):
    index = combo.findText(combo.currentText())
    return combo.itemData(index) if index >= 0 else None


def reset_dates(ui):
    today = QDate.currentDate()
    for widget, date in (
        (ui.dateCheckIn, today), (ui.dateCheckOut, today.addDays(1))
    ):
        widget.setCalendarPopup(True)
        widget.setMinimumDate(date)
        widget.setDate(date)


# Çıkış en erken girişten bir gün sonra olabilir
def follow_check_in(ui):
    ui.dateCheckOut.setMinimumDate(ui.dateCheckIn.date().addDays(1))


# Seçilen tarihlerde uygun odaları listeler; {oda no: oda} döndürür
def fill_rooms(ui, combo, exclude_id=None):
    check_in = date_text(ui.dateCheckIn)
    busy = get_busy_rooms(check_in, date_text(ui.dateCheckOut), exclude_id)
    guests = ui.spinGuestCount.value()
    previous = combo.currentData()
    rooms = {}

    combo.blockSignals(True)
    combo.clear()
    combo.addItem(tr("Oda seçin"), None)

    for room in get_all_rooms():
        number = room.get("room_number")
        if number in busy or guests > int(room.get("capacity", 1)):
            continue
        if room.get("status") == "Bakımda" and check_in <= today_text():
            continue
        rooms[number] = room
        combo.addItem(
            f"{number} - {tr_value(room.get('room_type', ''))} "
            f"({money(room.get('price', 0))})", number
        )

    combo.setCurrentIndex(max(combo.findData(previous), 0))
    combo.blockSignals(False)
    return rooms


def price_text(ui, nightly_price):
    nights = max(count_nights(
        date_text(ui.dateCheckIn), date_text(ui.dateCheckOut)
    ), 0)
    return f"{money(nights * nightly_price)} ({tr('{} gece').format(nights)})"
