from PyQt5.QtWidgets import (
    QAbstractButton, QComboBox, QGroupBox, QLabel, QLineEdit, QWidget
)

language = "Türkçe"
_texts = []   # [okuyucu, yazıcı, özgün metin, son yazılan]

_PAIRS = r"""Otel Yönetim Sistemi=Hotel Management System
+ Hızlı Rezervasyon=+ Quick Reservation
Hoş Geldiniz, Admin=Welcome, Admin
Otelinizin genel durumuna buradan göz atabilirsiniz.=Overview of your hotel.
Son 7 Günlük Rezervasyonlar / Hızlı İşlemler=Stays in the Last 7 Days / Quick Actions
Rezervasyon=Reservation
Tarih Aralığı=Dates
Hızlı İşlem=Quick Action
Müşteri Bilgileri=Customer Details
Ad soyad giriniz...=Enter full name...
Telefon numarası giriniz...=Enter phone number...
E-posta=E-mail
E-posta adresi giriniz...=Enter e-mail address...
TC kimlik numarası giriniz...=Enter ID number...
Adres=Address
Adres bilgisi giriniz...=Enter address...
Yeni Ekle=Add New
Güncelle=Update
Sil=Delete
Temizle=Clear
Müşteri Listesi=Customer List
Müşteri adı, telefon veya TC kimlik numarası ile ara...=Search by name, phone or ID number...
Otel Bilgileri=Hotel Information
Kurumsal ve iletişim detaylarınız=Company and contact details
Otel Adı=Hotel Name
E-posta adresinizi giriniz...=Enter your e-mail...
Otelin açık adresini giriniz...=Enter the hotel address...
Bilgileri Kaydet=Save Information
Gecelik fiyatlar oda tipine göre uygulanır=Nightly prices apply by room type
Toplu Zam / İndirim=Bulk Increase / Discount
Uygula=Apply
Fiyatları Kaydet=Save Prices
Hesap Ayarları=Account Settings
Kullanıcı bilgilerinizi ve şifrenizi yönetin=Manage your username and password
Kullanıcı adınızı giriniz...=Enter your username...
Mevcut Şifre=Current Password
Mevcut şifrenizi giriniz...=Enter current password...
Yeni Şifre=New Password
Yeni şifrenizi giriniz...=Enter new password...
Yeni Şifre Tekrar=Confirm New Password
Yeni şifrenizi tekrar giriniz...=Re-enter new password...
Şifreyi Güncelle=Update Password
Sistem Tercihleri=System Preferences
Uygulama dilini, para birimini ve görünümü özelleştirin=Set language, currency and appearance
Dil=Language
Türkçe=Turkish
Para Birimi=Currency
TRY - Türk Lirası=TRY - Turkish Lira
USD - Dolar=USD - Dollar
Döviz Kuru=Exchange Rate
Tema=Theme
Kaydet=Save
Rezervasyon Bilgileri=Reservation Details
Oda Numarası=Room Number
Kişi Sayısı=Guests
Giriş Tarihi=Check-in Date
Çıkış Tarihi=Check-out Date
Rezervasyon ile ilgili not (isteğe bağlı)=Reservation note (optional)
Ekle=Add
Konuk Girişi=Check In
Konuk Çıkışı=Check Out
İptal Et=Cancel Booking
Rezervasyon Listesi=Reservation List
Müşteri adı, rezervasyon notu veya oda numarası ile ara...=Search by customer, note or room number...
Rezervasyon No=Reservation No
Toplam Oda=Total Rooms
Boş Oda=Vacant Rooms
Dolu Oda=Occupied Rooms
Bakım / Temizlik=Maintenance / Cleaning
Oda Bilgileri=Room Details
Oda numarasını giriniz...=Enter room number...
Fiyat (Gecelik)=Price (Nightly)
Fiyat giriniz...=Enter price...
Oda açıklaması...=Room description...
Temizlik Bitti=Cleaning Done
Oda Listesi=Room List
Oda numarası veya tür ile ara...=Search by room number or type...
Başlangıç=Start
Bitiş=End
PDF Olarak Dışa Aktar=Export as PDF
Beklenen Gelir (tüm açık kayıtlar)=Expected Revenue (all open bookings)
Gelir Kayıtları (çıkış tarihine göre)=Revenue Records (by check-out date)
Yeni Rezervasyon=New Reservation
Yeni Rezervasyon Oluştur=Create New Reservation
Müşteri Seçimi *=Customer *
Oda Seçimi *=Room *
Giriş Tarihi *=Check-in Date *
Çıkış Tarihi *=Check-out Date *
Konuk Gelişi=Guest Arrival
Tahmini Toplam Tutar=Estimated Total
Konaklama Günü Sayısı=Number of Nights
Rezervasyonu Oluştur=Create Reservation
Görüntüle=View
Geciken çıkış: {}=Overdue check-outs: {}
Gelmeyen: {}=No-shows: {}
Bugün beklenen giriş: {}  •  Bugün çıkış: {}=Arrivals today: {}  •  Departures today: {}
{} - Oda {}\nKonaklama: {} gece\nÖdenecek tutar: {}\n\nÇıkış yapılsın mı?={} - Room {}\nStay: {} nights\nAmount due: {}\n\nCheck out?
1 {} kaç ₺? Örn. 40,50=How many ₺ is 1 {}? e.g. 40.50
{} ODA={} ROOMS
Toplam {} oda • Doluluk durumunu takip edin={} rooms • Track occupancy
Oda Durum Dağılımı=Room Status
Tüm Odaları Yönet  →=Manage All Rooms  →
Listeden kayıtlı bir müşteri ve oda seçin.=Select a registered customer and a room.
Rezervasyon Hatası=Reservation Error
Müşteri Sil=Delete Customer
Seçili müşteriyi silmek istediğinize emin misiniz?=Delete the selected customer?
Müşteri başarıyla eklendi.=Customer added.
Bu TC kimlik numarası zaten kayıtlı.=This ID number is already registered.
Önce tablodan bir müşteri seçin.=Select a customer first.
Müşteri bilgileri güncellendi.=Customer updated.
Önce silinecek müşteriyi seçin.=Select the customer to delete.
Müşteri silindi.=Customer deleted.
Bu müşterinin süren veya gelecek rezervasyonu var.=This customer has a current or future reservation.
Silinemedi=Could Not Delete
Hatalı Fiyat=Invalid Price
Geçerli ve sıfırdan büyük bir fiyat giriniz.=Enter a valid price above zero.
Fiyatlar kaydedildi. Güncellenen oda sayısı: {}=Prices saved. Rooms updated: {}
Özel fiyatlı olduğu için değişmeyen oda sayısı: {}=Rooms unchanged due to custom price: {}
Mevcut şifrenizi girin.=Enter your current password.
Kullanıcı adı boş bırakılamaz.=Username is required.
Şifre Hatası=Password Error
Yeni şifreler birbiriyle eşleşmiyor.=The new passwords do not match.
Yeni şifre en az 8 karakter olmalıdır.=The new password needs at least 8 characters.
Otel adı boş bırakılamaz.=Hotel name is required.
Geçerli bir e-posta adresi giriniz.=Enter a valid e-mail address.
Ayarlar kaydedilemedi. Hata dosyasını kontrol edin.=Settings could not be saved. Check the error file.
Hatalı Kur=Invalid Rate
Geçerli ve sıfırdan büyük bir döviz kuru giriniz.=Enter a valid exchange rate above zero.
Oda Sil=Delete Room
Seçili odayı silmek istediğinize emin misiniz?=Delete the selected room?
Oda numarasını doldurun.=Enter a room number.
Oda başarıyla eklendi.=Room added.
Bu oda numarası zaten kayıtlı.=This room number already exists.
Önce tablodan bir oda seçin.=Select a room first.
Oda bilgileri güncellendi.=Room updated.
Oda güncellenemedi.=The room could not be updated.
Önce silinecek odayı seçin.=Select the room to delete.
Bu odanın süren veya gelecek rezervasyonu var.=This room has a current or future reservation.
Rezervasyonu İptal Et=Cancel Reservation
Seçili rezervasyonu iptal etmek istediğinize emin misiniz?=Cancel the selected reservation?
Rezervasyon Sil=Delete Reservation
Seçili rezervasyonu silmek istediğinize emin misiniz?=Delete the selected reservation?
Hesap bilgileri güncellendi.=Account updated.
Kullanıcı bulunamadı.=User not found.
Mevcut şifre yanlış.=The current password is wrong.
Ad soyad ve TC kimlik numarası zorunludur.=Full name and ID number are required.
TC kimlik numarası 11 haneli olmalıdır. Yabancı konuklar için pasaport numarası yazın.=The ID number must be 11 digits. Use a passport number for foreign guests.
Geçerli bir telefon numarası giriniz.=Enter a valid phone number.
Oda bulunamadı.=Room not found.
Çıkış tarihi giriş tarihinden sonra olmalıdır.=Check-out must be after check-in.
Giriş tarihi geçmiş bir gün olamaz.=Check-in cannot be in the past.
Bu oda bakımda, bugün için rezervasyon yapılamaz.=This room is under maintenance today.
Kişi sayısı oda kapasitesini aşıyor.=Guest count exceeds room capacity.
Bu oda seçilen tarihlerde dolu.=This room is booked for those dates.
Giriş tarihi henüz gelmedi. Konuk erken geldiyse önce tarihi güncelleyin.=The check-in date has not arrived. Update it first for an early guest.
Bu rezervasyonun tarihi geçmiş. Konuk gelmediyse iptal edin.=This reservation has expired. Cancel it if the guest never arrived.
Rezervasyon başarıyla oluşturuldu.=Reservation created.
Rezervasyon başarıyla güncellendi.=Reservation updated.
Konuk girişi yapıldı.=Guest checked in.
Konuk çıkışı yapıldı. Oda temizliğe alındı.=Guest checked out. Room sent to cleaning.
Rezervasyon iptal edildi.=Reservation cancelled.
Rezervasyon silindi.=Reservation deleted.
Müşteri bulunamadı.=Customer not found.
Rezervasyon oluşturuldu ve konuk odaya alındı.=Reservation created and guest checked in.
Rezervasyon bulunamadı.=Reservation not found.
Tamamlanan veya iptal edilen rezervasyon değiştirilemez.=Completed or cancelled reservations cannot be changed.
Bu rezervasyon için giriş yapılamaz.=Check-in is not possible for this reservation.
Bu rezervasyon için çıkış yapılamaz.=Check-out is not possible for this reservation.
Bu rezervasyon iptal edilemez.=This reservation cannot be cancelled.
Konuk otelde. Silmeden önce çıkışını yapın.=The guest is in house. Check out before deleting.
Tamamlanan rezervasyon gelir kaydıdır, silinemez.=A completed reservation is a revenue record and cannot be deleted.
Oda hâlâ dolu. Önce içerideki konuğun çıkışını yapın.=The room is still occupied. Check out the current guest first.
Oda temizlikte. Temizlik bitince giriş yapılabilir.=The room is being cleaned. Check in when done.
Oda bakımda. Önce rezervasyonu başka bir odaya alın.=The room is under maintenance. Move the reservation first.
Konuk otelde. Yalnızca çıkış tarihi, kişi sayısı ve not değiştirilebilir.=Guest is in house. Only check-out date, guest count and note can change.
Çıkış tarihi geçmiş bir gün olamaz.=Check-out cannot be in the past.
Kapasite, açık rezervasyonlardaki kişi sayısından az olamaz.=Capacity cannot be lower than the guest count of open reservations.
Bugünü kapsayan rezervasyonu olan oda bakıma alınamaz. Önce rezervasyonu taşıyın.=A room booked for today cannot go to maintenance. Move the reservation first.
Bu odanın ileri tarihli rezervasyonu var. Yine de bakıma alınsın mı?=This room has future reservations. Put it under maintenance anyway?
Başka bir kayıt işlemi sürüyor. Birkaç saniye sonra tekrar deneyin.=Another booking is in progress. Try again in a few seconds.
Eski Kayıtları Onaylayın=Review Old Records
Bu kayıtların durumu kesin değil. Doğru durumu seçin; emin olmadıklarınızı sonraya bırakın.=The status of these records is uncertain. Choose the correct one or decide later.
Eski Durum=Old Status
Yeni Durum=New Status
Sonra karar ver=Decide later
Sonra=Later
Çıkış tarihi gelmemiş kayıt tamamlandı sayılamaz.=A record cannot be completed before its check-out date.
Bu kayıt şu anda konaklıyor olamaz.=This record cannot be staying right now.
Ana Sayfa=Home
Rezervasyonlar=Reservations
Müşteriler=Customers
Odalar=Rooms
Raporlar=Reports
Ayarlar=Settings
Müşteri Yönetimi=Customer Management
Oda Yönetimi=Room Management
Rezervasyon Yönetimi=Reservation Management
Hoş Geldiniz=Welcome
Pazartesi=Monday
Salı=Tuesday
Çarşamba=Wednesday
Perşembe=Thursday
Cuma=Friday
Cumartesi=Saturday
Pazar=Sunday
No=No
Müşteri=Customer
Müsait=Available
Oda=Room
Kişi=Guests
Giriş=Check-in
Çıkış=Check-out
Gece=Nights
Gecelik=Nightly
Tutar=Total
Durum=Status
Not=Note
Müşteri No=Customer No
Ad Soyad=Full Name
Telefon=Phone
E-Posta=E-mail
TC Kimlik No=ID Number
Kayıt Tarihi=Registered
Oda No=Room No
Oda Tipi=Room Type
Kapasite=Capacity
Fiyat=Price
Açıklama=Description
Oda Fiyatları=Room Prices
Tek Kişilik=Single
Çift Kişilik=Double
Üç Kişilik=Triple
Suit=Suite
Aile Odası=Family Room
Boş=Vacant
Dolu=Occupied
Temizlikte=Cleaning
Bakımda=Maintenance
Beklemede=Pending
Konaklıyor=Staying
Tamamlandı=Completed
İptal=Cancelled
Açık=Light
Koyu=Dark
Hata=Error
Uyarı=Warning
Başarılı=Success
Eksik Bilgi=Missing Information
İşlem Başarısız=Operation Failed
İşlem tamamlanamadı:=The operation could not be completed:
Gelir Raporu=Revenue Report
Toplam Gelir=Total Revenue
Tamamlanan Konaklama=Completed Stays
Ortalama Gecelik Gelir=Average Nightly Revenue
Beklenen Gelir=Expected Revenue
Oluşturma tarihi=Created on
PDF Olarak Kaydet=Save as PDF
PDF kaydedilemedi.=The PDF could not be saved.
Rapor kaydedildi:=Report saved:
Ayarlar kaydedildi.=Settings saved.
Oda seçin=Select a room
{} gece={} nights
Daha sonra gelecek=Arriving later
Şimdi giriş yapıyor=Checking in now
Kullanıcı Adı=Username
Şifre=Password
Giriş Yap=Sign In
Hesap Oluştur=Create Account
Girişe Dön=Back to Sign In
Şifre (Tekrar)=Confirm Password
Yönetici Şifresi=Administrator Password
Personel=Staff
Bu kullanıcı adı zaten kullanılıyor.=This username is already taken.
Şifre en az 8 karakter olmalıdır.=The password must be at least 8 characters.
Şifreler birbiriyle eşleşmiyor.=The passwords do not match.
Yönetici şifresi yanlış.=Wrong administrator password.
Hesap oluşturuldu. Giriş yapabilirsiniz.=Account created. You can sign in.
Kullanıcı adı 3-20 karakter olmalı; harf, rakam, nokta veya alt çizgi içerebilir.=Username must be 3-20 characters: letters, digits, dot or underscore.
Çevrimiçi=Online
Oturum açılışı=Signed in
Hesaptan Çıkış Yap=Sign Out
Uygulamayı Kapat=Quit Application
Çıkış yapmak istediğinize emin misiniz?=Are you sure you want to sign out?
Otel Rezervasyon Sistemi=Hotel Reservation System
Kullanıcı adı veya şifre yanlış.=Wrong username or password."""

