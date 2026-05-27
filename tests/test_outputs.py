import json
import subprocess
import sys
from pathlib import Path

APP_DIR = Path("/app")
INPUT_PATH = APP_DIR / "inputs.json"
SCRIPT_PATH = APP_DIR / "substring_analyzer.py"
OUTPUT_PATH = APP_DIR / "output.txt"
ERRORS_PATH = APP_DIR / "errors.txt"


def run_analyzer(payload):
    INPUT_PATH.write_text(json.dumps(payload), encoding="utf-8")

    for path in [OUTPUT_PATH, ERRORS_PATH]:
        if path.exists():
            path.unlink()

    result = subprocess.run(
        [sys.executable, str(SCRIPT_PATH)],
        cwd=str(APP_DIR),
        text=True,
        capture_output=True,
        timeout=10,
    )

    assert result.returncode == 0, (
        f"Analyzer exited with non-zero status.\n"
        f"stdout:\n{result.stdout}\n"
        f"stderr:\n{result.stderr}"
    )

    assert OUTPUT_PATH.exists(), "output.txt was not created"
    assert ERRORS_PATH.exists(), "errors.txt was not created"

    return read_output(), read_errors()


def read_lines(path):
    if not path.exists():
        return []
    return [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def read_output():
    rows = []
    for line in read_lines(OUTPUT_PATH):
        parts = [p.strip() for p in line.split(",", 2)]
        assert len(parts) == 3, f"Invalid output line format: {line}"
        rows.append((int(parts[0]), parts[1], parts[2]))
    return rows


def read_errors():
    rows = []
    for line in read_lines(ERRORS_PATH):
        parts = [p.strip() for p in line.split(",", 1)]
        assert len(parts) == 2, f"Invalid error line format: {line}"
        rows.append((int(parts[0]), parts[1]))
    return rows


def test_overlapping_substrings_are_counted_correctly():
    payload = {
        "alphabet": ["a"],
        "strings": [
            {
                "id": 1,
                "text": "aaaa",
            }
        ],
    }

    output, errors = run_analyzer(payload)

    assert output == [
        (1, "aaaa", "aa"),
    ]
    assert errors == []


def test_unique_substring_tie_breaks_lexicographically():
    payload = {
        "alphabet": ["a", "b", "c"],
        "strings": [
            {
                "id": 10,
                "text": "abca",
            }
        ],
    }

    output, errors = run_analyzer(payload)

    assert output == [
        (10, "b", "aa"),
    ]
    assert errors == []


def test_absent_substring_uses_lexicographically_smallest_shortest_candidate():
    payload = {
        "alphabet": ["a", "b"],
        "strings": [
            {
                "id": 2,
                "text": "ababa",
            }
        ],
    }

    output, errors = run_analyzer(payload)

    assert output == [
        (2, "bab", "aa"),
    ]
    assert errors == []


def test_empty_string_is_valid_and_has_no_unique_substring():
    payload = {
        "alphabet": ["a", "b"],
        "strings": [
            {
                "id": 5,
                "text": "",
            }
        ],
    }

    output, errors = run_analyzer(payload)

    assert output == [
        (5, "", "a"),
    ]
    assert errors == []


def test_no_unique_single_character_but_unique_longer_substring():
    payload = {
        "alphabet": ["a", "b"],
        "strings": [
            {
                "id": 3,
                "text": "aabb",
            }
        ],
    }

    output, errors = run_analyzer(payload)

    assert output == [
        (3, "aa", "aaa"),
    ]
    assert errors == []


def test_all_length_two_substrings_present_absent_requires_length_three():
    payload = {
        "alphabet": ["a", "b"],
        "strings": [
            {
                "id": 7,
                "text": "aabbabba",
            }
        ],
    }

    output, errors = run_analyzer(payload)

    assert output == [
        (7, "aa", "aaa"),
    ]
    assert errors == []


def test_alphabet_order_should_not_override_lexicographic_order():
    payload = {
        "alphabet": ["b", "a"],
        "strings": [
            {
                "id": 8,
                "text": "ababa",
            }
        ],
    }

    output, errors = run_analyzer(payload)

    assert output == [
        (8, "bab", "aa"),
    ]
    assert errors == []


def test_multiple_records_sorted_by_id_not_input_order():
    payload = {
        "alphabet": ["a", "b", "c"],
        "strings": [
            {
                "id": 30,
                "text": "abcabc",
            },
            {
                "id": 10,
                "text": "aaaa",
            },
            {
                "id": 20,
                "text": "abca",
            },
        ],
    }

    output, errors = run_analyzer(payload)

    assert output == [
        (10, "aaaa", "b"),
        (20, "b", "aa"),
        (30, "abca", "aa"),
    ]
    assert errors == []


def test_punctuation_and_digits_allowed_if_in_alphabet():
    payload = {
        "alphabet": ["0", "1", "-"],
        "strings": [
            {
                "id": 11,
                "text": "0-10-1",
            }
        ],
    }

    output, errors = run_analyzer(payload)

    assert output == [
        (11, "00", "00"),
    ]
    assert errors == []


def test_invalid_records_are_reported_and_not_analyzed():
    payload = {
        "alphabet": ["a", "b"],
        "strings": [
            {
                "id": 1,
                "text": "abab",
            },
            {
                "id": 2,
                "text": "abc",
            },
            {
                "id": 3,
            },
            {
                "id": "4",
                "text": "ab",
            },
            {
                "id": 5,
                "text": 123,
            },
            "noise",
            99,
            {
                "not_a_record": True,
            },
        ],
    }

    output, errors = run_analyzer(payload)

    assert output == [
        (1, "aba", "aa"),
    ]

    error_ids = {record_id for record_id, _ in errors}
    assert 2 in error_ids
    assert 3 in error_ids
    assert 5 in error_ids

    assert 4 not in error_ids

    scheduled_ids = {record_id for record_id, _, _ in output}
    assert 2 not in scheduled_ids
    assert 3 not in scheduled_ids
    assert 5 not in scheduled_ids


def test_duplicate_id_reports_duplicate_and_keeps_first_valid_record():
    payload = {
        "alphabet": ["a", "b"],
        "strings": [
            {
                "id": 1,
                "text": "ab",
            },
            {
                "id": 1,
                "text": "ba",
            },
            {
                "id": 2,
                "text": "bb",
            },
        ],
    }

    output, errors = run_analyzer(payload)

    assert output == [
        (1, "a", "aa"),
        (2, "bb", "a"),
    ]

    assert any(record_id == 1 and "duplicate" in reason.lower() for record_id, reason in errors)


def test_invalid_alphabet_falls_back_to_no_valid_records_or_reports_errors_safely():
    payload = {
        "alphabet": ["a", "a", "bc", 7],
        "strings": [
            {
                "id": 1,
                "text": "a",
            },
            {
                "id": 2,
                "text": "b",
            },
        ],
    }

    output, errors = run_analyzer(payload)

    assert output == []
    assert {record_id for record_id, _ in errors} == {1, 2}


def test_moderate_string_requires_real_substring_counting():
    text = "abcabxabcdabcaby"

    payload = {
        "alphabet": ["a", "b", "c", "d", "x", "y"],
        "strings": [
            {
                "id": 42,
                "text": text,
            }
        ],
    }

    output, errors = run_analyzer(payload)

    assert output == [
        (42, "abcabx", "aa"),
    ]
    assert errors == []


def test_all_binary_length_three_substrings_present_absent_requires_length_four():
    payload = {
        "alphabet": ["a", "b"],
        "strings": [
            {
                "id": 60,
                "text": "aaababbbabaa",
            }
        ],
    }

    output, errors = run_analyzer(payload)

    assert output == [
        (60, "abb", "aaaa"),
    ]
    assert errors == []
