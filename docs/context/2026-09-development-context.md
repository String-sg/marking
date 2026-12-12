# Tallus: September 2026 development context

Status: draft for owner review (Refs #1). Written 12 December 2026. Every
statement below links to its source. Items marked **Unverified** have not been
tested for this note.

## Where Tallus came from

- Created by J1a3n (GitHub). Every commit in the history is authored by J1a3n,
  except [9edec0e](https://github.com/String-sg/marking/commit/9edec0e), a
  README edit authored as Jia En.
- First commit: [ab06d57](https://github.com/String-sg/marking/commit/ab06d576406ebfb421f1be0e2917bd53337249a1),
  "Initial commit for Tallus", 3 September 2026. The same day,
  [89adf78](https://github.com/String-sg/marking/commit/89adf78) is titled
  "chore: release v0.1".
- The String-sg/marking repository was created on 16 September 2026 (GitHub
  repository metadata). That day's
  [a63a1c2](https://github.com/String-sg/marking/commit/a63a1c298f52298dfd025ecb15b622848b1daae1)
  added specialised markers, layout engines and Google Classroom integration.
- The latest commit on `main` is still
  [cca32d2](https://github.com/String-sg/marking/commit/cca32d23d06a1e57ad1d193ae07b3418cfe95660)
  (16 September 2026). The history has 15 commits over 3 to 16 September.

The original need, as stated in #1: a teacher workflow for scanned scripts,
with local OCR and marking, subject-specific rubrics, annotations placed on
the paper, teacher review and printable reports.

## What the code does today, and what is not established

| Area | Source | Status |
| --- | --- | --- |
| Marking calls a local Ollama server (`http://localhost:11434` by default) | [`app/core/config.py`](../../app/core/config.py) | In code |
| Subject markers: general, lower-secondary science, Chinese essay | [`app/markers/`](../../app/markers/) | In code |
| Google Classroom release uploads a PDF to Drive, shares it with the student, patches the grade and calls `return` | [`release_submission_to_classroom`](../../app/core/google_classroom.py) | In code |
| Single-submission Classroom release checks link and credentials, not approval; bulk release selects only `approved` submissions | same file, and [`app/api/google_classroom.py`](../../app/api/google_classroom.py) | In code, read 12 Dec 2026 |
| Test suite runs | `pytest tests` on `cca32d2`, 12 Dec 2026 | Fails: 23 collection errors (`NameError: name 'Optional' is not defined` in `app/core/pdf_processor.py`) |
| Handwriting OCR accuracy, marking agreement, annotation placement | none | **Unverified** |
| Windows install, mobile tunnel, live Classroom round trip | none | **Unverified** |

Issue #1 notes that the committed tests and README feature list do not establish
field accuracy or deployment support. A wider end-to-end review is in draft
PR #3 (`docs/reviews/2026-10-26-e2e.md` on that branch).

## README claims that need correcting

From #1. Not yet applied; draft PR #3 also edits `README.md`, so the wording
change should follow that PR to avoid a conflict.

1. The README opens with "100% offline" and "Zero Cloud Dependencies". Accurate
   wording: inference and storage are local by default. Two optional modes send
   data out: Google Classroom release uploads files and grades to Google, and
   tunnel mode (`run.py --tunnel`) exposes the app through a Cloudflare URL.
2. The README says Classroom return posts "private teacher comments" and
   "rubric breakdowns". The code returns a numeric grade and a Drive PDF, and
   attaching the PDF depends on attachment restrictions. Per #1, Google's
   [assignment workflow guide](https://developers.google.com/workspace/classroom/tutorials/assignment-workflows)
   says submission comments are not exposed, and the
   [grading guide](https://developers.google.com/workspace/classroom/guides/classroom-api/manage-grades)
   says rubric scores are read-only. **Unverified** in a test domain.

## What changed around the product

Per #1, SLS's Short Answer Feedback Assistant (SAFA) offers AI feedback and
suggested marks for free-response answers, including uploaded PDFs and images,
with teacher interpretation still needed
([SLS guide, updated 20 May 2026](https://www.learning.moe.edu.sg/students/student-user-guide/assess/about-short-answer-feedback-assistant/)).
So "AI marks work" is not a reason to adopt Tallus. The candidate reason is an
offline paper workflow with subject-specific annotations placed on the script
and local teacher review. That comparison is set out in
[roadmap-validation.md](roadmap-validation.md).

## Support status

No support owner is named in the repository or the issues. Issue #1 calls
Tallus "a recent v0.1 prototype".
