# Roadmap / contribution ideas

The following are contribution ideas; completed items are marked. Open a discussion or issue before substantial implementation.

1. **Good first issue: CSV review export.** Add a claim-per-row CSV report with ID, citation count, finding codes and review-note fields. Document spreadsheet formula injection handling; test quotes, commas, newlines, Unicode, and leading formula characters. Existing Markdown/JSON and exit codes must stay unchanged.
2. **Implemented: optional explicit human-review status.** The validated review_status and optional review_note are separate from automated citation findings.
3. **Help wanted: offline inline-citation importer.** Convert a deliberately small, documented subset of saved Grok inline citation syntax into proposed claim/source JSON. No network, no fabricated claim-to-source mapping, report unparsed text/ambiguous references explicitly, and use synthetic fixture tests.
