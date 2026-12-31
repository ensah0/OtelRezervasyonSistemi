from datetime import datetime
from database import rooms_collection, reservations_collection
from models.reservation import (
    CLOSED, STAYING,
    get_busy_rooms, has_active_reservation, is_room_in_use, today_text
)


def add_room(room_number, room_type, capacity, price, status, description):

    if rooms_collection.find_one({"room_number": room_number}):
        return False

    room = {
        "room_number": room_number,
        "room_type": room_type,
        "capacity": int(capacity),
        "price": float(price),
        "status": status,
        "description": description,
        "created_at": datetime.now()
    }

    rooms_collection.insert_one(room)
    return True


def _room_order(room):
    number = str(room.get("room_number", ""))
    return (0, int(number), "") if number.isdecimal() else (1, 0, number)


def get_all_rooms():
    return sorted(rooms_collection.find(), key=_room_order)


def get_available_rooms(check_in, check_out, guest_count, exclude_id=None):

    if check_in >= check_out:
        return []

    busy = get_busy_rooms(check_in, check_out, exclude_id)

    return [
        room for room in get_all_rooms()
        if room["room_number"] not in busy
        and int(room.get("capacity", 1)) >= int(guest_count)
        and not (room.get("status") == "Bakımda" and check_in <= today_text())
    ]


def check_room_change(room_number, capacity, status):

    today = today_text()
    active = [
        r for r in reservations_collection.find({
            "room_number": room_number,
            "status": {"$nin": CLOSED}
        })
        if r.get("status") == STAYING or r.get("check_out", "") > today
    ]

    if any(int(r.get("guest_count", 1)) > int(capacity) for r in active):
        return "Kapasite, açık rezervasyonlardaki kişi sayısından az olamaz.", None

    if status == "Bakımda" and active:
        if any(r.get("check_in", "") <= today for r in active):
            return "Bugünü kapsayan rezervasyonu olan oda bakıma alınamaz. Önce rezervasyonu taşıyın.", None
        return None, "Bu odanın ileri tarihli rezervasyonu var. Yine de bakıma alınsın mı?"

    return None, None


def update_room(room_number, room_type, capacity, price, status, description):

    room = rooms_collection.find_one({"room_number": room_number})

    if not room or check_room_change(room_number, capacity, status)[0]:
        return False

    # İçinde konuk olan oda, çıkış yapılana kadar dolu kalır
    if is_room_in_use(room_number):
        status = "Dolu"

    result = rooms_collection.update_one(
        {"room_number": room_number},
        {
            "$set": {
                "room_type": room_type,
                "capacity": int(capacity),
                "price": float(price),
                "status": status,
                "description": description,
                "updated_at": datetime.now()
            }
        }
    )

    return result.matched_count > 0


def delete_room(room_number):

    if has_active_reservation({"room_number": room_number}):
        return False

    result = rooms_collection.delete_one({
        "room_number": room_number
    })

    return result.deleted_count > 0


def finish_cleaning(room_number):

    result = rooms_collection.update_one(
        {"room_number": room_number, "status": "Temizlikte"},
        {"$set": {"status": "Boş", "updated_at": datetime.now()}}
    )

    return result.matched_count > 0


def get_room_statistics():

    count = rooms_collection.count_documents

    return {
        "total": count({}),
        "available": count({"status": "Boş"}),
        "occupied": count({"status": "Dolu"}),
        "unavailable": count({"status": {"$in": ["Bakımda", "Temizlikte"]}})
    }
