import traceback

from PyQt5.QtWidgets import QMessageBox

from models.customer import is_valid_email
from models.settings import (
    get_room_prices,
    get_settings,
    update_room_prices,
    update_settings,
    update_preferences,
    create_default_admin,
    get_admin_user,
    get_user,
    update_user_credentials
)
from ui import animations, currency, i18n, theme
from ui.i18n import tr, select_value


class SettingsPage:

    def __init__(self, window, room_page=None):

        self.ui = window
        self.room_page = room_page
        self.username = "admin"
        self.price_texts = {}
        self.price_inputs = {
            "Tek Kişilik": window.txtPriceSingle,
            "Çift Kişilik": window.txtPriceDouble,
            "Üç Kişilik": window.txtPriceTriple,
            "Suit": window.txtPriceSuite,
            "Aile Odası": window.txtPriceFamily
        }
        self.on_preferences_change = lambda: None
        self.on_user_change = lambda: None

        create_default_admin()
        self.username = get_admin_user()["username"]

        self.load_settings()
        self.load_user_settings()
        self.load_preferences()

        self.ui.cmbCurrency.currentIndexChanged.connect(
            self.show_exchange_rate
        )

        self.ui.btnAppSettingsSave.clicked.connect(
            self.save_preferences
        )

        self.ui.btnSaveHotelInfo.clicked.connect(
            self.save_settings
        )

        self.ui.btnSaveRoomPrices.clicked.connect(
            self.save_prices
        )

        self.ui.btnApplyPriceChange.clicked.connect(
            self.apply_price_change
        )

        self.ui.btnConfirmPassword.clicked.connect(
            self.update_account
        )

    def load_settings(self):

        settings = get_settings()

        self.ui.logoLabel.setText(
            settings.get("hotel_name", "RESERVO")
        )

        self.ui.txtHotelName.setText(
            settings.get("hotel_name", "")
        )

        self.ui.txtHotelAdress.setPlainText(
            settings.get("address", "")
        )

        self.ui.txtHotelEmail.setText(
            settings.get("email", "")
        )

        self.show_prices()

    # Oda tipi fiyatlarını seçili para biriminde göster
    def show_prices(self):

        for room_type, price in get_room_prices().items():
            self.price_texts[room_type] = currency.edit_text(price)
            self.price_inputs[room_type].setText(self.price_texts[room_type])

    # Fiyat kutularını TL olarak oku; hatalı giriş ValueError verir
    def read_prices(self):

        saved = get_room_prices()
        prices = {}

        for room_type, widget in self.price_inputs.items():

            text = widget.text().strip()

            # Dokunulmayan fiyatı kur yuvarlaması bozmasın
            if text == self.price_texts[room_type]:
                prices[room_type] = saved[room_type]
            else:
                prices[room_type] = currency.to_try(currency.parse_price(text))

            if prices[room_type] <= 0:
                raise ValueError

        return prices

    def show_price_error(self):

        QMessageBox.warning(
            self.ui,
            tr("Hatalı Fiyat"),
            tr("Geçerli ve sıfırdan büyük bir fiyat giriniz.")
        )

    # Yüzdeyi bütün kutulara uygula; Kaydet'e basılana kadar odalar değişmez
    def apply_price_change(self):

        try:
            prices = self.read_prices()
        except ValueError:
            self.show_price_error()
            return

        percent = self.ui.spinPriceChange.value()

        if percent == 0:
            return

        for room_type, price in prices.items():

            price = price * (100 + percent) / 100

            if currency.symbol() == "₺":
                price = max(round(price), 1)

            self.price_inputs[room_type].setText(currency.edit_text(price))

        # Aynı yüzde yanlışlıkla ikinci kez uygulanmasın
        self.ui.spinPriceChange.setValue(0)

    def save_prices(self):

        try:
            prices = self.read_prices()
        except ValueError:
            self.show_price_error()
            return

        updated, special = update_room_prices(prices)

        self.show_prices()
        self.room_page.load_rooms()
        self.room_page.clear_form()

        message = tr("Fiyatlar kaydedildi. Güncellenen oda sayısı: {}").format(
            updated
        )

        if special:
            message += "\n" + tr(
                "Özel fiyatlı olduğu için değişmeyen oda sayısı: {}"
            ).format(special)

        QMessageBox.information(self.ui, tr("Başarılı"), message)

    # Kayıtlı dil, para birimi ve temayı seçim kutularına yükle
    def load_preferences(self):

        settings = get_settings()

        select_value(self.ui.cmbLanguage, settings.get("language", "Türkçe"))
        select_value(self.ui.cmbTheme, settings.get("theme", "Açık"))

        for index in range(self.ui.cmbCurrency.count()):
            code = self.ui.cmbCurrency.itemData(index)[:3]
            if code == settings.get("currency", "TRY"):
                self.ui.cmbCurrency.setCurrentIndex(index)

        self.show_exchange_rate()

    # Kur alanı yalnızca döviz seçiliyken görünür
    def show_exchange_rate(self):

        code = self.ui.cmbCurrency.currentData()[:3]
        foreign = code != "TRY"

        self.ui.lblExchangeRate.setVisible(foreign)
        self.ui.txtExchangeRate.setVisible(foreign)

        rate = get_settings().get("exchange_rates", {}).get(code)

        self.ui.txtExchangeRate.setText(
            currency.localize(f"{rate:.10g}") if rate else ""
        )
        self.ui.txtExchangeRate.setPlaceholderText(
            tr("1 {} kaç ₺? Örn. 40,50").format(code)
        )

    # Sistem tercihlerini kaydet ve hemen uygula
    def save_preferences(self):

        code = self.ui.cmbCurrency.currentData()[:3]
        rate = None

        if code != "TRY":
            try:
                rate = currency.parse_rate(self.ui.txtExchangeRate.text())
            except ValueError:
                QMessageBox.warning(
                    self.ui,
                    tr("Hatalı Kur"),
                    tr("Geçerli ve sıfırdan büyük bir döviz kuru giriniz.")
                )
                return

        update_preferences(
            self.ui.cmbLanguage.currentData(),
            code,
            self.ui.cmbTheme.currentData(),
            rate
        )

        # Dil, tema ve para birimi yumuşak geçişle değişir
        animations.transition(
            self.ui, self.ui, self.apply_preferences, slide=0, duration=400
        )

        QMessageBox.information(
            self.ui,
            tr("Başarılı"),
            tr("Ayarlar kaydedildi.")
        )

    # Kayıtlı tercihleri bütün uygulamaya uygula
    def apply_preferences(self):

        settings = get_settings()
        code = settings.get("currency", "TRY")

        # Yazılıp henüz kaydedilmemiş fiyat, para birimi aynıysa korunur
        old_symbol = currency.symbol()
        edited = any(
            widget.text() != self.price_texts[room_type]
            for room_type, widget in self.price_inputs.items()
        )

        currency.configure(code, settings.get("exchange_rates", {}).get(code))
        i18n.apply(settings.get("language", "Türkçe"))
        theme.apply(settings.get("theme", "Açık"))

        if not edited or currency.symbol() != old_symbol:
            self.show_prices()

        self.ui.lblRoomPricesTitle.setText(
            f" {tr('Oda Fiyatları')} ({currency.symbol()})"
        )

        self.show_exchange_rate()
        self.on_preferences_change()

    def save_settings(self):

        try:
            hotel_name = self.ui.txtHotelName.text().strip()
            address = self.ui.txtHotelAdress.toPlainText().strip()
            email = self.ui.txtHotelEmail.text().strip()

            if not hotel_name:
                QMessageBox.warning(
                    self.ui,
                    tr("Uyarı"),
                    tr("Otel adı boş bırakılamaz.")
                )
                return

            if email and not is_valid_email(email):
                QMessageBox.warning(
                    self.ui,
                    tr("Uyarı"),
                    tr("Geçerli bir e-posta adresi giriniz.")
                )
                return

            update_settings(hotel_name, address, email)

            self.ui.logoLabel.setText(hotel_name)

            QMessageBox.information(
                self.ui,
                tr("Başarılı"),
                tr("Ayarlar kaydedildi.")
            )

        except Exception:
            with open(
                "settings_error.txt",
                "w",
                encoding="utf-8"
            ) as file:
                file.write(traceback.format_exc())

            QMessageBox.critical(
                self.ui,
                tr("Hata"),
                tr("Ayarlar kaydedilemedi. Hata dosyasını kontrol edin.")
            )

    def load_user_settings(self):

        self.ui.txtUsername.setText(self.username)

        self.show_welcome()

        self.ui.txtCurrentPassword.clear()
        self.ui.txtNewPassword.clear()
        self.ui.txtConfirmPassword.clear()

    # Giriş yapan hesabı etkin kullanıcı yap
    def set_user(self, username):

        self.username = username
        self.load_user_settings()

    def role(self):

        user = get_user(self.username) or {}
        return "Admin" if user.get("role") == "admin" else tr("Personel")

    # Ana sayfadaki karşılama yazısı
    def show_welcome(self):

        name = self.username[:1].upper() + self.username[1:]

        self.ui.lblWelcomeTitle.setText(
            f"{tr('Hoş Geldiniz')}, {name}"
        )
        self.on_user_change()

    def update_account(self):

        current_username = self.username

        current_password = (
            self.ui.txtCurrentPassword.text().strip()
        )

        new_username = (
            self.ui.txtUsername.text().strip()
        )

        new_password = (
            self.ui.txtNewPassword.text().strip()
        )

        confirm_password = (
            self.ui.txtConfirmPassword.text().strip()
        )

        if not current_password:
            QMessageBox.warning(
                self.ui,
                tr("Uyarı"),
                tr("Mevcut şifrenizi girin.")
            )
            return

        if not new_username:
            QMessageBox.warning(
                self.ui,
                tr("Uyarı"),
                tr("Kullanıcı adı boş bırakılamaz.")
            )
            return

        if new_password != confirm_password:
            QMessageBox.warning(
                self.ui,
                tr("Şifre Hatası"),
                tr("Yeni şifreler birbiriyle eşleşmiyor.")
            )
            return

        if new_password and len(new_password) < 8:
            QMessageBox.warning(
                self.ui,
                tr("Şifre Hatası"),
                tr("Yeni şifre en az 8 karakter olmalıdır.")
            )
            return

        success, message = update_user_credentials(
            current_username,
            current_password,
            new_username,
            new_password if new_password else None
        )

        if success:

            self.set_user(new_username)

            QMessageBox.information(
                self.ui,
                tr("Başarılı"),
                tr(message)
            )

        else:

            QMessageBox.warning(
                self.ui,
                tr("İşlem Başarısız"),
                tr(message)
            )
