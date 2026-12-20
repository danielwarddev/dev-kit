# Project Guidance

Read the matching installed skill before starting work; each skill routes to its
own references. Install the dev-kit plugin or plugins relevant to the project
type to make the matching shared skills available.

## Planning and scope

Treat ideation and planning as read-only until implementation is explicitly
requested. Do not silently disable existing features or add restrictions outside
the requested scope. Raise concerns and proposed behavior changes first; if a
constraint blocks the work, report it rather than making an unrelated change.

Work in small, independently buildable slices. Complete, verify, and review one
slice, then stop for the user's review before starting the next, unless the user
explicitly authorizes multiple slices.

Start each new spec implementation in a dedicated worktree and session; reuse
that spec's worktree for follow-up slices. Verify that its base includes required
prerequisites. Do not move unrelated uncommitted changes into it.

## Final-diff review

After any code or test change, perform a second, read-only review of the task's
final diff before finishing. No code changes means no code review. Use this
sequence as a distinct pass after implementation, not merely a claim that the
code was reviewed while writing it. A separate agent is not required.

1. Inventory the files changed for this task; exclude unrelated existing changes.
2. Map each changed file to applicable skills using their descriptions.
3. During this review pass, read each applicable skill and follow its routing to
   relevant references. Read shared references once per pass, but evaluate them
   against every relevant file.
4. Check each applicable requirement in those references against the final diff.
   Record `PASS`, `FAIL`, `N/A`, or `UNVERIFIED`, with specific code locations or
   validator/test results as evidence; explain each `N/A`. Do not skip applicable
   requirements or replace them with a single overall `PASS`.
5. Run relevant validators and tests. Resolve review findings or report what
   remains unverified; do not present unverified requirements as passed.

In the final reply, explain related files in flow order so the changes tell a
cohesive story. For each task file, give one very brief sentence explaining what
changed, what it does, and why it was needed. Group tests separately and briefly
state what behavior they cover. Include the recorded audit as a compact table
identifying the reviewed files and skill/reference paths. Passing tests alone do
not establish compliance with design or behavior rules. If a finding requires
edits, leave the read-only pass, make the fix, and review the updated diff before
finishing.

Keep the audit proportional: small, localized edits still follow this sequence,
but usually involve few skills and requirements. Behavioral, cross-file, API,
persistence/import, or test-removal changes require a complete audit of their
applicable skills and routed references.

Build settings and analyzers enforce mechanical conventions. Skills cover design
decisions and behavior that tooling cannot enforce.

Use Context7 for current library and framework documentation before making
API-dependent changes.
