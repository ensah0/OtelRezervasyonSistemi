from datetime import datetime, timedelta
from functools import wraps

from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from database import (
    reservations_collection,
    rooms_collection,
    customers_collection,
    settings_collection
)

# Rezervasyonun yaşam döngüsü:
#   Beklemede -> Konaklıyor -> Tamamlandı
#   Beklemede -> İptal
WAITING = "Beklemede"
STAYING = "Konaklıyor"
COMPLETED = "Tamamlandı"
CANCELLED = "İptal"

# Odayı artık tutmayan durumlar
CLOSED = [COMPLETED, CANCELLED]


# İki bilgisayar aynı anda kayıt yapıp aynı odayı satamasın
def locked(action):

    @wraps(action)
    def wrapper(*args, **kwargs):
        key = {"_id": "booking_lock"}
        now = datetime.now()
        # Yarıda kalmış eski kilit temizlenir
        settings_collection.delete_one(
            {**key, "until": {"$lt": now}}
        )
        try:
            settings_collection.insert_one(
                {**key, "until": now + timedelta(seconds=30)}
            )
        except DuplicateKeyError:
            return False, "Başka bir kayıt işlemi sürüyor. Birkaç saniye sonra tekrar deneyin."
        try:
            return action(*args, **kwargs)
        finally:
            settings_collection.delete_one(key)

    return wrapper


def today_text():
    return datetime.now().strftime("%Y-%m-%d")


# İki tarih arasındaki gece sayısı
def count_nights(check_in, check_out):

    start = datetime.strptime(check_in, "%Y-%m-%d")
    end = datetime.strptime(check_out, "%Y-%m-%d")

    return (end - start).days


# Rezervasyonun yapıldığı günkü gecelik fiyat
def get_nightly_price(reservation):

    if reservation.get("nightly_price"):
        return float(reservation["nightly_price"])

    # Eski kayıtlarda yalnızca toplam tutar vardır
    nights = count_nights(reservation["check_in"], reservation["check_out"])
    return float(reservation.get("total_price", 0)) / max(nights, 1)


def get_reservation(reservation_id):
    return reservations_collection.find_one({"_id": ObjectId(reservation_id)})


# Tüm rezervasyonları getir
def get_all_reservations():
    return list(
        reservations_collection.find().sort("created_at", -1)
    )


# Müşterinin veya odanın süren ya da gelecek rezervasyonu var mı?
def has_active_reservation(query):

    return reservations_collection.find_one({
        **query,
        "$or": [
            {"status": STAYING},
            {
                "status": {"$nin": CLOSED},
                "check_out": {"$gt": today_text()}
            }
        ]
    }) is not None


# Odada şu anda konaklayan var mı?
def is_room_in_use(room_number):

    return reservations_collection.find_one({
        "room_number": room_number,
        "status": STAYING
    }) is not None


# Verilen tarihlerde dolu olan oda numaraları
def get_busy_rooms(check_in, check_out, exclude_id=None):

    query = {
        "status": {"$nin": CLOSED},
        "check_in": {"$lt": check_out},
        "check_out": {"$gt": check_in}
    }

    if exclude_id:
        query["_id"] = {"$ne": ObjectId(exclude_id)}

    busy = {
        r.get("room_number") for r in reservations_collection.find(query)
    }

    # Çıkışı geciken konuk odadan ayrılmadı: oda bugün için hâlâ dolu
    if check_in <= today_text():
        overdue = {"status": STAYING, "check_out": {"$lt": today_text()}}

        if exclude_id:
            overdue["_id"] = {"$ne": ObjectId(exclude_id)}

        busy |= {
            r.get("room_number")
            for r in reservations_collection.find(overdue)
        }

    return busy


