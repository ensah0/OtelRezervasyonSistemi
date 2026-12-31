from database import reservations_collection
from models.reservation import (
    COMPLETED, STAYING, WAITING,
    count_nights, get_bill, get_nightly_price, today_text
)


# Verilen aralıkta çıkışı yapılan (geliri kesinleşen) konaklamalar
def get_completed_stays(start, end):

    stays = []

    for r in reservations_collection.find({
        "status": COMPLETED,
        "check_out": {"$gte": start, "$lte": end}
    }).sort("check_out", -1):

        # Aynı gün giriş-çıkış bir gece sayılır
        nights = max(count_nights(r["check_in"], r["check_out"]), 1)

        stays.append({
            "no": str(r["_id"])[-6:].upper(),
            "customer_name": r.get("customer_name", ""),
            "room_number": r.get("room_number", ""),
            "check_in": r.get("check_in", ""),
            "check_out": r.get("check_out", ""),
            "nights": nights,
            "nightly_price": get_nightly_price(r),
            "rates": r.get("exchange_rates"),
            "total": float(r.get("total_price", 0))
        })

    return stays


# Henüz tahsil edilmemiş: konaklayanlar ve süresi geçmemiş bekleyenler
def get_expected_revenue():

    total = 0.0

    for r in reservations_collection.find({
        "status": {"$in": [WAITING, STAYING]}
    }):
        if r["status"] == STAYING:
            # Çıkışı geciken konuğun ek geceleri de hesaba katılır
            if r["check_out"] < today_text():
                total += get_bill(r)[1]
            else:
                total += float(r.get("total_price", 0))
        elif r["check_out"] > today_text():
            total += float(r.get("total_price", 0))

    return total
