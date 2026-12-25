"""نص المصحف، ومطابقة الاقتباسات به. ملف مشترك بين مستودعات الكتب، ويُنسخ كما هو."""
import difflib
import hashlib
import json
import re
import unicodedata
from functools import lru_cache

WAQF = "ۖۗۘۙۚۛۜ۩۞"
MARKS = "\u064b-\u065f\u0670\u06d6-\u06ed\u08d3-\u08ffـ"
SEPARATOR = re.compile(r"(\s*(?:\.{2,}|…|[۝*]|\(\s*[٠-٩]+\s*\))\s*)")


@lru_cache(maxsize=None)
def bones(text):
    """حروف الكلمة الثابتة في الرسمين العثماني والإملائي: بلا ضبط ولا همز ولا حروف مد."""
    text = unicodedata.normalize("NFC", text).replace("ة", "ت").replace("\u06e8", "ن")
    text = re.sub("[^بتثجحخدذرزسشصضطظعغفقكلمنه]", "", text)
    return re.sub("ل+", "ل", text)


@lru_cache(maxsize=None)
def spelling(text):
    """الحروف والحركات بترميز موحد، للمفاضلة بين المواضع المتشابهة."""
    for a, b in (("\u06e1", "\u0652"), ("\u08f0", "\u064b"), ("\u08f1", "\u064c"), ("\u08f2", "\u064d"),
                 ("\u0657", "\u064b"), ("\u065e", "\u064c"), ("\u0656", "\u064d"), ("\u06df", ""), ("\u0652\u0627", "\u0627")):
        text = text.replace(a, b)
    # التنوين قبل الميم الصغيرة حركة واحدة في ترميز المجمع
    text = re.sub("[\u064b-\u064d](?=[\u0651]?[\u06e2\u06ed])", lambda m: chr(ord(m[0]) + 3), text)
    text = text.replace("وٰ", "ا")
    text = re.sub("ىٰ(?=[ء-يٱ])", "ا", text).replace("ىٰ", "ى").replace("\u0670", "ا")
    text = unicodedata.normalize("NFD", text).replace("ٱ", "ا").replace("ى", "ي").replace("ة", "ت")
    return re.sub("[^ء-ي\u064b-\u0650]", "", text).replace("ـ", "").replace("ء", "")


class Quran:
    def __init__(self, path):
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.source = raw["meta"]["source"]
        self.text = {f"{a['surah']}:{a['ayah']}": " ".join(a["text"].split()) for a in raw["ayahs"]}
        self.words, letters, self.starts, self.ends, size = [], [], {}, {}, 0
        for key, text in self.text.items():
            for token in text.split():
                if re.sub(f"[{MARKS}{WAQF}]", "", token) or token == "۞":
                    self.words.append([key, token, bones(token)])
                else:  # علامة وقف منفصلة تتبع الكلمة قبلها
                    self.words[-1][1] += " " + token
        for i, (_, _, bare) in enumerate(self.words):
            self.starts.setdefault(size, []).append(i)
            letters.append(bare)
            size += len(bare)
            self.ends.setdefault(size, []).append(i + 1)
        self.letters = "".join(letters)

    def about(self):
        text = "\n".join(self.text.values())
        return {
            "name": "مصحف المدينة النبوية، رواية حفص عن عاصم",
            "publisher": "مجمع الملك فهد لطباعة المصحف الشريف",
            "riwayah": "hafs_an_asim",
            "ayah_numbering_system": "kufi",
            "version": "3.0",
            "package": self.source["package"],
            "package_sha256": self.source["sha256"],
            "obtained_from": "https://github.com/quran-ws/quran-text",
            "text_sha256": hashlib.sha256(text.encode()).hexdigest(),
            "text_sha256_of": "UTF-8، آية في كل سطر بترتيب المصحف، بلا تطبيع ولا BOM ولا سطر أخير",
        }

    def ayah(self, key, text=None):
        surah, number = map(int, key.split(":"))
        full = self.text[key]
        complete = text in (None, full, trim(full))
        return {"ayah_key": key, "surah_number": surah, "ayah_number": number,
                "text": full if complete else text, "is_complete": complete}

    def follows(self, first, second):
        """هل الآية الثانية هي الأولى نفسها أو التي تليها مباشرة؟"""
        keys = [tuple(map(int, k.split(":"))) for k in (first, second)]
        return keys[0][0] == keys[1][0] and keys[1][1] - keys[0][1] in (0, 1)

    def find(self, quote):
        """كل مواضع الاقتباس في المصحف: (درجة التطابق، مفاتيح الآيات، النص)، الأقرب أولاً."""
        return _find(self, " ".join(quote.split()))

    def quote(self, text, near=()):
        """نظير الاقتباس من نص المصحف، ويُقدَّم ما كان في آيات near عند التساوي."""
        found = self.find(text)
        if not found:
            return None
        top = [f for f in found if f[0] > found[0][0] - 1e-9]
        return next((f for f in top if set(f[1]) & set(near)), top[0])


