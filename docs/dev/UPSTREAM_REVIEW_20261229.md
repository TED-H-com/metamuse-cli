# Upstream PR maintenance review, 2026-12-29

## Scope and disposition

Baseline: `3aa5c8b662530bce85cab92fa7e4987ae541e75c` (main). There were no newer
main commits or releases; the latest release remained `v0.1.0a2`. Seven PRs were
open and no open issues were returned. This is a maintenance review, not release
or LIVE acceptance.

| PR | Reviewed head | Disposition |
| --- | --- | --- |
| #34 | `625cc152d9c8b58d97ee85514d09a835e23bb5ec` | Integrate CLI tests. |
| #35 | `9034194f7dd142b84cce992e6e89f3a43199ccb5` | Integrate lazy imports with lint, test-seam and subprocess coverage fixes. |
| #36 | `eeb65672b0e177adc19eb00883191f33384fba9b` | Block; test-specific permission bypass and unscoped test monkeypatch. |
| #38 | `568d13994969a4c079eef172b63472d8bff767ad` | Integrate current API/capability documentation. |
| #39 | `c6afb3ca02e8a317281e38b1fd70535cd325e9c0` | Integrate docstrings/descriptions with corrected transaction ownership wording. |
| #40 | `45eabab5f5fcba43cecedb4cc7716ae1a4549a01` | Integrate certifi update, then advance to advisory-recommended 2026.10.19; update both notice tables. |
| #41 | `1d37cde7f4c4510d3e43bd4efed03efc05f20f6d` | Block; canonical JSON input regressions despite green historical CI. |

Original commits are retained as merge parents. No source from #36 or #41 is
included. Main's strict required `check` gate must pass on the integration PR
before merge; old PR checks are not substituted for this gate.

## Requirements and changes

- B01/B17, FR-019/021, AT-035: existing certifi/OpenTelemetry dependency updates and license notice
  synchronization. No new dependency or vendored third-party source.
- B02/B14, FR-001/002/018, AT-001/026: API documentation, CLI help/error handling,
  generated schema descriptions and installed CLI/MCP smoke coverage.
- B08/B14, FR-019/020, AT-028/029/031: preserve approval/secret tests when imports
  become lazy; review the unmerged security PR using synthetic local files.
- B16, FR-023, AT-036: lazy plain-text help avoids importing app/models/jobs and
  Pydantic. No timing/RSS benchmark or full AT-036 performance claim is made.

Changed runtime files: `src/metamuse/cli.py` (lazy imports), `app.py` and
`models.py` (docstrings only). Models validation, store, jobs and SQL migrations
are unchanged. `application()` documentation now correctly says each operation
owns transactions and success envelopes; the decorator validates, maps errors,
and appends status/warnings.

Changed tests: `test_cli.py`, `test_lazy_imports.py`, `test_feature_seam.py`,
`test_approval_terminal.py`, `test_safety_permits.py`, `test_safety_secrets.py`.
Tests patch app/jobs at the owning modules instead of relying on eager CLI
imports. Subprocess tests cover root/jobs/mcp help and JSON help envelopes.

Other changed files: README, THIRD_PARTY_NOTICES, CORE_API, site/page.json,
uv.lock, design MANIFEST, design envelope/MCP schemas and their packaged copies.
All four schema diffs were compared after removing descriptions: validation
structure is identical to baseline. Canonical schema generation leaves no diff.

## Validation

Python: uv-managed CPython 3.12.13. Temporary stores use disk-backed scratch
(`TMPDIR=/var/tmp`), outside the checkout. No real accounts or product LIVE calls.

| Exact command / check | Result | Evidence |
| --- | --- | --- |
| `uv sync --locked --python 3.12.13 --group dev --extra remote --extra facebook` | Success, certifi 2026.10.19 and opentelemetry-api 1.45.2 installed | dependency setup |
| `uv run --locked ruff check .` | All checks passed | OFFLINE |
| `uv run --locked ruff format --check .` | 388 files already formatted | OFFLINE |
| `uv run --locked python docs/design/validate_design_pack.py` | Passed, 32 requirements / 22 backlog tasks / 54 specified acceptance cases; zero product acceptance cases executed by this validator | OFFLINE |
| `uv run --locked python -m metamuse.schemas` followed by `git diff --exit-code -- docs/design src/metamuse/data/schemas` | No generated drift | OFFLINE |
| `uv run --locked python tests/fixtures/corpus/check_corpus.py` | All seven checks passed, 34 files | FIXTURE |
| `TMPDIR=/var/tmp scripts/smoke_wheel.sh` | Passed: isolated installed wheel, init/doctor, synthetic demo, account setup, MCP stdio with 19 tools | OFFLINE/FIXTURE/INTEGRATION |
| Targeted pytest command below | 352 passed in 72.18s on final dependencies | OFFLINE/FIXTURE/INTEGRATION |
| `git diff --check` | Passed | OFFLINE |

