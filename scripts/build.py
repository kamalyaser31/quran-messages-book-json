"""يبني ملف JSON من نص الكتاب ونص المصحف. التشغيل: python scripts/build.py"""
import json
import re
from pathlib import Path

from quran import Quran, dumps, pages_of, requote, segments

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / "book" / "messages.md"
QURAN = ROOT / "sources" / "hafs-v3.0.json"
CORRECTIONS = ROOT / "data" / "corrections.json"
OUT = ROOT / "json" / "quran-messages.json"
REVIEW = ROOT / "data" / "quote-review.json"
LONGEST = ROOT / "longest verses.md"
HEADINGS = re.compile(r"(?!)")  # ليس في متن هذا الكتاب عناوين

OFFSET = 1  # الرقم المطبوع أسفل الصفحة = رقم صفحة PDF - 1
ABOUT = {
    "title": "رسائل من القرآن",
    "subtitle": None,
    "author": "أدهم شرقاوي",
    "publisher": "دار كلمات للنشر والتوزيع",
    "edition": None,
    "isbn": None,
    "pdf_page_offset": OFFSET,
}


def body_pages(corrections):
    layout = corrections["layout"]
    return [p for p in range(layout["first_page"], layout["last_page"] + 1) if p not in layout["skipped_pages"]]


def parse(pages, layout):
    """رسائل الكتاب: الصفحات، والآية التي تفتتحها إن وُجدت، ونص الرسالة."""
    verseless, middle, items = layout["messages_without_ayah"], layout["mid_page_messages"], []
    for page in body_pages({"layout": layout}):
        body = pages[page]
        if not body:
            continue
        # الرسالة تبدأ من أول الصفحة بآية، إلا صفحات محددة تبدأ فيها من وسطها
        start = r"(?:\A|\n\n)" if page in middle else r"\A"
        parts = re.split(start + r"﴿([^﴾]*)﴾", body)
        if parts[0].strip():
            if page in verseless:
                items.append({"pages": [], "quote": None, "texts": []})
            items[-1]["pages"].append(page)
            items[-1]["texts"].append(parts[0].strip())
        for quote, text in zip(parts[1::2], parts[2::2]):
            items.append({"pages": [page], "quote": quote, "texts": [text.strip()]})
    return items


def join_pages(item, layout):
    """نص الرسالة الممتدة على صفحات. نهاية الصفحة ليست فقرة جديدة إلا بعد جملة تامة أو قبل عنوان."""
    text = item["texts"][0]
    for page, following in zip(item["pages"], item["texts"][1:]):
        if page in layout["sentences_split_by_page_end"]:
            text += " "
        elif re.search(r'[.!؟…:"”»﴾]$', text) or following.startswith("الدرس"):
            text += "\n\n"
        else:
            text += "\n"
        text += following
    return text


def link(quote, quran, only=None):
    """المرجع والآيات. والعبارة المتكررة بلفظها في آيات متفرقة تُذكر مواضعها كلها."""
    parts, ayahs = segments(quote), []
    if len(parts) == 1:
        found = [f for f in quran.find(parts[0]) if not only or f[1][0] in only]
        for score, keys, text in found:
            if score > found[0][0] - 1e-9:
                if len(keys) > 1 or score < 0.9:
                    raise ValueError(f"اقتباس غير واضح الموضع: {quote}")
                ayahs.append(quran.ayah(keys[0], text))
        return ";".join(a["ayah_key"] for a in ayahs), ayahs
    for part in parts:
        top = [f for f in quran.find(part) if f[0] > 0.9]
        score, keys, text = next((f for f in top if ayahs and quran.follows(ayahs[-1]["ayah_key"], f[1][0])), top[0])
        ayahs.append(quran.ayah(keys[0], text))
    keys = [a["ayah_key"] for a in ayahs]
    if not all(quran.follows(a, b) for a, b in zip(keys, keys[1:])):
        raise ValueError(f"آيات غير متتابعة: {quote}")
    return f"{keys[0]}-{keys[-1].split(':')[1]}", ayahs


def build():
    quran = Quran(QURAN)
    corrections = json.loads(CORRECTIONS.read_text(encoding="utf-8"))
    overrides = {r["page"]: r["ayah_keys"] for r in corrections["references"]}
    review, records = [], []
    for item in parse(pages_of(BOOK, corrections), corrections["layout"]):
        reference, ayahs = link(item["quote"], quran, overrides.pop(item["pages"][0], None)) if item["quote"] else (None, [])
        near = [a["ayah_key"] for a in ayahs]
        printed = [p - OFFSET for p in item["pages"]]
        text = requote(join_pages(item, corrections["layout"]), quran, near, review, {"page": printed[0], "ayah_keys": near})
        records.append({"id": len(records) + 1, "reference": reference, "ayahs": ayahs,
                        "word_meanings": [], "reflections": [text], "pages": printed})
    if overrides:
        raise ValueError(f"مراجع لم تُستعمل: {list(overrides)}")
    book = {"schema_version": "1.0.0", "book": ABOUT, "quran_text": quran.about(), "records": records}
    return book, review


def longest(records, limit=20):
    size = lambda r: len(r["reflections"][0].split())
    rows = ["| # | الرسالة | المرجع | الكلمات | الصفحات |", "|---:|---:|---:|---:|---:|"]
    for rank, r in enumerate(sorted(records, key=size, reverse=True)[:limit], 1):
        pages = f"{r['pages'][0]}-{r['pages'][-1]}" if len(r["pages"]) > 1 else r["pages"][0]
        rows.append(f"| {rank} | {r['id']} | {r['reference'] or ''} | {size(r)} | {pages} |")
    return "# أطول الرسائل في الكتاب\n\n" + "\n".join(rows) + "\n"


def outputs():
    book, review = build()
    return {OUT: dumps(book), REVIEW: dumps(review), LONGEST: longest(book["records"])}


if __name__ == "__main__":
    for path, text in outputs().items():
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")
    records = json.loads(OUT.read_text(encoding="utf-8"))["records"]
    print("الرسائل:", len(records), "| منها بلا آية في أولها:", sum(not r["ayahs"] for r in records))
