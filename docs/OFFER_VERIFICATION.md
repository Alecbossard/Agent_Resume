# Verify the employer posting

For a real application, use the selected ID and local intake entry to identify
the vacancy. Open the exact job-detail page on the employer's careers site or
official recruiting portal. Check the employer, title and published reference.
Check location when postings have similar titles. Preserve the URL after
redirects, including query parameters or fragments that identify the vacancy.
Use the rendered page when JavaScript supplies the posting text.

Before drafting, save a new Markdown file in
`applications/<JOB_ID>/offer-sources/`. Use the retrieval date in its filename,
for example `2026-10-14-official.md`, and give each later capture a unique name.
Keep the intake entry and previous captures. Record the selected ID, final URL,
retrieval date, employer, exact title and reference (or “Not published”).
Follow these fields with the complete visible job text, including the duties,
qualifications, eligibility and application instructions present on the page.

If the page is inaccessible, incomplete, closed, or cannot be matched to the
selected vacancy, tell the user which URL was checked and what you observed,
then pause drafting. A generic careers page, aggregator summary or search
snippet does not establish the official job text. Keep unspecified conditions
explicitly unknown.

Use short excerpts from the capture to support the requirement mapping. The
agent performs the browser check. The Python helpers operate on local files.
Captures from real applications stay in the Git-ignored application folder.
