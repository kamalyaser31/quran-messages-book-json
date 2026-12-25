"""يفحص ملف JSON مقابل نص الكتاب ونص المصحف والسكيمة. التشغيل: python scripts/check.py (يحتاج jsonschema)"""
import json
import re
import sys

from jsonschema import Draft202012Validator

from build import BOOK, CORRECTIONS, HEADINGS, OUT, QURAN, REVIEW, ROOT, body_pages, outputs
from quran import MARKS, SEPARATOR, Quran, bones_of, pages_of, trim

quran = Quran(QURAN)
book = json.loads(OUT.read_text(encoding="utf-8"))
corrections = json.loads(CORRECTIONS.read_text(encoding="utf-8"))
records = book["records"]
errors = []


def check(ok, message):
    if not ok:
        errors.append(message)


def letters(text):
    """حروف كلام المؤلف وحده، دون الآيات والضبط والترقيم."""
    text = re.sub(f"[{MARKS}]", "", re.sub("﴿[^﴾]*﴾", "", text))
    return re.sub("[^ء-ي٠-٩ﷺ]", "", text)


# ١. الملفات المنشورة هي ناتج سكربت البناء حرفًا بحرف
for path, text in outputs().items():
    check(path.exists() and path.read_text(encoding="utf-8") == text, f"الملف ليس ناتج البناء: {path.name}")

# ٢. السكيمة المشتركة، وتسلسل المعرّفات
schema = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))
for e in Draft202012Validator(schema).iter_errors(book):
    check(False, f"السكيمة: {e.json_path}: {e.message[:80]}")
check([r["id"] for r in records] == list(range(1, len(records) + 1)), "تسلسل المعرّفات")

# ٣. نص الآيات من المصحف حرفًا بحرف، والمرجع موافق لها
for r in records:
    keys = [a["ayah_key"] for a in r["ayahs"]]
    for a in r["ayahs"]:
        full = quran.text.get(a["ayah_key"], "")
        check(a["ayah_key"] == f"{a['surah_number']}:{a['ayah_number']}", f"مفتاح الآية {a['ayah_key']}")
        check(a["text"] == full if a["is_complete"] else a["text"] in full and a["text"] != trim(full), f"نص الآية {a['ayah_key']}")
    spans = {None if not keys else ";".join(keys), keys and f"{keys[0]}-{keys[-1].split(':')[1]}" or None}
    check(r["reference"] in spans, f"المرجع {r['reference']}")

# ٤. الاقتباسات داخل النص موجودة في المصحف، إلا ما في ملف المراجعة
whole = " ".join(quran.text.values())
reviewed = {x["text"] for x in json.loads(REVIEW.read_text(encoding="utf-8"))}
for r in records:
    for text in r["reflections"]:
        for quote in re.findall("﴿([^﴾]*)﴾", text):
            for part in filter(bones_of, SEPARATOR.split(quote)):
                check(part.strip() in whole or part.strip() in reviewed, f"اقتباس ليس في المصحف، سجل {r['id']}: {part}")

# ٥. كلام المؤلف كله في JSON، ولا كلام فيه من خارج الكتاب
pages = pages_of(BOOK, corrections)
stream = letters("\n".join(HEADINGS.sub("", pages[p]) for p in body_pages(corrections)))
for text in sorted({letters(t) for r in records for t in r["reflections"]}, key=len, reverse=True):
    check(text in stream, f"نص ليس في الكتاب: {text[:60]}")
    stream = stream.replace(text, "|")
check(not stream.strip("|"), f"نص من الكتاب ليس في JSON: {stream.strip('|')[:80]}")

# ٦. سلامة النصوص
for r in records:
    for text in r["reflections"]:
        check(text == text.strip() and not re.search(r"--- Page|^\[|^#|\*", text), f"بقايا تنسيق، سجل {r['id']}")
        check(all(text.count(a) == text.count(b) for a, b in ("﴿﴾", "«»", "()")), f"قوس غير مغلق، سجل {r['id']}")

print("السجلات:", len(records), "| التدبرات:", sum(len(r["reflections"]) for r in records), "| الأخطاء:", len(errors))
for e in errors[:20]:
    print(" -", e)
sys.exit(bool(errors))
