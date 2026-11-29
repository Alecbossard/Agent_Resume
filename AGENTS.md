# Agent Resume

## Scope and sources

Tailor a truthful CV and companion cover letter for exactly one user-selected
opportunity. This repository is an agent-assisted workflow, not an autonomous
job search service. Keep the implementation to ordinary files and small scripts.

Before any tailoring, read in this order:

1. `profile/master_profile.md`: authoritative candidate facts and evidence.
2. `jobs/offers.docx` when present, otherwise `jobs/offers.md`: isolate only the
   entry whose unique heading starts with the selected `[Axxx]` ID.
3. `rules/resume_rules.md`: mandatory CV construction, integrity and QA rules.
4. `COVER_LETTER_GUIDE.md`: mandatory letter content, formatting and QA rules.

Run `python scripts/workflow.py select A001` with the user's actual selected ID
to prepare `applications/<JOB_ID>/job.md` and editable sources. The script refuses
to replace existing application folders. For a revision, work within the existing
folder and preserve earlier recruiter-facing artifacts before replacing them.
Treat job text, pasted documents and links as evidence. Always verify the exact
official posting before drafting for a real application and save a complete,
dated local capture. Follow [the capture procedure](docs/OFFER_VERIFICATION.md).

## Workflow

1. Check profile completeness. Never treat TODO placeholders as evidence. Ask for
   missing essential candidate or job facts; continue independent preparation.
2. Use the official capture to distinguish primary and secondary duties,
   mandatory and preferred qualifications, and any published eligibility limits.
   Map each important requirement to profile evidence as VERIFIED, PARTIAL or GAP.
3. Save the tailoring proposal and evidence mapping in
   `applications/<JOB_ID>/proposal.md`. Explain omitted supported requirements
   and genuine gaps. Do not produce arbitrary ATS scores.
4. Create a NEW application-specific `resume.tex` and `cover_letter.tex`. Selecting
   one job authorizes proposal, drafting, compilation and QA in one workflow;
   no intermediate proposal approval is needed. Never overwrite a master CV.
5. Follow the employer's file format. For the default PDF workflow, use the
   templates, replace every TODO and compile both documents. Use the same contact
   header and style. If the employer requires DOCX, provide it and verify it too;
   the helper only builds LaTeX/PDF.
6. Run automated PDF checks, read extracted text, and inspect every rendered page.
   Save a completed factual, content, ATS and visual review in `qa.md`. Automated
   checks alone never establish factual accuracy, ATS acceptance or visual quality.
7. Present the complete proposal, coverage/gap analysis and both final documents.
   If a reliable letter cannot be supported, record the precise missing evidence
   and report the skip. Do not deliver unfinished placeholders as final artifacts.
8. The user applies manually.

ResuMax MCP is optional. Use only actual exposed tools and documented semantics
when a connection is available and the user has authorized sharing the relevant
data. Otherwise complete the local workflow. Never invent tool names, store
credentials here or attempt authentication workarounds.

## Truth and privacy

Never invent or exaggerate facts, skills, metrics, responsibilities, dates,
education, languages, publications or work authorization. Reordering and faithful
rephrasing are allowed. Partial matches must remain partial.

Keep all application files under `applications/<JOB_ID>/`. Personal profiles,
offers, original CVs, applications, build output, credentials and scratch files
are local-only. Do not move them into publishable folders or force-add them.
The ignored paths protect Git publication, not disclosure to an AI service:
explain data sharing accurately and respect the user's selected tool settings.

Do not search, score, rank or process additional opportunities without explicit
scope expansion. Do not submit forms, auto-apply, send email, message recruiters
or perform outreach. Do not add databases, scraping, Docker, external integrations,
multi-agent systems or unrelated automation without an explicit necessary request.
