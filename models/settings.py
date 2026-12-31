import hashlib
import re
import secrets



from database import users_collection

from datetime import datetime
from database import settings_collection, rooms_collection

DEFAULT_PASSWORD = "admin123"


PRICE_FACTORS = {
    "Tek Kişilik": 1.0,
    "Çift Kişilik": 1.35,
    "Üç Kişilik": 1.7,
    "Suit": 2.6,
    "Aile Odası": 2.1
}


def get_settings():
    settings = settings_collection.find_one({"_id": "hotel_settings"})

    if not settings:
        settings = {
            "_id": "hotel_settings",
            "hotel_name": "RESERVO",
            "address": "",
            "email": "",
            "nightly_price": 2800,
            "language": "Türkçe",
            "currency": "TRY",
            "theme": "Açık",
            "exchange_rates": {}
        }

        settings_collection.insert_one(settings)

    return settings


def update_settings(hotel_name, address, email):
    settings_collection.update_one(
        {"_id": "hotel_settings"},
        {
            "$set": {
                "hotel_name": hotel_name,
                "address": address,
                "email": email,
                "updated_at": datetime.now()
            }
        },
        upsert=True
    )

    return True


def get_room_prices():

    settings = get_settings()
    base = float(settings.get("nightly_price", 2800))
    saved = settings.get("room_prices", {})

    return {
        room_type: float(
            saved.get(room_type) or max(round(base * factor, -2), 100)
        )
        for room_type, factor in PRICE_FACTORS.items()
    }


def update_room_prices(prices):

    old_prices = get_room_prices()
    updated = special = 0

    for room_type, price in prices.items():

        if price == old_prices[room_type]:
            continue

        special += rooms_collection.count_documents({
            "room_type": room_type,
            "price": {"$nin": [old_prices[room_type], price]}
        })

        updated += rooms_collection.update_many(
            {"room_type": room_type, "price": old_prices[room_type]},
            {"$set": {"price": price, "updated_at": datetime.now()}}
        ).matched_count

    settings_collection.update_one(
        {"_id": "hotel_settings"},
        {"$set": {"room_prices": prices, "updated_at": datetime.now()}},
        upsert=True
    )

    return updated, special


def update_preferences(language, currency, theme, exchange_rate=None):

    changes = {
        "language": language,
        "currency": currency,
        "theme": theme,
        "updated_at": datetime.now()
    }

    if exchange_rate:
        changes[f"exchange_rates.{currency}"] = float(exchange_rate)

    settings_collection.update_one(
        {"_id": "hotel_settings"},
        {"$set": changes},
        upsert=True
    )


def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        310000
    ).hex()

    return salt, hashed


def get_user(username):

    return users_collection.find_one({
        "username": username
    })


def get_admin_user():

    return users_collection.find_one(
        {"role": "admin"},
        sort=[("_id", 1)]
    )


def verify_password(username, password):

    user = get_user(username)

    if not user:
        return False

    salt, hashed = hash_password(
        password,
        user["salt"]
    )

    return secrets.compare_digest(
        hashed,
        user["password"]
    )


def verify_login(username, password):

    user = get_user(username)
    admin = get_admin_user()

    if not user or not (
        user.get("role") == "personel"
        or (admin and user["_id"] == admin["_id"])
    ):
        return False

    return verify_password(username, password)


def check_username(username, user=None):

    if not re.fullmatch(r"[\w.]{3,20}", username):
        return "Kullanıcı adı 3-20 karakter olmalı; harf, rakam, nokta veya alt çizgi içerebilir."

    taken = [
        u["username"].casefold() for u in users_collection.find()
        if not user or u["_id"] != user["_id"]
    ]

    # "admin" adı yalnızca yönetici hesabına ayrılmıştır
    if not user or user.get("role") != "admin":
        taken.append("admin")

    if username.casefold() in taken:
        return "Bu kullanıcı adı zaten kullanılıyor."

    return None


def create_user(username, password, confirm, admin_password):

    error = check_username(username)

    if error:
        return False, error

    if len(password) < 8:
        return False, "Şifre en az 8 karakter olmalıdır."

    if password != confirm:
        return False, "Şifreler birbiriyle eşleşmiyor."

    admin = get_admin_user()

    if not admin or not verify_password(admin["username"], admin_password):
        return False, "Yönetici şifresi yanlış."

    salt, hashed = hash_password(password)

    users_collection.insert_one({
        "username": username,
        "password": hashed,
        "salt": salt,
        "role": "personel"
    })

    return True, "Hesap oluşturuldu. Giriş yapabilirsiniz."


def update_user_password(username, new_password):

    salt, hashed = hash_password(new_password)

    result = users_collection.update_one(
        {"username": username},
        {
            "$set": {
                "password": hashed,
                "salt": salt
            }
        }
    )

    return result.modified_count > 0

def create_default_admin():

    if get_admin_user() or get_user("admin"):
        return

    salt, hashed = hash_password(DEFAULT_PASSWORD)

    users_collection.insert_one({
        "username": "admin",
        "password": hashed,
        "salt": salt,
        "role": "admin"
    })

def update_user_credentials(
    current_username,
    current_password,
    new_username,
    new_password=None
):
    user = get_user(current_username)

    if not user:
        return False, "Kullanıcı bulunamadı."

    if not verify_password(current_username, current_password):
        return False, "Mevcut şifre yanlış."

    if new_username != current_username:
        error = check_username(new_username, user)

        if error:
            return False, error

    update_data = {
        "username": new_username
    }

    if new_password:
        salt, hashed = hash_password(new_password)

        update_data["password"] = hashed
        update_data["salt"] = salt

    users_collection.update_one(
        {"_id": user["_id"]},
        {"$set": update_data}
    )

    return True, "Hesap bilgileri güncellendi."
