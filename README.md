# Grok Evidence Ledger

Offline citation coverage checks for human-reviewed research notes, including claims copied from Grok responses. Keep a source registry, link claims to explicit source IDs, find gaps or duplicate references, and produce a Markdown review sheet. No account, API key, dependency, or network request is needed.

**Independent, unofficial project.** Not affiliated with or endorsed by Grok or xAI.

## Why this exists

The [official citation documentation](https://docs.grok.com/developers/tools/citations) distinguishes sources encountered during research from inline citations attached to response text. A URL in a general source list is not necessarily evidence for a specific claim. This utility helps organize that distinction; it does not judge whether a claim is true.

## Quick start

Requires Python 3.10 or newer. From a clone of this repository:

```sh
python evidence_ledger.py examples/clean.json
python evidence_ledger.py examples/review.json --format json
python evidence_ledger.py examples/review.json > report.md
python -m unittest discover -s tests -v
```

The first command exits 0 with: **Coverage: 1/1 claims; 1 registered sources; 0 findings.** The review fixture deliberately has missing and duplicate references: the report shows coverage of **1/3 claims**, **3 registered sources**, and **6 findings**, with exit code 1. Redirection still creates the review sheet when findings are present.

## Use your own response

1. Manually split the answer into individually checkable claims or assertions.
2. Register each source with a unique ID and URL. A Grok response's full source list can be used as this registry.
3. Attach source IDs to claims based on actual inline citations or your own review; do not assign all available URLs to every claim.
4. Run the checker; open the report and verify the source contents yourself.

Example input (synthetic data):

```json
{
  "title": "Release review",
  "sources": [
    {"id": "notes", "title": "Release notes", "url": "https://example.com/release"}
  ],
  "claims": [
    {"id": "c1", "text": "The release adds export.", "citations": ["notes"],
     "review_status": "needs context",
     "review_note": "Confirm the release date separately."}
  ]
}
```

The format is the project's own JSON contract, not an official provider response format. Source and claim IDs are 1–64 ASCII letters, numbers, underscores, dots or hyphens, starting with a letter or number. Required: sources array; nonempty claims array; source id and url; claim id, text, citations array. Optional: ledger title, source title, claim review_note and review_status. Input cap: 2 MiB. Unknown fields, malformed JSON, duplicate IDs/keys and non-HTTP(S) URLs are rejected.

### Human review

A claim may include `review_status`, one of the exact strings `unreviewed`, `confirmed by reviewer`, `disputed` or `needs context`. If omitted, it defaults to `unreviewed`. The existing optional `review_note` can record the reviewer’s reasoning or outstanding questions. Both fields appear in JSON and Markdown; the status is supplied by the input, not assigned or verified by the tool.

Review status never changes citation coverage, automated findings, or the audit's exit code. A claim marked `confirmed by reviewer` can still have missing citations; a disputed claim with no coverage findings can still exit 0. A clean report is not evidence that a human has reviewed its claims or that they are true.

### Findings

| Code | Meaning |
| --- | --- |
| missing-citation | Claim has no references to known source URLs. |
| unknown-reference | Citation ID does not exist in registry. |
| duplicate-reference | Claim repeats an ID or reuses the same normalized URL under another ID. |
| duplicate-source | Two source entries have the same normalized URL. |

Repeated use of a source across different claims is fine. Unreferenced sources are listed separately as information, not findings. Normalization is deliberately conservative: scheme and host case, default port, empty path, and fragment only; it does not sort queries, resolve redirects, or infer that two distinct paths are the same.

### Exit codes

- 0: structurally valid ledger, no findings.
- 1: ledger parsed, coverage or duplication findings present.
- 2: invalid input, arguments, or read error.

### Limitations and privacy

This is a checklist, not a fact checker. It does not retrieve pages, evaluate sources, verify reachability, extract citations automatically, authenticate, or call a model. The Markdown and JSON contain the submitted claims, URLs, and reviewer notes. Keep sensitive input and reports local; don't commit them or share without inspection. URLs are displayed as code in the Markdown and the tool never visits them. The examples intentionally use example.com and example.org.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the test and PR checklist, [ROADMAP.md](ROADMAP.md) for open directions, and [SECURITY.md](SECURITY.md) for reporting concerns. MIT licensed.
