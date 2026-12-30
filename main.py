import os
import sys
from datetime import datetime

# Program hangi klasörden başlatılırsa başlatılsın dosyalar bulunsun
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import resources_rc
from PyQt5 import QtWidgets, uic
from database import client, db
from models.migration import migrate
from models.room import get_all_rooms
from PyQt5.QtCore import QDate
from ui.quick_reservation import QuickReservation

from ui.reservation_page import ReservationPage
from ui.customer_page import CustomerPage
from ui.room_page import RoomPage
from ui.home_page import HomePage
from ui.room_chart import RoomChart
from ui.settings_page import SettingsPage
from ui.report_page import ReportPage
from ui.login import LoginDialog
from ui.user_card import UserCard
from ui.review_dialog import review_pending

from ui import animations, i18n, theme
from ui.i18n import tr

app = QtWidgets.QApplication(sys.argv)
animations.install(app)
window = uic.loadUi("ui/main_window.ui")
fast_reservation_dialog = uic.loadUi("ui/new_reservation.ui")

# Özgün metin ve stiller, sayfalar bunları değiştirmeden önce saklanır
for root in (window, fast_reservation_dialog):
    i18n.register(root)
    theme.register(root)


# Beklenmeyen hatada uygulama kapanmasın, kullanıcı uyarılsın
def show_error(error_type, error, trace):
    sys.__excepthook__(error_type, error, trace)
    QtWidgets.QMessageBox.critical(
        window, tr("Hata"), f"{tr('İşlem tamamlanamadı:')}\n{error}"
    )


sys.excepthook = show_error

days = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


# Eski sürümün kayıtlarını giriş/çıkış akışına taşı (yalnızca bir kez)
migrate()

reservation_page = ReservationPage(window)
customer_page = CustomerPage(window)
room_page = RoomPage(window)
home_page = HomePage(window)
settings_page = SettingsPage(window, room_page)
report_page = ReportPage(window)

room_chart = None
page_title = "Ana Sayfa"


# Program gece açık kalsa da doğru gün görünsün
def show_date():
    today = QDate.currentDate()
    window.lblWelcomeDate.setText(today.toString("dd.MM.yyyy"))
    window.lblWelcomeDay.setText(tr(days[today.dayOfWeek() - 1]))


# Ana sayfayı ve oda listesini yenile
def refresh_all():
    global room_chart

    show_date()
    home_page.load_recent_reservations()
    room_page.load_rooms()
    room_page.update_statistics()

    rooms = get_all_rooms()

    if room_chart:
        window.verticalLayout_15.removeWidget(room_chart)
        room_chart.hide()
        room_chart.deleteLater()

    room_chart = RoomChart(
        empty_rooms=sum(1 for r in rooms if r.get("status") in ["Boş", "Müsait"]),
        occupied_rooms=sum(1 for r in rooms if r.get("status") == "Dolu"),
        cleaning_rooms=sum(1 for r in rooms if r.get("status") == "Temizlikte"),
        maintenance_rooms=sum(1 for r in rooms if r.get("status") == "Bakımda")
    )
    room_chart.manage_rooms_clicked.connect(open_room_page)
    window.verticalLayout_15.addWidget(room_chart)


window.frameRoomChart.setMinimumWidth(300)

quick_reservation = QuickReservation(
    fast_reservation_dialog
)

def open_fast_reservation():

    quick_reservation.setup_form()

    fast_reservation_dialog.exec_()

    reservation_page.load_reservations()
    reservation_page.clear_form()

window.btnFastReservation.clicked.connect(
    open_fast_reservation
)