_EN = dict(
    line.replace("\\n", "\n").split("=", 1) for line in _PAIRS.splitlines()
)


def tr(text):
    if language != "English":
        return text
    core = str(text).strip()
    return str(text).replace(core, _EN[core]) if core in _EN else text


tr_value = tr


def fold(text):
    text = str(text).replace("İ", "i").replace("I", "ı")
    return text.lower().replace("ı", "i")


def format_date(value):
    parts = str(value).split("-")
    return ".".join(reversed(parts)) if len(parts) == 3 else str(value)


def select_value(combo, value):
    index = combo.findData(value)
    if index < 0:
        index = combo.findText(str(value))
    if index >= 0:
        combo.setCurrentIndex(index)


def _add(read, write):
    text = read()
    if text:
        _texts.append([read, write, text, text])


# Arayüz dosyasındaki özgün metinleri saklar
def register(root):
    for w in [root] + root.findChildren(QWidget):
        _add(w.windowTitle, w.setWindowTitle)
        if isinstance(w, (QLabel, QAbstractButton)):
            _add(w.text, w.setText)
        elif isinstance(w, QLineEdit):
            _add(w.placeholderText, w.setPlaceholderText)
        elif isinstance(w, QGroupBox):
            _add(w.title, w.setTitle)
        elif isinstance(w, QComboBox):
            for i in range(w.count()):
                if w.itemData(i) is None:
                    w.setItemData(i, w.itemText(i))
                _add(lambda w=w, i=i: w.itemText(i),
                     lambda t, w=w, i=i: w.setItemText(i, t))


def apply(name):
    global language
    language = name
    for entry in _texts:
        read, write, original, last = entry
        # Kodun sonradan değiştirdiği metinlere dokunulmaz
        if read() == last:
            entry[3] = tr(original)
            write(entry[3])
