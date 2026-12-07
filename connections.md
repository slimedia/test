# Connections

Every tool {{NAME}} uses, grouped by area, and how the AIOS reaches it.
Connect the most important ones first; you don't need all of them on day one.

**Ways to connect, easiest first:**
1. **Claude connectors** (Settings → Connectors in the Claude app): Gmail,
   Google Calendar, Google Drive, Slack and many more. No keys to manage.
2. **A command-line tool** the vendor provides, if one exists.
3. **The tool's API** with a key in `.env`, plus a reference doc in
   `references/<tool>-api.md` listing the endpoints you use.
4. **Browser automation**, as a last resort for tools without an API.

Prefer a separate account or a read-only key for the AIOS where the tool allows it.

| Area | Tool | How it connects | Status |
|---|---|---|---|
| Revenue (sales, payments, accounting) | {{TOOL}} | | not connected |
| Customers (CRM, community, support) | {{TOOL}} | | not connected |
| Calendar | {{TOOL}} | | not connected |
| Comms (email, chat) | {{TOOL}} | | not connected |
| Tasks (projects, to-dos) | {{TOOL}} | | not connected |
| Meetings (notes, recordings) | {{TOOL}} | | not connected |
| Knowledge (docs, files, wiki) | `wiki/`, local files | built in | connected |

Status is one of: `not connected`, `read only`, `connected`.
