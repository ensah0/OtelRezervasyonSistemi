from datetime import datetime

from bson import ObjectId

from database import reservations_collection, rooms_collection
from models.reservation import (
    CANCELLED, COMPLETED, STAYING, WAITING,
    get_busy_rooms, is_room_in_use, set_room_status, today_text
)

KNOWN = [WAITING, STAYING, COMPLETED, CANCELLED]


# Yalnızca yazım farkları düzeltilir; başka hiçbir durum tahmin edilmez
def migrate():
    names = {s.replace("İ", "i").lower(): s for s in KNOWN}
    names["iptal edildi"] = CANCELLED

    for r in list(reservations_collection.find({"status": {"$nin": KNOWN}})):
        old = str(r.get("status", ""))
        status = names.get(old.strip().replace("İ", "i").lower())
        if status:
            reservations_collection.update_one(
                {"_id": r["_id"]}, {"$set": {"status": status}}
            )


# Onay bekleyenler: tanınmayanlar ve önceki sürümün tahminle çevirdikleri
def get_pending():
    return [
        r for r in reservations_collection.find()
        if r.get("status") not in KNOWN
        or ("legacy_status" in r and not r.get("reviewed"))
    ]


# Yöneticinin seçtiği durumu uygular
def resolve(reservation_id, status):
    r = reservations_collection.find_one({"_id": ObjectId(reservation_id)})
    number = r.get("room_number")
    check_in, check_out = r.get("check_in", ""), r.get("check_out", "")
    today = today_text()

    if status == COMPLETED and check_out > today:
        return False, "Çıkış tarihi gelmemiş kayıt tamamlandı sayılamaz."

    if status == STAYING:
        others = reservations_collection.count_documents({
            "_id": {"$ne": r["_id"]},
            "room_number": number, "status": STAYING
        })
        if check_in > today or others:
            return False, "Bu kayıt şu anda konaklıyor olamaz."

    if (status == WAITING and check_out > today
            and number in get_busy_rooms(check_in, check_out, reservation_id)):
        return False, "Bu oda seçilen tarihlerde dolu."

    reservations_collection.update_one({"_id": r["_id"]}, {"$set": {
        "status": status, "reviewed": True,
        "legacy_status": r.get("legacy_status", r.get("status", "")),
        "updated_at": datetime.now()
    }})

    room = rooms_collection.find_one({"room_number": number})
    if status == STAYING:
        set_room_status(number, "Dolu")
    elif room and room.get("status") == "Dolu" and not is_room_in_use(number):
        set_room_status(number, "Temizlikte" if status == COMPLETED else "Boş")

    return True, ""