# Tarih, oda, kapasite ve çakışma kurallarının tamamı
def check_booking(
    room, check_in, check_out, guest_count,
    exclude_id=None, check_past=True
):
    if not room:
        return "Oda bulunamadı."

    if check_in >= check_out:
        return "Çıkış tarihi giriş tarihinden sonra olmalıdır."

    if check_past and check_in < today_text():
        return "Giriş tarihi geçmiş bir gün olamaz."

    if room.get("status") == "Bakımda" and check_in <= today_text():
        return "Bu oda bakımda, bugün için rezervasyon yapılamaz."

    if int(guest_count) > int(room.get("capacity", 1)):
        return "Kişi sayısı oda kapasitesini aşıyor."

    if room["room_number"] in get_busy_rooms(check_in, check_out, exclude_id):
        return "Bu oda seçilen tarihlerde dolu."

    return None


# Konuk şu anda odaya alınabilir mi?
def check_arrival(room, check_in, check_out):

    if not room:
        return "Oda bulunamadı."

    if check_in > today_text():
        return "Giriş tarihi henüz gelmedi. Konuk erken geldiyse önce tarihi güncelleyin."

    if check_out <= today_text():
        return "Bu rezervasyonun tarihi geçmiş. Konuk gelmediyse iptal edin."

    return {
        "Dolu": "Oda hâlâ dolu. Önce içerideki konuğun çıkışını yapın.",
        "Temizlikte": "Oda temizlikte. Temizlik bitince giriş yapılabilir.",
        "Bakımda": "Oda bakımda. Önce rezervasyonu başka bir odaya alın."
    }.get(room.get("status"))


# Rezervasyon ekle. status "Konaklıyor" ise konuk hemen odaya alınır.
@locked
def add_reservation(
    customer_id, room_number, check_in, check_out,
    note, guest_count, status=WAITING
):
    customer = customers_collection.find_one({"_id": ObjectId(customer_id)})

    if not customer:
        return False, "Müşteri bulunamadı."

    room = rooms_collection.find_one({"room_number": room_number})
    error = check_booking(room, check_in, check_out, guest_count)

    if not error and status == STAYING:
        error = check_arrival(room, check_in, check_out)

    if error:
        return False, error

    price = float(room.get("price", 0))

    reservations_collection.insert_one({
        "customer_id": str(customer["_id"]),
        "customer_name": customer.get("full_name", ""),
        "identity_number": customer.get("identity_number", ""),
        "room_number": room_number,
        "check_in": check_in,
        "check_out": check_out,
        "nightly_price": price,
        "total_price": price * count_nights(check_in, check_out),
        "note": note,
        "status": status,
        "guest_count": int(guest_count),
        "created_at": datetime.now()
    })

    if status == STAYING:
        set_room_status(room_number, "Dolu")
        return True, "Rezervasyon oluşturuldu ve konuk odaya alındı."

    return True, "Rezervasyon başarıyla oluşturuldu."


# Rezervasyon güncelle
@locked
def update_reservation(
    reservation_id, customer_id, room_number,
    check_in, check_out, note, guest_count
):
    reservation = get_reservation(reservation_id)

    if not reservation:
        return False, "Rezervasyon bulunamadı."

    if reservation.get("status") in CLOSED:
        return False, "Tamamlanan veya iptal edilen rezervasyon değiştirilemez."

    if reservation.get("status") == STAYING:

        if (
            customer_id != reservation.get("customer_id", customer_id)
            or room_number != reservation.get("room_number")
            or check_in != reservation.get("check_in")
        ):
            return False, (
                "Konuk otelde. Yalnızca çıkış tarihi, kişi sayısı "
                "ve not değiştirilebilir."
            )

        if check_out < today_text():
            return False, "Çıkış tarihi geçmiş bir gün olamaz."

    customer = customers_collection.find_one({"_id": ObjectId(customer_id)})

    if not customer:
        return False, "Müşteri bulunamadı."

    room = rooms_collection.find_one({"room_number": room_number})

    # Giriş tarihi değişmediyse başlamış rezervasyon da düzenlenebilir
    error = check_booking(
        room, check_in, check_out, guest_count,
        exclude_id=reservation_id,
        check_past=check_in != reservation.get("check_in")
    )

    if error:
        return False, error

    # Oda değişmedikçe anlaşılan fiyat korunur
    if room_number == reservation.get("room_number"):
        price = get_nightly_price(reservation)
    else:
        price = float(room.get("price", 0))

    reservations_collection.update_one(
        {"_id": reservation["_id"]},
        {
            "$set": {
                "customer_id": customer_id,
                "customer_name": customer.get("full_name", ""),
                "identity_number": customer.get("identity_number", ""),
                "room_number": room_number,
                "check_in": check_in,
                "check_out": check_out,
                "nightly_price": price,
                "total_price": price * count_nights(check_in, check_out),
                "note": note,
                "guest_count": int(guest_count),
                "updated_at": datetime.now()
            }
        }
    )

    return True, "Rezervasyon başarıyla güncellendi."


