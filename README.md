# Messages from the Quran — Book Reflections in JSON

A project for extracting and organizing the reflections from **Messages from the Quran** into structured JSON, linking them with verified Quran references.

> [!IMPORTANT]
> The scripts included in this repository are for **reference and guidance only**. They do not reproduce the final files exactly, as the final data has been manually reviewed and corrected after the initial conversion.

## Project Structure

```text
book/
  messages.pdf
  messages.md
  messages.docx

scripts/
  convert_book_to_json.py
  convert_quran_to_uthmani.py
  run_tests.py

longest verses.md
messages.json
```

## Main Files

- `messages.json`: The final, verified book reflections. Each record contains `id`, `verse`, `reflection`, and `reference`. Messages that do not open with a verse have an empty `verse` and `reference`.
- `longest verses.md`: A summary table of the longest reflections and their page ranges.

## Reference Scripts

The scripts in the `scripts/` directory were used during the initial processing pipeline. They are kept for archival and reference purposes and should not be relied upon to rebuild the final production JSON:
- `convert_book_to_json.py`: Initial parser for extracting reflections.
- `convert_quran_to_uthmani.py`: Script for converting Quran text to Uthmani script.
- `run_tests.py`: Unit tests for initial verification pipeline.

## Developer

**Kamal Yaser**

- Email: [kamalyaser31@gmail.com](mailto:kamalyaser31@gmail.com)
- Telegram: [kamalyaser31](https://t.me/kamalyaser31)

---

# رسائل من القرآن — تدبرات الكتاب في ملف JSON

مشروع يحتوي على تأملات وتدبرات كتاب **رسائل من القرآن** مستخرجة ومنظمة في ملف JSON منسق مع ربطها بمراجع الآيات القرآنية الموثقة.

> [!IMPORTANT]
> السكربتات المرفقة في هذا المشروع هي **للاستدلال والدراسة فقط**، ولا تؤدي إلى إعادة إنتاج الملفات النهائية الصحيحة؛ إذ خضعت البيانات النهائية للمراجعة والتصحيح اليدوي اللاحق.

## هيكل المشروع

```text
book/
  messages.pdf
  messages.md
  messages.docx

scripts/
  convert_book_to_json.py
  convert_quran_to_uthmani.py
  run_tests.py

longest verses.md
messages.json
```

## الملفات الرئيسية

- `messages.json`: تأملات الكتاب النهائية المعتمدة والمدققة، ويحتوي كل سجل على المعرّف، والآية، والتأمل، والمرجع. والرسائل التي لا تبدأ بآية يكون فيها `verse` و`reference` فارغين.
- `longest verses.md`: جدول بأطول التأملات ونطاقات صفحاتها.

## السكربتات الاسترشادية

السكربتات الموجودة في مجلد `scripts/` استُخدمت في مراحل المعالجة الأولية، وهي محفوظة هنا للاستدلال البرمجي بها فقط ولا يُعتمد عليها لإعادة بناء البيانات المعتمدة:
- `convert_book_to_json.py`: المحلل الأولي لاستخراج التأملات من الكتاب.
- `convert_quran_to_uthmani.py`: سكربت تحويل النصوص القرآنية إلى الرسم العثماني.
- `run_tests.py`: اختبارات برمجية للتحقق من سلامة البناء الأولي.

## المطور

**كمال ياسر**

- البريد الإلكتروني: [kamalyaser31@gmail.com](mailto:kamalyaser31@gmail.com)
- Telegram: [kamalyaser31](https://t.me/kamalyaser31)
