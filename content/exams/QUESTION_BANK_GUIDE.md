# QUANTEST question-bank maintenance

Each examination has its own JSON file. Do not combine tests in one file.

- `gmat.json` — GMAT
- `gre.json` — GRE
- `ielts.json` — IELTS
- `pte.json` — PTE
- `duolingo.json` — Duolingo English Test
- `css.json` — CSS
- `nts.json` — NTS
- `university_entrance/*.json` — one bank per university (NUST, NED, UET Lahore, GIKI, PIEAS, FAST, COMSATS and Other University).

## Current automatically scored MCQ format

```json
{
  "id": "gre-001",
  "section": "Quantitative Reasoning",
  "topic": "Algebra",
  "difficulty": "Easy",
  "prompt": "If 3x - 7 = 11, what is x?",
  "choices": ["4", "6", "8", "9"],
  "answer": 1,
  "explanation": "Add 7, then divide by 3. x = 6."
}
```

`answer` is zero-based: 0 means the first choice, 1 the second, etc. IDs must be unique within a bank. The app assigns the selected exam name when loading the file.

IELTS, PTE and Duolingo can include writing and speaking responses that cannot be reliably auto-marked as ordinary MCQs. Those task types need a separate response/review workflow before automatic scoring is enabled. Until that is implemented, populate their files with MCQs only.
