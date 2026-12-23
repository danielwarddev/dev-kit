# Writing Tests

Use tests early to shape design. Choose the smallest reliable level: unit tests for
isolated behavior; integration tests for collaborating units, end-to-end flows, or
file I/O. UI rendering follows its framework skill; file placement follows
`creating-and-editing-types.md`.

## Test levels

- Unit tests should be the broadest layer: keep each test small and focused on one
  isolated behavior; cover meaningful input classes and boundaries, not every
  possible value or combination.
- Integration tests should be fewer and exercise collaborations or boundaries
  such as HTTP, persistence, or file I/O. Use representative success and failure
  scenarios; test more of the system per case, not a copy of the unit-test matrix.
- End-to-end tests should be few and cover critical user workflows or cross-layer
  behavior that narrower tests do not establish. UI rendering specifics follow
  the framework skill.
- Do not duplicate the same exhaustive case matrix at every test level.
- Before removing or replacing a test, identify the behavior it uniquely covers
  and where that behavior remains covered. New unit coverage or a validation
  layer does not by itself make an integration or UI test redundant.

Do not test pure delegation, DI registration without application logic, unchanged
framework behavior, or unchanged exception propagation. Never call external
services. Do not widen production visibility for testing; extract meaningful logic.

## Naming

Choose names that clearly communicate the behavior being verified.
`When_<condition>_Then_<outcome>` is a useful convention when the condition
matters, not a required pattern. For a general rule, name the rule directly
rather than implying it applies only under the test's setup conditions.

```text
Clear:   When_ComputeHash_Called_Then_Returns_Sha256_Hex_String
Vague:   When_ComputeHash_Called_Then_Returns_Hash

Clear:   Refund_Validation_Uses_The_Normalized_Amount_Rather_Than_The_Bank_Amount
Misleading: When_Normalized_And_Bank_Amounts_Differ_Then_Refund_Validation_Uses_The_Normalized_Amount
```

## Test scope

- One test should make one behavior's failure easy to diagnose. Assertions between
  actions that check independent outcomes couple those behaviors: an early failure
  stops the test before later behaviors run, and the reported failure does not make
  clear which behavior is independently broken. Split independently meaningful
  outcomes into separate tests; keep a sequence together only when earlier actions
  are setup or are necessary to produce one final behavior.

## Setup

- Keep tests deterministic; substitute external services, clocks, randomness, and
  environmental boundaries. Prefer `Substitute.For<T>()` over handwritten fakes
  when it can express the behavior.
- Use Arrange/Act/Assert without label comments. Omit phase-separating blank lines
  when each phase is one line (including two-line Act/Assert tests); otherwise
  separate phases and logical groups within substantial setup.
- Keep trivial setup inline. Extract helpers only for meaningful repetition or
  clearer intent. For shared setup, initialize class-level doubles and the subject
  in the constructor; xUnit creates a fresh instance per test.
- In database tests using the repository's base class, initialize the subject once
  from its context factory in the constructor and store it in a private readonly
  field, rather than calling `CreateService()` per test.

## Assertions and coverage

- Assert observable values/state/output. Use `BeEquivalentTo` for several properties
  when clearer than individual assertions. Use `Received`/`DidNotReceive` only when
  the interaction itself is the behavior and cannot otherwise be observed.
- At public boundaries with meaningful input or state rules, test public behavior
  directly with representative accepted, rejected, and boundary cases for each
  distinct rule or outcome. A happy-path test alone is insufficient when the
  boundary has meaningful rejection paths; caller tests verify integration but do
  not replace focused unit coverage. Cover behavioral decisions, not every
  implementation branch, and avoid duplicating exhaustive case matrices at higher
  test levels.
- Before declaring completion, cover all behavior introduced by the change,
  including supporting validation, not just the current requirement's happy path.
  Check relevant rejected inputs, empty/unavailable/boundary cases, and mixed
  valid/invalid input. When skipping data, check that malformed data isn't silently
  discarded. Don't chase branch coverage for its own sake.
- Use theories for cases sharing one verification path. Expected values may vary,
  but flags must not branch assertions or expected-diagnostic setup; use separate
  named facts for diagnostic/no-diagnostic or otherwise different paths.
