import argparse
import difflib
import importlib.util
import json
import re
from pathlib import Path

QURAN_BLOCK = re.compile(r"﴿(.*?)﴾", re.DOTALL)
SEGMENT_SEPARATOR = re.compile(r"\s*[۝*]\s*")


def load_converter(script_path: Path):
    spec = importlib.util.spec_from_file_location("book_converter", script_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_uthmani(uthmani_path: Path) -> dict[str, str]:
    payload = json.loads(uthmani_path.read_text(encoding="utf-8-sig"))
    return {verse["verse_key"]: verse["text_uthmani"] for verse in payload["verses"]}


def normalized_positions(text: str, converter) -> tuple[str, list[int]]:
    normalized = []
    positions = []
    for index, character in enumerate(text):
        for normalized_character in converter.normalized_arabic(character):
            normalized.append(normalized_character)
            positions.append(index)
    return "".join(normalized), positions


def matching_span(quote: str, verse: str) -> tuple[int, int, float]:
    start = verse.find(quote)
    if start >= 0:
        return start, start + len(quote), 1.0
    matcher = difflib.SequenceMatcher(None, quote, verse, autojunk=False)
    blocks = [block for block in matcher.get_matching_blocks() if block.size]
    coverage = sum(block.size for block in blocks) / len(quote)
    return (
        min(block.b for block in blocks),
        max(block.b + block.size for block in blocks),
        coverage,
    )


def uthmani_excerpt(
    quote: str, verse_key: str, uthmani: dict[str, str], converter
) -> str:
    normalized_quote = converter.normalized_arabic(quote)
    verse_text = uthmani[verse_key]
    normalized_verse, positions = normalized_positions(verse_text, converter)
    start, end, coverage = matching_span(normalized_quote, normalized_verse)
    if coverage < 0.80:
        raise ValueError(
            f"Uthmani alignment below threshold for {verse_key}: {coverage:.3f}"
        )
    stop = positions[end - 1] + 1
    # Keep the marks written on the last letter (harakat, madda, small waw/ya).
    while stop < len(verse_text) and converter.ARABIC_MARKS.match(verse_text[stop]):
        stop += 1
    return verse_text[positions[start] : stop].strip()


def uthmani_quote(
    quote: str, imlaei: list[dict[str, str]], uthmani: dict[str, str], converter
) -> str:
    converted_segments = []
    for segment in SEGMENT_SEPARATOR.split(quote):
        verse_keys, score = converter.best_reference(segment, imlaei)
        if score < 0.80 or verse_keys == ["0:0"]:
            raise ValueError(f"Unverified Quran quotation: {segment}")
        converted_segments.append(
            uthmani_excerpt(segment, verse_keys[0], uthmani, converter)
        )
    return " ۝ ".join(converted_segments)


def convert_entries(
    entries: list[dict],
    imlaei: list[dict[str, str]],
    uthmani: dict[str, str],
    converter,
) -> int:
    inline_count = 0
    for entry in entries:
        entry["verse"] = uthmani_quote(entry["verse"], imlaei, uthmani, converter)

        def replace_inline(match: re.Match) -> str:
            nonlocal inline_count
            inline_count += 1
            return f"﴿{uthmani_quote(match.group(1), imlaei, uthmani, converter)}﴾"

        entry["reflection"] = QURAN_BLOCK.sub(replace_inline, entry["reflection"])
    return inline_count


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Replace Quran quotations with verified Uthmani text."
    )
    parser.add_argument("input", type=Path)
    parser.add_argument("imlaei", type=Path)
    parser.add_argument("uthmani", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    converter = load_converter(Path(__file__).with_name("convert_book_to_json.py"))
    entries = json.loads(args.input.read_text(encoding="utf-8-sig"))
    inline_count = convert_entries(
        entries,
        converter.load_quran(args.imlaei),
        load_uthmani(args.uthmani),
        converter,
    )
    args.output.write_text(
        json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"Converted {len(entries)} main verses and {inline_count} inline "
        f"quotations: {args.output}"
    )


if __name__ == "__main__":
    main()
