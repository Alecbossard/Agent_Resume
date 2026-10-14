# Contributing

Keep the workflow small: plain files and standard-library Python. Explain the
concrete issue and the resulting behavior in your pull request. Update the French
and English quick starts when commands or expectations change.

Use fictional fixtures or empty forms. Never include real candidate profiles,
contact details, CVs, offers, application folders, API keys or authentication logs.
Do not relax evidence rules or turn the workflow into automatic applications.

Run from the repository root before sharing:

```sh
python -m unittest discover -s tests -v
```

Stage only public toolkit files, then inspect exactly what will be committed:

```sh
python scripts/check_public.py --tracked
git diff --cached
```

The guard reads Git's index, including staged file contents. New public file
categories need explicit updates to `.gitignore` and the guard's allowlist. It
blocks unexpected paths and several common leak patterns, but is not a complete
PII or secret scanner. Manual review is still required.

For LaTeX layout changes, compile both templates in a temporary local folder,
extract the text and inspect the rendered pages. Never commit the resulting PDF,
screenshots or personal example. The filled profile and final application QA must
stay in ignored private folders.

Contributions are provided under the repository's MIT license. Keep employer
postings and candidate evidence local rather than redistributing third-party data.
