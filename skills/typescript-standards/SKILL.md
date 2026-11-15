---
name: typescript-standards
description: 'TypeScript and JavaScript standards. Use when adding, editing, or reviewing TypeScript or JavaScript code or tests, including React components and frontend tests.'
argument-hint: 'The TypeScript or JavaScript task you are about to start'
---

# TypeScript Standards

## Component and API boundaries

- Pages coordinate data loading and page-level states, such as loading, failure,
  and empty results. Keep request caching and refresh behavior with the page or
  an appropriate feature hook.
- Extract a cohesive UI component when it has a distinct rendering responsibility
  or makes the page easier to understand. Pass the data it needs through props;
  don't extract components merely to reduce file length.
- Put backend HTTP calls in an API client, keeping request and response
  handling out of components. Add methods as needed rather than introducing a
  generic abstraction for a single call.

## Testing levels

- Component tests are unit-like: render the component with supplied props and
  verify its visible behavior without involving the page or API.
- Page tests are integration-like: exercise the page, its components, query
  handling, and API client together. Mock network requests at the boundary
  rather than mocking the client by default; verify loading, errors, empty
  results, and delivery of loaded data as applicable.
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
