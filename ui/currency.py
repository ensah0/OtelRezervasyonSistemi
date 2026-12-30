import re

from ui import i18n

SYMBOLS = {"TRY": "₺", "USD": "$", "EUR": "€"}
_code, _rate = "TRY", 1.0   # 1 birim döviz = _rate TL


def configure(code, rate=None):
    global _code, _rate
    if code != "TRY" and rate:
        _code, _rate = code, float(rate)
    else:
        _code, _rate = "TRY", 1.0


def symbol():
    return SYMBOLS[_code]


def localize(text):
    if i18n.language == "English":
        return text
    return text.translate(str.maketrans(",.", ".,"))


# Veritabanındaki tutarlar TL'dir. rates verilirse o günkü kur kullanılır.
def convert(value, rates=None):
    rate = _rate if _code == "TRY" else (rates or {}).get(_code, _rate)
    return float(value or 0) / rate


def show(amount):
    text = f"{amount:,.2f}".removesuffix(".00")
    return f"{localize(text)} {symbol()}"


def money(value, rates=None):
    return show(convert(value, rates))


def edit_text(value):
    text = f"{float(value or 0) / _rate:.2f}".removesuffix(".00")
    return localize(text)


# "1500.50", "1.500,50" ve "1.500" doğru okunur
def parse_price(text):
    text = text.strip().replace(" ", "")
    group, decimal = (",", ".") if i18n.language == "English" else (".", ",")

    if "." in text and "," in text:
        decimal = max(".,", key=text.rfind)
        text = text.replace("," if decimal == "." else ".", "")
    elif re.fullmatch(rf"\d{{1,3}}({re.escape(group)}\d{{3}})+", text):
        text = text.replace(group, "")

    text = text.replace(",", ".")
    if not re.fullmatch(r"\d+(\.\d+)?", text) or not 0 < float(text) < 1e12:
        raise ValueError
    return float(text)


# Kurda hem 40,50 hem 40.50 kabul edilir
def parse_rate(text):
    number = float(text.strip().replace(",", "."))
    if not 0 < number < 1e9:
        raise ValueError
    return number


def to_try(amount):
    return round(amount * _rate, 2)
