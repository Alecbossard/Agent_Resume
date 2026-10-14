# Cover letter guide

Read during every tailoring workflow after the profile, selected offer and CV
rules. Then read that application's `job.md`, tailored CV and `proposal.md`.

## Content

- Use the candidate's requested language, otherwise the posting's language.
- Write 250-350 body words, excluding contact details, subject, greeting and
  signature. Keep the letter on one page.
- Address the exact verified company, role and work described in the posting.
- Choose two or three supported experiences or strengths. Add engineering or
  professional context beyond the CV: problem, contribution, method, outcome
  and why that evidence matters for the employer's stated work.
- Give a specific reason for applying grounded in the offer or verified sources.
- Use job terminology only when it accurately describes actual experience.
- Never invent a skill, company fact, responsibility, metric, degree, language
  level or work authorization. Do not turn academic work into production ownership.
- If the offer or profile cannot support a reliable letter, record the exact
  missing facts and report the skip instead of filling gaps with generic content.

## Voice and structure

Use natural, concise professional language. Be confident and modest; avoid praise,
keyword lists, repeated CV bullets and corporate filler such as "I am thrilled",
"your esteemed company", "excellent fit" or "passionate about innovation".

Prefer four short paragraphs (three if more natural):

1. Name the role and company, the verified reason for applying and strongest fit.
2. Explain the primary relevant experience with concrete supporting detail.
3. Add complementary evidence and its relevance without inventorying the CV.
4. State a plausible contribution, thank the reader and close simply.

Use `Dear Hiring Manager,` in English, or its appropriate local-language equivalent,
unless a responsible recipient is reliably verified. Never guess a person's name.

## Layout and files

Match the CV's page size, font family, contact header, monochrome style, margins
and link treatment. Use ordinary selectable text, no graphics or layout tables.
The starting layout is `templates/cover_letter.tex`; replace every TODO.

Save `applications/<JOB_ID>/cover_letter.tex`. Replace `_CV.pdf` in the CV filename
with `_Cover_Letter.pdf` for the recruiter-facing letter. Preserve source and
prior application artifacts. Selection authorizes both documents without an
intermediate approval step.

## Final QA

- [ ] All candidate facts supported by the profile; employer facts verified.
- [ ] Correct company and role; the letter requires substantive rewriting to
      apply to a different employer.
- [ ] Strongest supported requirements addressed and genuine gaps left unclaimed.
- [ ] Concrete context added beyond the CV, without invented impact.
- [ ] Body 250-350 words; three or four short paragraphs; recipient verified or
      generic professional greeting used.
- [ ] No TODOs, generic filler, inflated claims or repeated bullet inventory.
- [ ] Spelling, grammar, dates and actual link destinations checked.
- [ ] Exactly one page; selectable text; complete and ordered extraction.
- [ ] Rendered page inspected for clipping, overlap, glyphs, breaks and density.
- [ ] Matching CV style and correct recruiter-facing filename.

Record checks in the application's `qa.md`; do not claim a manual review was
performed on the basis of automated output alone.