def change_page(page, active_button, title):

    global page_title

    page_title = title
    animations.transition(
        window, window.stackedWidget,
        lambda: window.stackedWidget.setCurrentWidget(page)
    )
    window.lblPageTitle.setText(tr(title))

    buttons = [
        window.btnMainMenu,
        window.btnReservations,
        window.btnCustomers,
        window.btnRooms,
        window.btnReports,
        window.btnSettings
    ]

    for button in buttons:
        button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #777777;
                border: none;
                text-align: left;
                padding: 10px;
                border-radius: 8px;
            }
        """)

    active_button.setStyleSheet("""
        QPushButton {
            background-color: #059669;
            color: white;
            border: none;
            text-align: left;
            padding: 12px 15px;
            border-radius: 8px;
            font-weight: bold;
        }
    """)



def open_main_menu():
    refresh_all()
    change_page(
        window.pageMainMenu,
        window.btnMainMenu,
        "Ana Sayfa"
    )

def open_customers_page():
     customer_page.clear_form()
     change_page(
        window.pageCustomers,
        window.btnCustomers,
        "Müşteri Yönetimi"
     )

def open_room_page():
    # Listede görünmeyen eski bir seçim silme/güncellemeye karışmasın
    room_page.load_rooms()
    room_page.update_statistics()
    room_page.clear_form()
    change_page(
        window.pageRooms,
        window.btnRooms,
        "Oda Yönetimi"
    )

def open_reservations_page():
    # Müşteri adı gibi değişiklikler listeye yansısın
    reservation_page.load_reservations()
    reservation_page.clear_form()
    change_page(
        window.pageReservation,
        window.btnReservations,
        "Rezervasyon Yönetimi"
    )


def open_reports_page():
    report_page.load_report()
    change_page(
        window.pageReports,
        window.btnReports,
        "Raporlar"
    )


def open_settings_page():
    change_page(
        window.pageSettings,
        window.btnSettings,
        "Ayarlar"
    )

window.btnReports.clicked.connect(open_reports_page)
window.btnSettings.clicked.connect(open_settings_page)
window.btnCustomers.clicked.connect(open_customers_page)
window.btnReservations.clicked.connect(open_reservations_page)
window.btnMainMenu.clicked.connect(open_main_menu)
window.btnRooms.clicked.connect(open_room_page)

def view_reservation(reservation_id):
    open_reservations_page()
    reservation_page.show_reservation(reservation_id)


home_page.on_view = view_reservation
reservation_page.on_change = refresh_all


# Dil, para birimi veya tema değişince kodla yazılan her şeyi yenile
def refresh_texts():
    window.lblPageTitle.setText(tr(page_title))
    settings_page.show_welcome()
    user_card.refresh()

    for page in (home_page, customer_page, room_page, reservation_page):
        page.retranslate()

    room_page.set_price(room_page.price)

    # Para birimi ve dil rapora da yansısın
    report_page.retranslate()
    report_page.load_report()

    # Listeleri, istatistikleri ve oda grafiğini de yeniden çizer
    reservation_page.load_reservations()
    reservation_page.clear_form()


def logout():
    global user_card

    if QtWidgets.QMessageBox.question(
        window, tr("Hesaptan Çıkış Yap"),
        tr("Çıkış yapmak istediğinize emin misiniz?")
    ) != QtWidgets.QMessageBox.Yes:
        return

    # Ana pencere gizliyken giriş ekranı kapanınca uygulama kapanmasın
    app.setQuitOnLastWindowClosed(False)
    window.hide()
    settings_page.load_user_settings()

    dialog = LoginDialog()
    if dialog.exec_() != LoginDialog.Accepted:
        app.quit()
        return

    app.setQuitOnLastWindowClosed(True)
    settings_page.set_user(dialog.user)
    user_card.since = datetime.now()
    open_main_menu()
    window.show()
    animations.fade_in(window, 400)
    review_pending(window, settings_page, refresh_all)


user_card = UserCard(
    lambda: settings_page.username, settings_page.role, logout, app.quit
)
window.lay_sidebarFrame.addStretch()
window.lay_sidebarFrame.addWidget(user_card)
settings_page.on_user_change = user_card.refresh

settings_page.on_preferences_change = refresh_texts
settings_page.apply_preferences()

# Giriş yapılmadan ana pencere açılmaz
login_dialog = LoginDialog()
if login_dialog.exec_() != LoginDialog.Accepted:
    sys.exit(0)
settings_page.set_user(login_dialog.user)

open_main_menu()

window.show()
animations.fade_in(window, 400)
review_pending(window, settings_page, refresh_all)
sys.exit(app.exec_())

