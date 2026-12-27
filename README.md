# Test Automation Framework

A production-shaped test automation framework in Python: Playwright UI
tests in the Page Object Model, a pytest API suite with contract and
data-driven checks, and a demo application bundled in so the whole
thing runs anywhere with two commands. No external services, no
accounts, no secrets.

Built by Buchi Uwakwe as public proof of work for test automation
engineering. The demo app is original and disposable; the framework
patterns are the point.

```bash
pip install -r requirements.txt
playwright install chromium
pytest            # everything
pytest -m api     # just the API suite
pytest -m ui      # just the UI suite
pytest -n auto    # everything, in parallel
```

## What is in it

- `demo_app/` — a tiny stdlib web app (sign-in, dashboard, token-auth
  JSON API) that exists to be tested. The test session boots it on a
  free port automatically.
- `framework/` — the reusable layer: environment-driven config, an API
  client with auth handling and response timing, and Page Objects whose
  selectors live in exactly one place.
- `tests/api/` — auth, users, and orders: happy paths, negative cases,
  authorization boundaries (an analyst sees only her own orders),
  response-shape contracts, and a response-time budget.
- `tests/ui/` — sign-in success and failure, and role-based dashboard
  content, written in user actions, not selectors.
- `tests/data/` — external test data driving parametrized cases.
- `.github/workflows/ci.yml` — API tests, UI tests, then the full
  suite in parallel on every push.

## Design decisions worth noticing

- **Tests boot their own environment.** A session fixture starts the
  app on an ephemeral port and waits for it to answer, so a green run
  means the same thing on a laptop and in CI.
- **Contracts over snapshots.** API tests assert response shapes and
  invariants (field sets, status enums, no password fields) rather than
  brittle exact payloads.
- **Authorization is tested, not assumed.** The same endpoint is
  exercised as admin, as analyst, and unauthenticated, because role
  boundaries are where real defects live.
- **Selectors have one home.** When the UI changes, Page Objects change;
  tests keep reading like the behavior they verify.

## The other half of the portfolio

AI evaluation work (benchmark design, agent evaluation, regression
gates for models) lives in
[ai-evaluation-engineering](https://github.com/Buchirano/ai-evaluation-engineering).
