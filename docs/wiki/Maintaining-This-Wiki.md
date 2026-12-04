# Maintaining This Wiki

This wiki is a mirror. The source of truth is `docs/wiki/` in
the repository; the Publish Wiki workflow copies those pages
into the GitHub wiki on every push to `main`.

## Rules

- **Never edit pages in the wiki editor.** The next publish
  overwrites them. Edit the file in the repo and open a pull
  request.
- **Every page ends with a Next link** (except the index pages
  Contents and Reading-Order). The Next chain is checked by the
  test suite: Home → The Reference Environment → Lab 00 →
  Lab 01 → Lab 02 → Lab 03 → Lab 04 → Lab 05 → Lab 06 →
  Capstone → Glossary → Troubleshooting → Contributing →
  Roadmap → Maintaining This Wiki → Home.
- **Internal links use page names**, not URLs: `[Lab 00](Lab-00-Setup)`.
  The test suite checks that every internal link resolves.
- **Ports in the wiki must be published ports.** Do not write a
  `127.0.0.1:PORT` that the Compose file does not publish — the
  test suite checks that too.

## First run

The wiki's git repository does not exist until the first page is
created in the Wiki tab on GitHub. If the Publish Wiki workflow
fails on the clone step, create any first page in the Wiki tab
and re-run the workflow.

Next: [Home](Home)
