import argparse
import difflib
import json
import re
import unicodedata
from pathlib import Path

PAGE_MARKER = re.compile(r"^--- Page (\d+) ---$")
ARABIC_MARKS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
NON_ARABIC = re.compile(r"[^\u0621-\u063a\u0641-\u064a]+")
EXTRACTION_ANNOTATIONS = {
    "No description available.",
    "[صفحة فارغة فعلياً: صفحة بيضاء فاصلة بعد الغلاف]",
    "[صفحة فارغة فعلياً: صفحة بيضاء فاصلة بين أقسام الكتاب]",
    "[صفحة فارغة فعلياً: صفحة بيضاء فاصلة بين محتوى الصفحات]",
    "[صفحة فارغة فعلياً: صفحة بيضاء في نهاية المستند]",
    "[صفحة فارغة فعلياً: صفحة سوداء خالية من النص والمحتوى]",
    "[صفحة فارغة فعليًا: صفحة بيضاء فاصلة بين أقسام الكتاب]",
}


def parse_pages(book_text: str) -> list[tuple[int, str]]:
    pages = []
    page_number = None
    page_lines = []
    for line in book_text.splitlines():
        marker = PAGE_MARKER.fullmatch(line.strip())
        if marker:
            if page_number is not None:
                pages.append((page_number, "\n".join(page_lines).strip()))
            page_number = int(marker.group(1))
            page_lines = []
        elif page_number is not None:
            page_lines.append(line)
    if page_number is not None:
        pages.append((page_number, "\n".join(page_lines).strip()))
    return pages


def clean_extraction_annotations(
    pages: list[tuple[int, str]],
) -> tuple[list[tuple[int, str]], list[dict[str, object]]]:
    cleaned_pages = []
    removed_annotations = []
    for page_number, page_text in pages:
        kept_lines = []
        for line in page_text.splitlines():
            annotation = line.strip()
            if annotation in EXTRACTION_ANNOTATIONS:
                removed_annotations.append(
                    {"page": page_number, "annotation": annotation}
                )
            else:
                kept_lines.append(line)
        cleaned_pages.append((page_number, "\n".join(kept_lines).strip()))
    return cleaned_pages, removed_annotations


def remaining_extraction_annotations(
    entries: list[dict[str, object]],
) -> list[dict[str, object]]:
    return [
        {"id": entry["id"], "annotation": line.strip()}
        for entry in entries
        for line in entry["reflection"].splitlines()
        if line.strip() in EXTRACTION_ANNOTATIONS
    ]


def verse_sections(page_text: str) -> list[tuple[str, str]]:
    stripped = page_text.lstrip()
    if not stripped.startswith("﴿"):
        return []
    start = page_text.index("﴿")
    end = page_text.find("﴾", start)
    if end < 0:
        raise ValueError("Unclosed Quranic passage marker")
    verse = " ".join(page_text[start + 1 : end].split())
    reflection = page_text[end + 1 :].strip()
    return [(verse, reflection)]