def set_room_status(room_number, status):
    rooms_collection.update_one(
        {"room_number": room_number},
        {"$set": {"status": status, "updated_at": datetime.now()}}
    )


def _set_status(reservation, status, **changes):
    reservations_collection.update_one(
        {"_id": reservation["_id"]},
        {"$set": {"status": status, "updated_at": datetime.now(), **changes}}
    )


# Konuk geldi: rezervasyon "Konaklıyor", oda "Dolu" olur
@locked
def check_in_guest(reservation_id):

    reservation = get_reservation(reservation_id)

    if not reservation or reservation.get("status") != WAITING:
        return False, "Bu rezervasyon için giriş yapılamaz."

    room = rooms_collection.find_one({
        "room_number": reservation["room_number"]
    })

    error = check_arrival(
        room, reservation["check_in"], reservation["check_out"]
    )

    if error:
        return False, error

    _set_status(reservation, STAYING, checked_in_at=datetime.now())
    set_room_status(reservation["room_number"], "Dolu")

    return True, "Konuk girişi yapıldı."


# Bugün çıkış yapılırsa kalınan gece ve ödenecek tutar (en az 1 gece)
def get_bill(reservation):

    nights = max(count_nights(reservation["check_in"], today_text()), 1)
    return nights, nights * get_nightly_price(reservation)


# Konuk ayrıldı: rezervasyon "Tamamlandı", oda "Temizlikte" olur
def check_out_guest(reservation_id):

    reservation = get_reservation(reservation_id)

    if not reservation or reservation.get("status") != STAYING:
        return False, "Bu rezervasyon için çıkış yapılamaz."

    nights, total = get_bill(reservation)

    _set_status(
        reservation, COMPLETED,
        check_out=today_text(),
        nightly_price=get_nightly_price(reservation),
        total_price=total,
        checked_out_at=datetime.now(),
        exchange_rates=(settings_collection.find_one(
            {"_id": "hotel_settings"}
        ) or {}).get("exchange_rates", {})
    )
    set_room_status(reservation["room_number"], "Temizlikte")

    return True, "Konuk çıkışı yapıldı. Oda temizliğe alındı."


# Henüz gelmemiş konuğun rezervasyonunu iptal et
def cancel_reservation(reservation_id):

    reservation = get_reservation(reservation_id)

    if not reservation or reservation.get("status") != WAITING:
        return False, "Bu rezervasyon iptal edilemez."

    _set_status(reservation, CANCELLED)

    return True, "Rezervasyon iptal edildi."


# Rezervasyon sil
def delete_reservation(reservation_id):

    reservation = get_reservation(reservation_id)

    if not reservation:
        return False, "Rezervasyon bulunamadı."

    if reservation.get("status") == STAYING:
        return False, "Konuk otelde. Silmeden önce çıkışını yapın."

    # Tamamlanan konaklama gelir kaydıdır; silinirse rapor eksilir
    if reservation.get("status") == COMPLETED:
        return False, "Tamamlanan rezervasyon gelir kaydıdır, silinemez."

    reservations_collection.delete_one({"_id": reservation["_id"]})

    return True, "Rezervasyon silindi."


# Ana sayfadaki günlük özet
def get_today_summary():

    today = today_text()
    count = reservations_collection.count_documents

    return {
        "arrivals": count({
            "status": WAITING,
            "check_in": {"$lte": today},
            "check_out": {"$gt": today}
        }),
        "noshow": count({"status": WAITING, "check_out": {"$lte": today}}),
        "departures": count({"status": STAYING, "check_out": today}),
        "overdue": count({"status": STAYING, "check_out": {"$lt": today}})
    }
