---
name: wiki-ingest
description: Turns sources in wiki/raw/ into linked wiki pages and updates the index. Use for "ingest", "add this to my wiki", when a new file appears in wiki/raw/, or for "check my wiki" (health check).
---

# Wiki ingest

## Ingest a source

1. Find new files in `wiki/raw/` (anything not yet listed in `wiki/log.md`).
   If the user pasted text or a link instead, save it to `wiki/raw/` first as
   `YYYY-MM-DD-short-title.md`. Never edit files in `raw/` after that.
2. Read `wiki/index.md` to see which pages already exist.
3. Read the source. Pick out the people, organisations, tools, concepts and
   projects that matter. Ask the user once, if unclear, what they care about
   in this source.
4. For each one, create or update `wiki/pages/<Page Name>.md`:

   ```markdown
   # Page Name
   type: person | organisation | tool | concept | project | source
   tags: #tag

   Two or three sentences: what it is, and why it matters to the user.

   ## Notes
   - Fact or takeaway. (from [[Source Page]])

   ## Related
   - [[Other Page]]: how they relate
   ```

   - Add to existing pages; don't duplicate them.
   - Link generously with `[[...]]`, but only to pages that exist or that you
     are creating now.
   - Create one `source` page per raw file: summary, key takeaways, link to the
     raw file.
5. Update `wiki/index.md` (one line per new page, under the right heading) and
   add a line to `wiki/log.md`.
6. Report: pages created, pages updated, and one interesting connection to
   earlier material, if there is one.

## Health check

When asked to "check my wiki":
- Find contradictions between pages, pages with no links, and links to pages
  that don't exist. Fix what you can, and list the rest.
- Suggest two or three gaps worth filling, and where the information might come from.

## Answering questions from the wiki

Start at `wiki/index.md`, open only the pages you need, follow links, and cite
the pages you used.
