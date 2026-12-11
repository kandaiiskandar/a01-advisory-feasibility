# A01 Research Knowledge Package V1.0

Documentation handoff for Claude Code, 11 December 2026. This archive is not an initialized executable repository. It contains the full D01–D04 Markdown exports, consolidated D05 Passes 1–3, research policies, phase acceptance criteria, traceability, prior research context and available original competing PDFs. No SPATA, dataset generation, solver or experiment implemented.

## Start with Claude
Extract the folder to a new local project (or carefully merge into existing workspace without overwriting). Open Claude Code there. Send:

> Read CLAUDE.md, AGENTS.md, RESEARCH_CONTEXT.md, IMPLEMENTATION_PLAN.md and ACCEPTANCE_CRITERIA.md. Review relevant D04/D05 and AAI2026 context. Begin P3.0 only. Preserve all research artifacts, record missing inputs, initialize the repository/environment and documentation, execute relevant checks, write docs/reports/P3_0_REPORT.md with actual results and stop. Do not implement contracts, generator, oracle, solvers or SPATA; do not run experiments or download models.

Do not ask Claude to read all PDFs on every task. Consult D01–D03 for evidence and D04–D05 for implementation requirements. Treat source references as read-only. Review each report before authorizing the next phase.

## Source coverage
D01–D04 are direct Google Docs text/markdown exports (source names simplified, bytes preserved); D05 files are consolidated specifications from the conversation, not verbatim chat exports. AAI2026 final manuscript and audit were read in Project Files, but copying raw bytes was unavailable; the included summaries preserve scope and key provenance. Original raw CSVs and final paper/audit files are not bundled. Add them from your own repository before HIST work. P01 PDF was not mounted; nine P02–P10 PDFs are included. See SOURCE_REGISTER.md. The Google Docs were not modified. Prior references and limitations are preserved rather than silently corrected. No new literature search. No domain validation performed.

Verify package integrity with `sha256sum -c MANIFEST.sha256` from package root (or equivalent local SHA-256 tool). The manifest covers included files, not missing source data.
