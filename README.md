# Messages from the Quran — Book Processing and JSON Conversion

A project for extracting and organizing the reflections from **Messages from the Quran** into JSON, validating Quran references, and converting both primary verses and Quran quotations inside reflections to Uthmani script.

## Project Structure

```text
book/
  messages.pdf
  messages.md
  messages.docx

data/
  messages.json
  messages_verification.json
  longest verses.md
  quran_imlaei.json
  quran_uthmani.json
  quran_chapters_ar.json

scripts/
  convert_book_to_json.py
  convert_quran_to_uthmani.py
```

## Data Files

- `messages.json`: Extracted reflections. Each record contains `id`, `verse`, `reflection`, and `reference`.
- `messages_verification.json`: Verification report covering extraction completeness, sequential IDs, and reference matching.
- `longest verses.md`: A table of the longest reflections and their source page ranges.
- `quran_imlaei.json`: Imlaei Quran text used for quotation matching.
- `quran_uthmani.json`: Uthmani Quran text used for verified replacement.

The converter removes only known, full-line extraction annotations before grouping pages into reflections. It records every removed annotation and its page in `messages_verification.json`, and verification fails if any forbidden annotation reaches the generated entries.

## Usage

Run these commands from the project root.

### 1. Generate JSON from the book

```powershell
python scripts/convert_book_to_json.py book/messages.md data/quran_imlaei.json data/messages.json data/messages_verification.json
```

### 2. Convert all Quran text to Uthmani script

This converts primary verses and every Quran quotation inside the reflections:

```powershell
python scripts/convert_quran_to_uthmani.py data/messages.json data/quran_imlaei.json data/quran_uthmani.json data/messages.json
```

The script stops when a quotation cannot be verified or its match is below the accepted confidence threshold, rather than guessing a reference.

Run `python run_tests.py` to rebuild the complete pipeline in a temporary directory and verify that both `messages.json` and its verification report match the canonical files byte for byte.

## Developer

**Kamal Yaser**

- Email: [kamalyaser31@gmail.com](mailto:kamalyaser31@gmail.com)
- Telegram: [@kamalyaser31](https://t.me/kamalyaser31)

---

# رسائل من القرآن — معالجة الكتاب وتحويله إلى JSON

مشروع لاستخراج محتوى كتاب **رسائل من القرآن**، وتنظيم تأملاته في ملف JSON، والتحقق من مراجع الآيات، وتحويل النصوص القرآنية الرئيسية والاقتباسات داخل التأملات إلى الرسم العثماني.

## هيكل المشروع

```text
book/
  messages.pdf
  messages.md
  messages.docx

data/
  messages.json
  messages_verification.json
  longest verses.md
  quran_imlaei.json
  quran_uthmani.json
  quran_chapters_ar.json

scripts/
  convert_book_to_json.py
  convert_quran_to_uthmani.py
```

## ملفات البيانات

- `messages.json`: التأملات المستخرجة، وتحتوي كل وحدة على `id` و`verse` و`reflection` و`reference`.
- `messages_verification.json`: تقرير التحقق من اكتمال الاستخراج وتسلسل المعرّفات وصحة المراجع.
- `longest verses.md`: جدول بأطول التأملات ونطاق صفحاتها.
- `quran_imlaei.json`: قاعدة النص القرآني الإملائي المستخدمة للمطابقة.
- `quran_uthmani.json`: قاعدة النص القرآني العثماني المستخدمة للاستبدال.

يحذف المحوّل شروح أداة الاستخراج المعروفة حين تطابق سطرًا كاملًا فقط، قبل ضم الصفحات إلى التأملات. ويسجل كل عبارة محذوفة ورقم صفحتها في `messages_verification.json`، ويُخفق التحقق إن تسربت عبارة محظورة إلى السجلات الناتجة.

## التشغيل

شغّل الأوامر التالية من جذر المشروع.

### 1. إنشاء ملف JSON من الكتاب

```powershell
python scripts/convert_book_to_json.py book/messages.md data/quran_imlaei.json data/messages.json data/messages_verification.json
```

### 2. تحويل جميع النصوص القرآنية إلى الرسم العثماني

يشمل ذلك الآيات الرئيسية وكل اقتباس قرآني داخل التأملات:

```powershell
python scripts/convert_quran_to_uthmani.py data/messages.json data/quran_imlaei.json data/quran_uthmani.json data/messages.json
```

يتوقف السكربت عند وجود اقتباس غير موثّق أو مطابقة تقل درجتها عن الحد المعتمد، بدلًا من تخمين المرجع.

يشغّل الأمر `python run_tests.py` مسار البناء الكامل داخل مجلد مؤقت، ثم يتحقق من مطابقة `messages.json` وتقرير التحقق للملفين المرجعيين بايتًا بايتًا.

## المطور

**كمال ياسر**

- البريد الإلكتروني: [kamalyaser31@gmail.com](mailto:kamalyaser31@gmail.com)
- Telegram: [@kamalyaser31](https://t.me/kamalyaser31)