def trim(text):
    return re.sub(f"[ {WAQF}]+$", "", re.sub("^۞ ", "", text))


@lru_cache(maxsize=None)
def _find(quran, quote):
    bare, target, found = bones_of(quote), spelling(quote), []
    if not bare:
        return found
    at = quran.letters.find(bare)
    while at >= 0:
        ends = quran.ends.get(at + len(bare), [])
        starts = [(i, 0) for i in quran.starts.get(at, [])]
        if at not in quran.starts:  # اقتباس بلا حرف العطف أو الجر المتصل بأول الكلمة
            starts = [(i, 1) for i in quran.starts.get(at - 1, []) if quran.letters[at - 1] in "فبلكس"][-1:]
        for i, drop in starts:
            for j in ends:
                if j <= i or self_mark(quran.words[j - 1]) or len({w[0].split(":")[0] for w in quran.words[i:j]}) > 1:
                    continue
                for text in variants(" ".join(w[1] for w in quran.words[i:j]), drop):
                    score = difflib.SequenceMatcher(None, target, spelling(text), autojunk=False).ratio()
                    found.append((score, tuple(dict.fromkeys(w[0] for w in quran.words[i:j])), trim(text)))
        at = quran.letters.find(bare, at + 1)
    best = {}
    for score, keys, text in found:
        if keys not in best or score > best[keys][0]:
            best[keys] = (score, keys, text)
    return sorted(best.values(), key=lambda f: -f[0])


def self_mark(word):
    return word[1] == "۞"


def bones_of(text):
    return "".join(bones(w) for w in text.split())


def variants(text, drop):
    """النص كما هو، ثم دون ما يتصل بأوله من حروف لا يذكرها المقتبِس، كالواو وياء النداء."""
    out = [re.sub("^۞ ", "", text)]
    cut = lambda t: re.sub(f"^.[{MARKS}]*", "", t, count=1)
    while drop or not bones(out[-1][0]):
        if not out[-1][1:].split(" ")[0] or not cut(out[-1]).strip():
            break
        drop -= bool(drop and bones(out[-1][0]))
        shorter = cut(out[-1])
        if shorter.startswith(" "):
            break
        out.append(shorter)
    return out


def segments(quote):
    """أجزاء الاقتباس التي يفصل بينها رقم آية أو نجمة أو نقاط."""
    return [s for s in SEPARATOR.split(quote) if bones_of(s)]


def requote(text, quran, near, review, where):
    """يستبدل بكل اقتباس بين ﴿﴾ نظيره من نص المصحف، ويسجل ما لم يطابقه."""
    def swap(match):
        out = []
        for part in SEPARATOR.split(match[1]):
            if not bones_of(part):
                out.append(" ۝ " if part.strip() in ("*", "۝") else part)
                continue
            found = quran.quote(part, near)
            if not found or found[0] < 0.95:
                review.append({**where, "text": part})
            out.append(found[2] if found and found[0] >= 0.95 else part.strip())
        return "﴿" + "".join(out) + "﴾"
    return re.sub("﴿([^﴾]*)﴾", swap, text)


def pages_of(path, corrections):
    """نص الكتاب صفحةً صفحة بترقيم ملف PDF، بعد تطبيق التصحيحات."""
    parts = re.split(r"^--- Page (\d+) ---$", path.read_text(encoding="utf-8"), flags=re.M)
    pages = {int(parts[i]): re.sub(r"^\[[^\]]*\]$", "", parts[i + 1], flags=re.M).strip() for i in range(1, len(parts), 2)}
    for fix in corrections["applied"]:
        if pages[fix["page"]].count(fix["printed"]) != 1:
            raise ValueError(f"تصحيح لا ينطبق على موضع واحد: {fix}")
        pages[fix["page"]] = pages[fix["page"]].replace(fix["printed"], fix["corrected"])
    return pages


def dumps(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"