def normalized_arabic(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = ARABIC_MARKS.sub("", text).replace("ـ", "")
    return NON_ARABIC.sub("", text.translate(str.maketrans("ٱأإآىؤئ", "اااااوي")))


def load_quran(quran_path: Path) -> list[dict[str, str]]:
    payload = json.loads(quran_path.read_text(encoding="utf-8-sig"))
    text_field = next(key for key in payload["verses"][0] if key.startswith("text_"))
    return [
        {**verse, "normalized": normalized_arabic(verse[text_field])}
        for verse in payload["verses"]
    ]


def partial_match_score(quote: str, verse: str) -> float:
    anchor_length = min(10, len(quote))
    anchor_position = verse.find(quote[:anchor_length])
    if anchor_position >= 0:
        window = verse[anchor_position : anchor_position + len(quote) + 4]
        return difflib.SequenceMatcher(None, quote, window, autojunk=False).ratio()
    match = difflib.SequenceMatcher(
        None, quote, verse, autojunk=False
    ).find_longest_match()
    return match.size / len(quote)


def best_reference(
    quoted_verse: str, quran: list[dict[str, str]]
) -> tuple[list[str], float]:
    normalized_quote = normalized_arabic(quoted_verse)
    exact = [verse for verse in quran if normalized_quote in verse["normalized"]]
    if exact:
        return [verse["verse_key"] for verse in exact], 1.0
    segments = [
        normalized_arabic(segment) for segment in re.split(r"\s*[۝*]\s*", quoted_verse)
    ]
    segment_matches = [
        [verse for verse in quran if segment in verse["normalized"]]
        for segment in segments
    ]
    if len(segments) > 1 and all(segment_matches):
        for first in segment_matches[0]:
            chapter, ayah = map(int, first["verse_key"].split(":"))
            keys = [f"{chapter}:{ayah + offset}" for offset in range(len(segments))]
            if all(
                keys[index] in {match["verse_key"] for match in segment_matches[index]}
                for index in range(len(keys))
            ):
                return keys, 1.0
    anchor = normalized_quote[:10]
    candidates = [verse for verse in quran if anchor in verse["normalized"]]
    if not candidates:
        quote_length = len(normalized_quote)
        candidates = [
            verse
            for verse in quran
            if abs(len(verse["normalized"]) - quote_length)
            <= max(12, quote_length // 3)
            and verse["normalized"][:3] == normalized_quote[:3]
        ]
    if not candidates:
        return ["0:0"], 0.0
    scores = [
        (partial_match_score(normalized_quote, verse["normalized"]), verse)
        for verse in candidates
    ]
    score, verse = max(scores, key=lambda candidate: candidate[0])
    return [verse["verse_key"]], score


def reference_key(verse_keys: list[str]) -> str:
    if verse_keys == ["0:0"]:
        return "غير مطابق"
    parsed = [tuple(map(int, key.split(":"))) for key in verse_keys]
    chapters = {chapter for chapter, _ in parsed}
    ayahs = [ayah for _, ayah in parsed]
    if (
        len(parsed) > 1
        and len(chapters) == 1
        and ayahs == list(range(ayahs[0], ayahs[-1] + 1))
    ):
        chapter = parsed[0][0]
        return f"{chapter}:{ayahs[0]}-{ayahs[-1]}"
    return ";".join(verse_keys)


def source_sections(pages: list[tuple[int, str]]) -> list[dict[str, object]]:
    sections = []
    for page_number, page_text in pages:
        opening = verse_sections(page_text)
        if opening:
            verse, reflection = opening[0]
            sections.append(
                {"page": page_number, "verse": verse, "reflection_parts": [reflection]}
            )
        elif sections and page_text:
            sections[-1]["reflection_parts"].append(page_text)
    return sections


def build_entries(
    pages: list[tuple[int, str]], quran: list[dict[str, str]]
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    entries = []
    matches = []
    for section in source_sections(pages):
        verse_keys, score = best_reference(section["verse"], quran)
        reflection = "\n\n".join(part for part in section["reflection_parts"] if part)
        entries.append(
            {
                "id": len(entries) + 1,
                "verse": section["verse"],
                "reflection": reflection,
                "reference": reference_key(verse_keys),
            }
        )
        matches.append(
            {
                "id": len(entries),
                "page": section["page"],
                "verse_key": ",".join(verse_keys),
                "score": score,
            }
        )
    return entries, matches


def verification_report(
    pages: list[tuple[int, str]],
    entries: list[dict[str, object]],
    matches: list[dict[str, object]],
    removed_annotations: list[dict[str, object]],
) -> dict[str, object]:
    source_verse_count = sum(text.lstrip().startswith("﴿") for _, text in pages)
    weak_matches = [match for match in matches if match["score"] < 0.80]
    empty_reflections = [entry["id"] for entry in entries if not entry["reflection"]]
    first_entry_index = next(
        index for index, (_, text) in enumerate(pages) if text.lstrip().startswith("﴿")
    )
    excluded_preface_pages = [page for page, _ in pages[:first_entry_index]]
    entry_content_pages = [page for page, _ in pages[first_entry_index:]]
    expected_keys = {"id", "verse", "reflection", "reference"}
    schema_valid = all(set(entry) == expected_keys for entry in entries)
    remaining_annotations = remaining_extraction_annotations(entries)
    verification_passed = (
        source_verse_count == len(entries)
        and not empty_reflections
        and not weak_matches
        and not remaining_annotations
    )
    return {
        "source_pages": len(pages),
        "entry_content_pages": len(entry_content_pages),
        "excluded_preface_pages": excluded_preface_pages,
        "source_verse_passages": source_verse_count,
        "json_entries": len(entries),
        "sequential_ids": [entry["id"] for entry in entries]
        == list(range(1, len(entries) + 1)),
        "schema_valid": schema_valid,
        "empty_reflections": empty_reflections,
        "weak_reference_matches": weak_matches,
        "removed_extraction_annotations": removed_annotations,
        "forbidden_annotations_remaining": remaining_annotations,
        "all_passages_included": source_verse_count == len(entries),
        "verification_passed": verification_passed and schema_valid,
        "matches": matches,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert the OCR Markdown book to verified JSON."
    )
    parser.add_argument("book", type=Path)
    parser.add_argument("quran", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()

    pages = parse_pages(args.book.read_text(encoding="utf-8-sig"))
    pages, removed_annotations = clean_extraction_annotations(pages)
    entries, matches = build_entries(pages, load_quran(args.quran))
    report = verification_report(pages, entries, matches, removed_annotations)
    args.output.write_text(
        json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    args.report.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    if not report["verification_passed"]:
        raise SystemExit(
            "Verification failed; inspect the report before using the JSON."
        )
    print(f"Verified {len(entries)} entries across {len(pages)} pages: {args.output}")


if __name__ == "__main__":
    main()
