# Coreball V14 development validation

## Platform regression

`railOnBoard()` retires a platform only when its highest endpoint has crossed
the floor. This replaces the V13 `FLOOR - 64` cutoff, which removed platforms
while they were visibly inside the arena. `tests/game.test.cjs` includes a
near-floor regression assertion for this behavior.

## How to run locally

```sh
npm install
npx playwright install chromium
npm test
```

For a local preview, run `python3 -m http.server 8000` from the repository and
open `http://127.0.0.1:8000/index.html`.

## Validation status

- Static diff validation: passed (`git diff --check`).
- Existing Playwright suite: not run in this environment because Node/npm is
  not installed.
- Browser visual preview: not run; the isolated browser runtime cannot reach
  the host-local HTTP server even though it responds locally.
- 100/150-wave gameplay and balance simulations: not run. They require the
  Playwright/Node test runtime above; no balancing claims should be inferred
  from this development pass.

## Scope note

This is an incremental V14 development pass. The sound changes reuse the
project's existing licensed samples plus its Web Audio synthesis, and are not
a substitute for a professionally recorded sound-design asset pack.
