# Substring Analyzer

## Instructions

You will be given an `inputs.json` file containing an alphabet and a list of strings. Your task is to analyze each string and find useful substring information.

Implement it in:

`/app/substring_analyzer.py`

The program should read:

`/app/inputs.json`

and write:

- `/app/output.txt`
- `/app/errors.txt`

Use only the Python standard library.

## Task

For each valid string, find:

- the shortest unique substring
- the shortest absent substring

A unique substring is a non-empty substring that appears exactly once in the string.

An absent substring is a non-empty string made only from the given alphabet that does not appear anywhere in the input string.

If multiple substrings are valid answers with the same shortest length, return the lexicographically smallest one.

## Input

The input file contains:

- `alphabet`, a list of characters that may appear in the strings
- `strings`, a list of string records

Each string record has:

- `id`, a unique integer identifier
- `text`, the string to analyze

Example:

```json
{
  "alphabet": ["a", "b"],
  "strings": [
    {
      "id": 1,
      "text": "ababa"
    }
  ]
}
```

## Invalid input

There may be invalid records in the input file.

A record may be invalid if it has missing fields, a duplicate ID, a non-string text value, or characters outside the alphabet.

There may also be noise in the input. Ignore entries that are not usable string records.

Invalid records should not be analyzed.

## Output

Return two separate outputs:

- `output.txt`
- `errors.txt`

The `output.txt` file should contain one line per valid string in this format:

```text
id, shortest_unique_substring, shortest_absent_substring
```

Sort output lines by `id` in ascending order.

If a valid string has no unique substring, leave the unique substring field empty.

The `errors.txt` file is for invalid records.

Each line should contain the record ID and reason.

If there are no invalid records, create an empty `errors.txt`.
