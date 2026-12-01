# Project Guidance

Read the matching skill before starting work. Skills live in `.claude/skills/`;
each skill routes to its own references.

After any code or test change, perform a second, read-only review of the task's
final diff before finishing. No code changes means no code review. Use this
sequence:

1. Inventory the files changed for this task; exclude unrelated existing changes.
2. Map each changed file to applicable skills using their descriptions.
3. Read each applicable skill and follow its routing to relevant references.
   Read shared references once, but evaluate them against every relevant file.
4. Check each applicable requirement in those references against the final diff.
   Record `PASS`, `FAIL`, `N/A`, or `UNVERIFIED`, with evidence; explain each
   `N/A`. Do not skip applicable requirements.
5. Run relevant validators and tests. Resolve review findings or report what
   remains unverified; do not present unverified requirements as passed.

Keep the audit proportional: small, localized edits still follow this sequence,
but usually involve few skills and requirements. Behavioral, cross-file, API,
persistence/import, or test-removal changes require a complete audit of their
applicable skills and routed references.

Build settings and analyzers enforce mechanical conventions. Skills cover design
decisions and behavior that tooling cannot enforce.

Use Context7 for current library and framework documentation before making
API-dependent changes.
