# Tallus roadmap validation

Status: draft for owner review (Refs #1, #2). Written 12 December 2026. This
note sets out what has to be decided and measured. It does not approve
implementation or archival (#2).

## The question

SLS's Short Answer Feedback Assistant (SAFA) already gives rubric-based
suggested marks and feedback, and MagicSchool describes teacher feedback
workflows (#2, sources:
[SLS teacher guide](https://www.learning.moe.edu.sg/teachers/teacher-user-guide/assess/add-short-answer-feedback-assistant/),
[MagicSchool FAQ](https://www.magicschool.ai/faq)). Neither shows equivalent
performance on local handwritten science diagrams or Chinese grid-paper
essays (#2).

Tallus's candidate advantage (#1, #2): a reproducible, local scanned-paper
workflow with reviewable evidence and specialist subject markers. This is a
hypothesis. Nothing in the repository measures it yet (see
[2026-09-development-context.md](2026-09-development-context.md)).

## Decisions the owner needs to make

From #2. All open.

| Decision | Options in the issues | Current answer |
| --- | --- | --- |
| First subject and level | Chinese grid essays or lower-secondary science (#1) | Open |
| Acceptable marking tolerance | not specified | Open |
| Target hardware and model | not specified; code defaults to `qwen3.8:latest` via Ollama ([`config.py`](../../app/core/config.py)) | Open |
| Maintaining owner | not named | Open |

## Proposed milestone: one subject, scan to review to export

From #1 and #2:

1. Prerequisite (added from the 12 Dec 2026 test run, not in the issues):
   the test suite fails to collect on `cca32d2` (23 errors), so fix that
   before a pilot build.
2. Use synthetic or school-authorised, de-identified scripts only, with
   consenting teachers.
3. Measure OCR accuracy separately from marking agreement.
4. Record unsupported layouts, abstentions and repeatability across runs.
5. Measure teacher correction effort, annotation placement, rubric agreement
   and total teacher time, against manual marking and against the approved
   alternative (#1 points to SLS SAFA; to confirm).
6. Write down what stays on the machine and what the optional Classroom sync
   and tunnel mode send out.
7. Server rejects release of unapproved work, for single and bulk release,
   before any upload or grading. Single release lacks this check today.
8. Hold further analytics and resource-generation features until the steps
   above are done.

What a pilot ships with (#1): reproducible installation, model and hardware
guidance, the review queue, and an explicit export step.

## Outcomes

From #1 and #2.

- **Extend** if a named owner and pilot show a repeatable teacher benefit with
  acceptable correction effort.
- **Keep as reference** if the architecture is useful but no one can support
  deployment. Preserve a reference release.
- **Archive** only after an owner and dependency review finds no continuing
  use and no differentiated pilot case. Keep provenance and creator
  attribution, and redirect the documentation.

## Acceptance checklist (#1)

- [ ] README separates the September 2026 implementation, measured capability
      and roadmap, and names support owner and status.
- [ ] Local, Classroom and tunnel modes have accurate data-flow descriptions.
- [ ] Classroom capabilities and assignment-origin restrictions match a
      test-domain demonstration.
- [ ] Server rejects single and bulk release of unapproved work before
      uploading or grading.
- [ ] One subject pilot records baseline, hardware and model, teacher
      corrections and a keep, extend or archive decision.

## Open questions

- Who owns Tallus now, and will J1a3n stay involved?
- Is SAFA the approved alternative to benchmark against, or is there another?
- Can any school supply de-identified scripts, and under what approval?