```sh
TMPDIR=/var/tmp uv run --locked pytest -q \
  tests/test_cli.py tests/test_lazy_imports.py tests/test_approval_terminal.py \
  tests/test_safety_permits.py tests/test_safety_secrets.py tests/test_contracts.py \
  tests/test_site_check.py tests/test_readme_walkthrough.py tests/test_feature_seam.py \
  tests/test_connect.py tests/test_mcp.py
```

Initial runs exposed obsolete CLI module monkeypatch targets and an incorrect
module name in the new JSON-help subprocess test. These were corrected, not
skipped. The final targeted result above supersedes those diagnostic runs.

Additional offline inspection loaded certifi's CA bundle using
`ssl.create_default_context(cafile=certifi.where())`: 120 CA certificates loaded; the affected emSign ECC Root CA - G3 is absent.
The installed licenses remain MPL-2.0 (certifi) and Apache-2.0 (OpenTelemetry). This does not assert remote TLS acceptance.

## Additional dependency advisories

GitHub reported two open runtime alerts when the review branch was pushed.
The upstream advisories were read before selecting the patched releases:

- [GHSA-6q48-6c7w-9gw2](https://github.com/advisories/GHSA-6q48-6c7w-9gw2):
  certifi trust bundle, critical; patched at 2026.10.18. The advisory recommends
  2026.10.19 to restore unaffected emSign roots while excluding the affected root.
- [GHSA-mf5v-w3w3-f6cg](https://github.com/advisories/GHSA-mf5v-w3w3-f6cg):
  OpenTelemetry traceparent parsing denial of service, medium; patched at 1.45.2.

Commands: `uv lock --upgrade-package opentelemetry-api==1.45.2` and
`uv lock --upgrade-package certifi==2026.10.19`, followed by the locked sync above.
Only these two existing packages changed; registry URLs/hashes remain in uv.lock.
An offline propagator check accepts a normal traceparent and rejects a value over
512 characters. The expanded targeted run includes tests/test_mcp.py, and the
installed-wheel smoke was rerun with the final dependencies. No vulnerable-input
load test or live network/CA test was performed. GitHub alert closure is verified
after merge rather than manually dismissing the alerts.

## Blocked PR evidence

[PR #36 review](https://github.com/TED-H-com/metamuse-cli/pull/36#issuecomment-8177761978):
the same synthetic mode-0644 TOML file returns E_INPUT_INVALID without pytest,
but is accepted once pytest is imported. The check explicitly branches on the
test runner and a test-name substring. The blanket `..` input ban also needs a
specified compatibility boundary; lstat then open is not descriptor-bound.
The injection test globally replaces a sandbox helper without restoring it.

[PR #41 review](https://github.com/TED-H-com/metamuse-cli/pull/41#issuecomment-8177762462):
run the reviewed canonical_json function from each Git revision with synthetic
Python inputs. `{'nested': DictSubclass({1: 'value'})}` raises ValueError on main,
but the PR returns JSON with the integer key coerced to a string. A list containing
itself raises RecursionError on main; the PR exceeds a one-second diagnostic
signal deadline. These are functional correctness checks of JSON validation.
The core owner should coordinate any corrected models implementation and require
regression coverage before reconsidering the PR.

## Migration, notices, limitations, core requests

No database migration, contract-version change, package release, deployment or
LIVE acceptance. Generated descriptions are additive metadata only. The certifi
CA set changes as supplied by the upstream distribution; TLS verification remains
enabled. Existing environments should run `uv sync --locked` after updating.

THIRD_PARTY_NOTICES records certifi 2026.10.19 in both dependency tables and
opentelemetry-api 1.45.2, preserving MPL-2.0/Apache-2.0 and normal installed-dependency
provenance from uv.lock. No other license or adopted-source change.

Local validation is the targeted set and installed wheel smoke, not the full
browser/media/privacy suite. Full required GitHub CI is tracked by the integration
PR. The design validator explicitly skips private-string denylist inspection when
METAMUSE_PRIVATE_DENYLIST is unset; no private repository was accessed.

Core change requests: none for this integration. #41 remains blocked pending a
core-owner-coordinated revision; no validation/store/jobs change is adopted here.
