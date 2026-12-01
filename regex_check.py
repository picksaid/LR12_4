"""ИНН физического лица: ровно 12 цифр (контрольные разряды здесь не проверяются).

python regex_check.py
"""
import re
import sys

INN = re.compile(r"\d{12}", re.ASCII)  # re.ASCII: \d не должен ловить арабские и прочие цифры Юникода

VALID = ["123456789012", "000000000000", "771234567890", "500100732259", "780000000001"]
INVALID = ["12345678901", "1234567890123", "12345678901a", "", "1234 5678 9012", "١٢٣٤٥٦٧٨٩٠١٢"]


def is_valid(value: str) -> bool:
    return INN.fullmatch(value) is not None


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # в cp1251-консоли Windows арабские цифры не печатаются
    bad = [v for v in VALID if not is_valid(v)] + [v for v in INVALID if is_valid(v)]
    for v in VALID + INVALID:
        print(f"{v!r:20} -> {'валиден' if is_valid(v) else 'нет'}")
    print("ошибок:", len(bad))
    raise SystemExit(1 if bad else 0)
