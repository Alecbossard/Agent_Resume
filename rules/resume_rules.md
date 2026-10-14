# Resume tailoring rules

These rules apply to every proposal, draft, QA pass and final CV. Candidate facts
come only from `profile/master_profile.md`; no example or template is evidence.

## 1. Objective

Produce a truthful resume that parses as text and is easy for a recruiter to scan.
Use relevant job vocabulary only when supported by real evidence. Never optimize
for an invented ATS percentage or sacrifice readability for keyword tricks.

## 2. Length and density

Default to one page for an internship or early-career application. Use more only
when the candidate explicitly approves it or the employer requires it. Remove
irrelevant content and shorten wording before reducing font size or margins.
Aim for a well-used page when relevant evidence exists; never pad sparse evidence.
Use readable body text (normally 10-12 pt), consistent spacing and sensible margins.

## 3. Structure and formatting

Use a single column, standard text, ordinary bullets and conventional headings:
Education, Experience, Projects, Technical Skills; an optional concise summary.
Place the strongest relevant evidence early. Education normally appears near the
top for students; adapt ordering to the candidate's career stage.

No layout tables, text boxes, skill bars, photos, decorative icons or graphics.
Keep essential contact information in the document body, not only in a header or
footer. Use ordinary clickable text for links. All critical content must survive
plain-text extraction in a sensible reading order.

## 4. Delivery format and naming

Follow the employer's requested format. Otherwise export a selectable, text-based
PDF, never an image-only PDF. The helper supports LaTeX/PDF; a required DOCX needs
separate creation and verification.

Name the recruiter-facing file `First_Last_TargetRole_CV.pdf`, using the verified
candidate name and a short professional role. Use ASCII filename components for
portability; preserve correct name spelling and accents inside the document.
Do not include internal job IDs, version labels, dates, FINAL or software names.
Name the companion letter `First_Last_TargetRole_Cover_Letter.pdf`.

## 5. Requirement and evidence mapping

Read the selected application's `job.md`. Separate core responsibilities,
required qualifications, preferred qualifications and technical/domain vocabulary.
Map every item to explicit profile evidence:

- VERIFIED: the requirement is directly supported and may be claimed.
- PARTIAL: adjacent evidence exists; describe its actual scope without upgrading it.
- GAP: no equivalent evidence; do not claim it or infer proficiency.

Save evidence references in `proposal.md`. Report supported requirements included,
supported requirements omitted for space/relevance, and genuine gaps. Inspect all
relevant evidence instead of stopping at the first obvious matches.

## 6. Bullets and results

Prefer precise factual verbs such as Developed, Implemented, Evaluated, Built,
Integrated or Analyzed when they describe the actual contribution. Avoid vague
openings such as Responsible for or Worked on when a precise verb is available.

Use outcome + verified evidence/metric + technical method where helpful, in any
natural order. When no metric exists, use action + technical context + actual
output. Never fabricate percentages, scale, deployment, ownership or impact.
Preserve the metric's units, baseline, evaluation conditions and limitations.
Academic prototypes and simulations must not become industrial deployments.

Order bullets by relevance, contribution, result and technical depth. A primary
experience often merits 3-4 bullets, secondary experience 1-3, and a selected
project 1-3. These are guidelines; the profile and page space determine the result.
Avoid technology inventories inside bullets and repetitive claims.

## 7. Skills, projects and experience

Select only verified skills relevant to this offer, ideally demonstrated in
experience or projects. Use useful categories; omit generic soft-skill lists.
Demonstrate collaboration through actual work. Include languages when relevant,
using only recorded proficiency levels; never infer native or fluent status.

Choose projects only from the profile. Do not invent additional projects or merge
distinct experiences, responsibilities or their metrics. Include another project
only when it improves supported requirement coverage and fits readably.

## 8. Education, summary, language and dates

Copy verified institutions, degrees, specializations and dates accurately. Use
one language consistently, translating degree descriptions faithfully without
upgrading their level. Include rank, coursework or honors only when verified and
relevant. Do not insert candidate-specific education from an example.

A summary is optional: normally two concise lines positioning the candidate for
the role using supported facts. Omit generic personality adjectives.

Use one consistent date style. Use past tense for completed work and present tense
only for genuinely ongoing responsibilities. Do not infer an end date.

## 9. Contact details

Use the verified candidate name, city/country, email and relevant links. Include a
phone number only if recorded and the candidate wants it used. Omit absent optional
links rather than inventing them. Keep email visible; use distinct Portfolio,
LinkedIn and GitHub labels when those verified links exist. Do not publish private
contact information in this repository.

By default omit street address, photo, birth date, gender, nationality and marital
status. Add personal information only when appropriate and explicitly requested.
Never infer visa status or work authorization.

## 10. Voice

Prefer direct, concrete language. Remove inflated or generic phrases such as
"leveraged cutting-edge", "results-driven", "synergized" or "revolutionized".
Technical precision and scope matter more than impressive adjectives.

## 11. Final QA

- [ ] Correct selected job, company and role; no other offer mixed in.
- [ ] Every claim, date, technology, metric and link traceable to the profile.
- [ ] Partial matches accurately scoped; gaps unclaimed; no invented facts.
- [ ] Relevant evidence prioritized and supported keywords used naturally.
- [ ] Projects, experience and Technical Skills tailored; no keyword stuffing.
- [ ] Standard headings, one column, no layout tables or text boxes.
- [ ] Contact details, spelling, grammar, dates and tenses checked.
- [ ] No TODO placeholders or generic inflated wording.
- [ ] Default one-page limit met; page utilization and legibility inspected.
- [ ] Text selectable; extracted text complete and reading order verified.
- [ ] Every rendered page checked for clipping, overlap and missing glyphs.
- [ ] Actual hyperlink destinations verified against the profile.
- [ ] Correct professional PDF filename; master/original CV preserved.
- [ ] Matching letter created and checked using `COVER_LETTER_GUIDE.md`, or a
      precise evidence-based reason for skipping recorded and reported.
- [ ] Proposal, coverage/gaps, final artifacts and honest QA status delivered.

Keep application QA in `applications/<JOB_ID>/qa.md`. Automated page/text checks
are only part of this checklist and cannot certify employer ATS acceptance.
