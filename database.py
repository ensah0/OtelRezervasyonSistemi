import sys

from PyQt5.QtWidgets import QApplication, QMessageBox
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

# MongoDB bağlantısı
MONGO_URI = "mongodb://localhost:27017/"

try:
    client = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=5000
    )

    # Bağlantıyı kontrol et
    client.admin.command("ping")

    print("MongoDB bağlantısı başarılı!")

    # Veritabanı
    db = client["OtelRezervasyonDB"]

    # Koleksiyonlar
    rooms_collection = db["rooms"]
    customers_collection = db["customers"]
    reservations_collection = db["reservations"]
    settings_collection = db["settings"]
    users_collection = db["users"]

except ConnectionFailure as e:
    print("MongoDB bağlantı hatası:", e)

    # Veritabanı olmadan uygulama çalışamaz: kullanıcıyı uyar ve kapat
    app = QApplication.instance() or QApplication(sys.argv)
    QMessageBox.critical(
        None,
        "Bağlantı Hatası",
        "MongoDB'ye bağlanılamadı.\n"
        "MongoDB servisinin çalıştığından emin olup tekrar deneyin."
    )
    sys.exit(1)
