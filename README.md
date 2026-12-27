# Messages from the Quran — Book Reflections in JSON

The messages of the Arabic book **Messages from the Quran** (رسائل من القرآن) by Adham Sharqawi: 198 messages in book order. The file is built from the book text by a script, and every verse is checked against the Madinah Mushaf.

**Browse it before you download:** <https://kamalyaser31.github.io/quran-messages-book-json/>

## Files

| Path | Content |
| --- | --- |
| `json/quran-messages.json` | The book data |
| `schema.json` | JSON Schema, identical in the three book repositories |
| `book/` | The book: PDF, Markdown and Word |
| `sources/` | The mushaf text and the King Fahd Complex package, including its font |
| `data/corrections.json` | Corrections and references the script applies |
| `data/quote-review.json` | Quran quotes that do not match the mushaf letter for letter |
| `index.html`, `site/` | The browsing page; `app.js` and `style.css` are identical in the three repositories |
| `scripts/` | `build.py` builds the data, `check.py` checks it |
| `longest verses.md` | Table of the longest records, also built by the script |

## Record

```json
{
  "id": 3,
  "reference": "11:114",
  "ayahs": [
    {
      "ayah_key": "11:114",
      "surah_number": 11,
      "ayah_number": 114,
      "text": "إِنَّ ٱلۡحَسَنَٰتِ يُذۡهِبۡنَ ٱلسَّيِّـَٔاتِ",
      "is_complete": false
    }
  ],
  "word_meanings": [],
  "reflections": [
    "…"
  ],
  "pages": [
    10
  ]
}
```

- `reference`: `"2:255"`, a range `"75:22-23"`, separate verses `"12:18;12:83"`, or `null`.
- `is_complete`: `false` when the book quotes only part of the verse. `text` is then that part.
- `word_meanings`: always empty here. It is kept so the three repositories share one schema.
- `pages`: printed page numbers. The PDF page number is one higher. Page numbers in `data/corrections.json` and in the `--- Page N ---` lines are PDF pages.
- `id`: a serial number inside this file only. Use `ayah_key` to link with other data.
- 24 messages do not open with a verse: their `reference` is `null` and `ayahs` is empty.
- Line breaks in `reflections` follow the author's lines. A sentence that was split only because the printed line or page ended is joined.
- Eight decorative pages that repeat lines from the messages are left out.
- `print_slips` in `data/corrections.json` lists ten misprints in the book and the wording kept here.

## Quran text

