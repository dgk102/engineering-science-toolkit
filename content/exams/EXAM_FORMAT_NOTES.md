# Exam practice format notes

**Checked against official exam-owner pages on 26 December 2026.** Exam specifications can change; re-check the linked official pages before publishing changes or describing a practice set as format-current.

This application contains 100 original multiple-choice practice questions: 20 each for GRE, LSAT, SAT, ACT and GMAT. They are short starter banks, not full-length tests, official items, adaptive simulations or score predictors.

## Current exam structures and this release's coverage

| Exam | Official structure (high level) | This release |
|---|---|---|
| GRE General Test | Analytical Writing (one 30-minute Analyze an Issue task), Verbal Reasoning (two sections) and Quantitative Reasoning (two sections). | 10 Quantitative and 10 Verbal multiple-choice questions. Analytical Writing is not yet implemented. |
| LSAT | Four 35-minute multiple-choice sections: two scored Logical Reasoning, one scored Reading Comprehension and one unscored variable section; Argumentative Writing is separate. | 13 Logical Reasoning and 7 Reading Comprehension questions. No writing task or variable/unscored section simulation. |
| Digital SAT | Reading and Writing: 54 questions in 64 minutes; Math: 44 questions in 70 minutes. Both sections use two adaptive modules. | 5 Reading and Writing and 15 Mathematics questions. No adaptive routing; this bank does not include student-produced response items. |
| ACT | Required English (50 questions/35 min), Math (45/50 min) and Reading (36/40 min); Science (40/40 min) and Writing are optional. | 5 English, 5 Mathematics, 5 Reading and 5 optional Science questions. No Writing prompt. |
| GMAT Exam | Quantitative Reasoning (21 questions/45 min), Verbal Reasoning (23/45 min) and Data Insights (20/45 min). | 8 Quantitative, 4 Verbal and 8 Data Insights questions. Several Data Insights item types are represented by simplified single-select practice. |

## Implementation and scoring notes

- Every question in `question_bank.json` is original educational content written for this application.
- The timed sample test uses a short local timer of 90 seconds per selected question. This is a practice setting, not official section timing.
- The app reports raw correct answers and percentage. It does not estimate GRE, LSAT, SAT, ACT or GMAT scaled scores.
- Practice questions are single-answer multiple-choice in this release. LSAT questions use five choices; the other banks generally use four.
- The test interface stores answers in the active Streamlit session. It does not provide a persistent user account, cross-device progress or long-term score history.
- Review and retry-incorrect workflows are included. Writing responses, adaptive test logic, official scoring, accommodations and full-length official test timing are not included.

## Official references

- GRE / ETS: https://www.ets.org/gre/test-takers/general-test/prepare/test-structure.html
- LSAT / LSAC: https://www.lsac.org/lsat/register-lsat/accommodations/specifications-lsat-and-lsat-argumentative-writing
- SAT / College Board: https://satsuite.collegeboard.org/sat/whats-on-the-test/structure
- ACT: https://www.act.org/content/act/en/products-and-services/the-act/test-preparation/act-exam-sections-and-structure.html
- GMAT / GMAC: https://www.mba.com/exams/gmat-exam/about/exam-structure

Exam names and marks are the property of their respective owners. Engineering & Science Toolkit is independent and is not affiliated with or endorsed by ETS, LSAC, College Board, ACT or GMAC.
