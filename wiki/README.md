# Wiki

A knowledge base the AIOS keeps for you, from plain markdown files.

- `raw/`: drop sources here untouched (articles, meeting transcripts, notes,
  video transcripts, PDFs). Never edited after they land.
- `pages/`: the AIOS turns sources into one page per person, organisation,
  tool, concept or project, linked with `[[Page Name]]` links.
- `index.md`: a one-line entry for every page, grouped by type. Read this first
  when looking something up.
- `log.md`: what was ingested, when.

To add something: put it in `raw/` and say "ingest it" (the `wiki-ingest` skill).
To browse it visually, open this folder as a vault in Obsidian (optional).
