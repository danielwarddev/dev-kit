---
name: typescript-standards
description: 'TypeScript and JavaScript standards. Use when adding, editing, or reviewing TypeScript or JavaScript code or tests, including React components and frontend tests.'
argument-hint: 'The TypeScript or JavaScript task you are about to start'
---

# TypeScript Standards

## Component and API boundaries

- Components and pages should primarily focus on presentation. Avoid large
  chunks of logic in them; move cohesive logic into an appropriate hook or
  separate module.
- Pages coordinate data loading and page-level states, such as loading, failure,
  and empty results. Keep request caching and refresh behavior with the page or
  an appropriate feature hook.
- When a page combines request/state coordination with distinct visual regions,
  such as an editor form and repeated cards with their own actions, extract those
  cohesive regions into components. Keep shared loading, query, and mutation state
  in the page or a hook, and pass focused data and callbacks to the components.
  Do not extract components merely to reduce line count.
- Treat a component with roughly 200 or more lines as a code smell worth reviewing
  for cohesive subcomponents or hooks. It is a signal to examine responsibilities,
  not an automatic extraction threshold.
- Put backend HTTP calls in an API client, keeping request and response
  handling out of components. Add methods as needed rather than introducing a
  generic abstraction for a single call.

## Testing levels

- Every component should have a direct test at its own
  boundary, using only the minimal providers or router context it requires.
  Parent/page tests may exercise it too, but do not replace its direct test.
- Test user-observable behavior and accessibility semantics, not styling details.
  Do not assert CSS classes, computed styles, theme variants, or CSS-only
  `data-*` attributes.
- Component tests are unit-like: render the component with supplied props and
  verify its visible behavior without involving the page or API.
- Page tests are integration-like: exercise the page, its components, query
  handling, and API client together. Mock network requests at the boundary
  rather than mocking the client by default; verify loading, errors, empty
  results, and delivery of loaded data as applicable.
- Keep page tests focused on page-owned orchestration: page states, query wiring,
  and opening or closing child flows. Avoid one oversized page test that walks
  through every child form, preview, save, and refresh step.
- When a child component owns a cohesive API-backed workflow, test its detailed
  behavior at that component boundary with HTTP mocked at the network boundary.
  Keep a smaller page test for launching and wiring that flow; do not repeat the
  same workflow assertions at both levels.
- When extracting a presentational component, move its isolated rendering and
  interaction tests with it; these tests should use supplied props and not
  involve the page or API.
- Add focused client tests when its behavior becomes complex or is shared by
  multiple consumers. Use narrower mocks when they make a specific test clearer.

## Test naming

Write Jest-style test descriptions as `it('should <outcome> when <condition>')`.
Use `describe` to provide the shared context; a separate "given" in each test name
is not necessary.

```typescript
describe('item list', () => {
  it('should show an empty state when no items are available', () => {
    expect(screen.getByText('No items to display')).toBeVisible()
  })
})
```
