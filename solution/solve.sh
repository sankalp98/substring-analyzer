#!/bin/bash
set -e

cat > /app/substring_analyzer.py <<'PY'
import json
import itertools
from collections import defaultdict
from pathlib import Path

INPUT_PATH = Path("/app/inputs.json")
OUTPUT_PATH = Path("/app/output.txt")
ERRORS_PATH = Path("/app/errors.txt")


def is_int(value):
    return type(value) is int


def valid_alphabet(alphabet):
    if not isinstance(alphabet, list):
        return False
    if not alphabet:
        return False

    seen = set()
    for ch in alphabet:
        if not isinstance(ch, str) or len(ch) != 1:
            return False
        if ch in seen:
            return False
        seen.add(ch)

    return True


def shortest_unique_substring(text):
    n = len(text)
    counts = defaultdict(int)

    for i in range(n):
        for j in range(i + 1, n + 1):
            counts[text[i:j]] += 1

    best = ""

    for sub, count in counts.items():
        if count != 1:
            continue

        if best == "":
            best = sub
        elif len(sub) < len(best):
            best = sub
        elif len(sub) == len(best) and sub < best:
            best = sub

    return best


def shortest_absent_substring(text, alphabet):
    chars = sorted(alphabet)
    seen_by_len = {}

    n = len(text)
    for length in range(1, n + 2):
        current = set()

        if length <= n:
            for i in range(0, n - length + 1):
                current.add(text[i:i + length])

        seen_by_len[length] = current

        for candidate_tuple in itertools.product(chars, repeat=length):
            candidate = "".join(candidate_tuple)
            if candidate not in current:
                return candidate

    return ""


def analyze_record(record, alphabet_set):
    text = record["text"]

    if any(ch not in alphabet_set for ch in text):
        return None, "character outside alphabet"

    sus = shortest_unique_substring(text)
    sas = shortest_absent_substring(text, alphabet_set)

    return (record["id"], sus, sas), None


def main():
    try:
        data = json.loads(INPUT_PATH.read_text(encoding="utf-8"))
    except Exception:
        OUTPUT_PATH.write_text("", encoding="utf-8")
        ERRORS_PATH.write_text("", encoding="utf-8")
        return

    if not isinstance(data, dict):
        OUTPUT_PATH.write_text("", encoding="utf-8")
        ERRORS_PATH.write_text("", encoding="utf-8")
        return

    alphabet = data.get("alphabet")
    records = data.get("strings")

    if not isinstance(records, list):
        records = []

    alphabet_is_valid = valid_alphabet(alphabet)
    alphabet_set = set(alphabet) if alphabet_is_valid else set()

    outputs = []
    errors = []
    seen_ids = set()

    for record in records:
        if not isinstance(record, dict):
            continue

        record_id = record.get("id")

        if not is_int(record_id):
            continue

        if record_id in seen_ids:
            errors.append((record_id, "duplicate id"))
            continue

        seen_ids.add(record_id)

        if not alphabet_is_valid:
            errors.append((record_id, "invalid alphabet"))
            continue

        if "text" not in record:
            errors.append((record_id, "missing field"))
            continue

        if not isinstance(record["text"], str):
            errors.append((record_id, "invalid text"))
            continue

        result, error = analyze_record(record, alphabet_set)

        if error:
            errors.append((record_id, error))
        else:
            outputs.append(result)

    outputs.sort(key=lambda row: row[0])
    errors.sort(key=lambda row: row[0])

    output_lines = [
        f"{record_id}, {sus}, {sas}"
        for record_id, sus, sas in outputs
    ]

    error_lines = [
        f"{record_id}, {reason}"
        for record_id, reason in errors
    ]

    OUTPUT_PATH.write_text("\n".join(output_lines) + ("\n" if output_lines else ""), encoding="utf-8")
    ERRORS_PATH.write_text("\n".join(error_lines) + ("\n" if error_lines else ""), encoding="utf-8")


if __name__ == "__main__":
    main()
PY

python3 /app/substring_analyzer.py