Hafs from Asim, Kufi verse numbering: King Fahd Complex text, version 3.0, obtained from [quran-text](https://github.com/quran-ws/quran-text). The version and SHA-256 fingerprints are in the `quran_text` object of the JSON. Display it with the font in `sources/UthmanicHafs-v-3.0.zip`; some marks may look wrong in other fonts.

### Comparing with another text

A letter-by-letter comparison with a Tanzil text reports differences that are only encoding. This text writes the tanween as `U+08F0`–`U+08F2` where Tanzil often has `U+064B`–`U+064D`, and the sukun as `U+06E1` where Tanzil has `U+0652`. Other marks, and some letters and spaces, differ too. Before comparing, remove the marks, the tatweel, the separate hamza and the spaces, and unify the forms of alef, yeh and waw. Tested against the Tanzil text from alquran.cloud, the 71 passages that hold a whole verse all match except 96:1, where that text puts the basmala inside the verse. The other 124 passages hold part of a verse (`is_complete` is `false`), so look for them inside the verse; all 124 are found there.

## Build and check

```bash
pip install jsonschema
python scripts/build.py
python scripts/check.py
```

Do not edit the JSON by hand: correct the book text or `data/corrections.json`, then rebuild. The check fails if the JSON differs from the build output, if a verse differs from the mushaf, or if a letter of the book is missing or added.

## Changed from the old format

`messages.json` was replaced by `json/quran-messages.json`, with new field names and serial numbers. The old file remains in the Git history.

## Developer

**Kamal Yaser**

- Email: [kamalyaser31@gmail.com](mailto:kamalyaser31@gmail.com)
- Telegram: [kamalyaser31](https://t.me/kamalyaser31)

---

# رسائل من القرآن — تأملات الكتاب في ملف JSON

تأملات كتاب **رسائل من القرآن** لأدهم شرقاوي: 198 رسالة بترتيب الكتاب. يبني السكربت الملف من نص الكتاب، وتُفحص كل آية على نص مصحف المدينة.

**تصفح البيانات قبل تنزيلها:** <https://kamalyaser31.github.io/quran-messages-book-json/>

## الملفات

| المسار | المحتوى |
| --- | --- |
| `json/quran-messages.json` | بيانات الكتاب |
| `schema.json` | مخطط JSON Schema، وهو واحد في مستودعات الكتب الثلاثة |
| `book/` | الكتاب: PDF وMarkdown وWord |
| `sources/` | نص المصحف وحزمة مجمع الملك فهد، وفيها الخط |
| `data/corrections.json` | التصحيحات والمراجع التي يطبقها السكربت |
| `data/quote-review.json` | اقتباسات قرآنية لا تطابق المصحف حرفيًّا |
| `index.html` و`site/` | صفحة التصفح، وملفا `app.js` و`style.css` واحد في المستودعات الثلاثة |
| `scripts/` | `build.py` للبناء، و`check.py` للفحص |
| `longest verses.md` | جدول بأطول السجلات، يبنيه السكربت أيضًا |

## شكل السجل

```json
{
  "id": 3,
  "reference": "11:114",
  "ayahs": [
    {
      "ayah_key": "11:114",
      "surah_number": 11,
      "ayah_number": 114,
      "text": "إِنَّ ٱلۡحَسَنَٰتِ يُذۡهِبۡنَ ٱلسَّيِّـَٔاتِ",
      "is_complete": false
    }
  ],
  "word_meanings": [],
  "reflections": [
    "…"
  ],
  "pages": [
    10
  ]
}
```

- **`reference`**: آية `"2:255"`، أو مدى `"75:22-23"`، أو آيات متفرقة `"12:18;12:83"`، أو `null`.
- **`is_complete`**: تكون `false` إذا اقتبس الكتاب جزءًا من الآية، ويكون `text` هو هذا الجزء.
- **`word_meanings`**: فارغة دائمًا هنا، وبقيت لتوحيد المخطط بين المستودعات الثلاثة.
- **`pages`**: أرقام الصفحات المطبوعة. ورقمها في ملف PDF يزيد واحدًا. أما `data/corrections.json` وفواصل `--- Page N ---` فبأرقام ملف PDF.
- **`id`**: رقم تسلسلي داخل هذا الملف فقط. استخدم `ayah_key` للربط ببيانات أخرى.
- **24 رسالة** لا تبدأ بآية، فيكون فيها `reference` بقيمة `null` و`ayahs` فارغة.
- **أسطر `reflections`** هي أسطر المؤلف. أما الجملة التي قُطعت لانتهاء السطر أو الصفحة في الطباعة فقد وُصلت.
- ثماني صفحات زخرفية تكرر عبارات من الرسائل، فلم تدخل في البيانات.
- **`print_slips`** في `data/corrections.json`: عشرة أخطاء مطبعية في الكتاب، والصيغة المعتمدة هنا.

## نص القرآن

رواية حفص عن عاصم، بالعدّ الكوفي: نص مجمع الملك فهد، الإصدار 3.0، عن طريق [quran-text](https://github.com/quran-ws/quran-text). والإصدار وبصمات SHA-256 في `quran_text` داخل ملف JSON. ويُعرض النص بالخط المرفق في `sources/UthmanicHafs-v-3.0.zip`، فقد لا تظهر بعض علاماته صحيحة في الخطوط الأخرى.

### المقارنة بنص آخر

من قارن هذا النص بنص تنزيل حرفًا بحرف وجد فروقًا سببها الترميز وحده. فالتنوين هنا `U+08F0` إلى `U+08F2`، وكثيرًا ما يكون في تنزيل `U+064B` إلى `U+064D`، والسكون هنا `U+06E1` وهناك `U+0652`. وتختلف كذلك علامات أخرى وبعض الحروف والمسافات. فقبل المقارنة احذف العلامات والتطويل والهمزة المفردة والمسافات، ووحّد صور الألف والياء والواو. وقد جُرّب ذلك على نص تنزيل من alquran.cloud: المواضع التي فيها آية كاملة 71، وتطابقت كلها إلا 96:1، وقد أُدرجت فيها البسملة هناك. وبقية المواضع، وهي 124، فيها جزء من آية (`is_complete` قيمته `false`)، فابحث عن الجزء داخل الآية، وقد وُجدت كلها.

## البناء والفحص

```bash
pip install jsonschema
python scripts/build.py
python scripts/check.py
```

لا يُعدَّل JSON باليد: يُصحَّح نص الكتاب أو `data/corrections.json`، ثم يُعاد البناء. ويفشل الفحص إذا اختلف JSON عن ناتج البناء، أو اختلفت آية عن المصحف، أو زاد حرف من الكتاب أو نقص.

## ما تغيّر عن الشكل القديم

حلّ `json/quran-messages.json` محل `messages.json`، بأسماء حقول وأرقام تسلسلية جديدة. والملف القديم باقٍ في تاريخ Git.

## المطور

**كمال ياسر**

- البريد الإلكتروني: [kamalyaser31@gmail.com](mailto:kamalyaser31@gmail.com)
- Telegram: [kamalyaser31](https://t.me/kamalyaser31)
