import re
from datetime import datetime

from database import customers_collection, reservations_collection
from models.reservation import has_active_reservation


def is_valid_email(email):
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is not None


def check_customer(
    full_name, phone, email, identity_number, check_identity=True
):

    if not full_name or not identity_number:
        return "Ad soyad ve TC kimlik numarası zorunludur."

    if check_identity and not (
        re.fullmatch(r"[1-9][0-9]{10}", identity_number)
        or re.fullmatch(r"(?=.*[A-Za-z])[A-Za-z0-9]{5,20}", identity_number)
    ):
        return "TC kimlik numarası 11 haneli olmalıdır. Yabancı konuklar için pasaport numarası yazın."

    if phone and not 10 <= len(re.sub(r"\D", "", phone)) <= 15:
        return "Geçerli bir telefon numarası giriniz."

    if email and not is_valid_email(email):
        return "Geçerli bir e-posta adresi giriniz."

    return None


def add_customer(full_name, phone, email, identity_number, address):

    if customers_collection.find_one({
        "identity_number": identity_number
    }):
        return False

    customer = {
        "full_name": full_name,
        "phone": phone,
        "email": email,
        "identity_number": identity_number,
        "address": address,
        "created_at": datetime.now()
    }

    result = customers_collection.insert_one(customer)

    customer_no = str(result.inserted_id)[-6:].upper()

    customers_collection.update_one(
        {"_id": result.inserted_id},
        {"$set": {"customer_no": customer_no}}
    )

    return True


def get_all_customers():

    return list(
        customers_collection.find().sort("created_at", -1)
    )


def update_customer(
    identity_number, full_name, phone, email, address, new_identity_number
):
    if new_identity_number != identity_number and customers_collection.find_one({
        "identity_number": new_identity_number
    }):
        return False

    result = customers_collection.update_one(
        {"identity_number": identity_number},
        {
            "$set": {
                "identity_number": new_identity_number,
                "full_name": full_name,
                "phone": phone,
                "email": email,
                "address": address,
                "updated_at": datetime.now()
            }
        }
    )

    reservations_collection.update_many(
        {"identity_number": identity_number},
        {
            "$set": {
                "customer_name": full_name,
                "identity_number": new_identity_number
            }
        }
    )

    return result.matched_count > 0


def delete_customer(identity_number):

    if has_active_reservation({"identity_number": identity_number}):
        return False

    result = customers_collection.delete_one(
        {"identity_number": identity_number}
    )

    return result.deleted_count > 0


def get_total_customers():

    return customers_collection.count_documents({})