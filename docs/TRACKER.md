# Programme tracker

Updated 27 December 2026.

| Phase | Status | Next gate |
| --- | --- | --- |
| 0 Discovery | Accepted | |
| 1 Build architecture | Complete locally; first run on GitHub outstanding | Owner review; push access |
| 2 Filtering profiles | Candidates build; not validated | Approval to start |
| 3 Quality assurance | Started early: AdGuard Home and fixtures | Phase 2 |
| 4 Publication | Migration text drafted | Owner approval |

## Phase 1

| Item | Status | Evidence |
| --- | --- | --- |
| Source manifest and licence register | Done | `config/sources.json`, `docs/LICENCES.md` |
| Fetch, source checks, last known good | Done | `tests/test_pipeline.py` |
| Deterministic build | Done | Byte-identical rebuild test |
| Exception handling | Done | `rules/exceptions-denied.txt` |
| Release gates and regression limits | Done | `pipeline/validate.py` |
| UK and device fixtures | Done | `tests/fixtures/` |
| AdGuard Home compatibility | Done | `tests/agh_compat.py` |
| Statistics and health report | Done | `build-stats.json`, `summary.md` |
| Workflows | Written and linted; never run on GitHub | `.github/workflows/v2-*.yml` |
| Rollback | Tested in a scratch repository | `docs/ROLLBACK.md` |
| V1 hotfix | Ready for review | Branch `hotfix/v1-restore-exceptions` |
| Server investigation | Commands ready; needs the owner | `docs/SERVER-HANDOVER.md` |

## Open issues

| No. | Issue | Owner | Phase |
| --- | --- | --- | --- |
| 1 | Push access for the development branches | Project owner | 1 |
| 2 | Server may run a script that is not in the repository | Project owner | 1 |
| 3 | Ultimate blocks `graph.facebook.com`, which breaks some Facebook sign-ins | V2 | 2 |
| 4 | 14 upstream exceptions override HaGeZi Multi and need review | V2 | 2 |
| 5 | Public addresses for add-on lists are not decided | Project owner | 2 |
| 6 | Dating is only blockable together with adult content and gambling, through Family | Project owner | 2 |
| 7 | App and device behaviour is untested beyond DNS | V2 | 3 |
