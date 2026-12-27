# Programme tracker

Updated 27 December 2026.

| Phase | Status | Next gate |
| --- | --- | --- |
| 0 Discovery | Accepted | |
| 1 Build architecture | Accepted | |
| 2 Filtering profiles | Complete, awaiting review | Owner acceptance |
| 3 Quality assurance | Ready to start | Approval; real devices |
| 4 Publication | Dashboard and migration text built, switched off | Owner approval |

## Phase 2

| Item | Status | Evidence |
| --- | --- | --- |
| Branches pushed and verified | Done | Commits matched `fcf614b` and `c7663fa` |
| CI for both branches | Done | `V2 checks` workflow, jobs `checks` and `hotfix` |
| Facebook sign-in in Ultimate | Fixed | `rules/allow-ultimate.txt`, `facebook-signin.txt` fixture |
| Adult, Gambling and Dating split; Family combined | Done | `config/profiles.json`, category fixtures |
| One address per list | Done, not live | `docs/PROFILES.md`; tested by subscription over HTTP |
| Inheritance, conflicts and combinations | Done | `tests/agh_compat.py` |
| MillerDNS branding | Done | List titles, dashboard, docs |
| Dashboard | Done, not live | `site/`, `tests/dashboard_check.py` |

## Open issues

| No. | Issue | Owner | Phase |
| --- | --- | --- | --- |
| 2 | Server may run a script that is not in the repository | Project owner | 1 |
| 7 | App and device behaviour is untested beyond DNS | V2 and project owner | 3 |
| 8 | Bank fraud-protection hosts are identified by name only | V2 | 3 |
| 9 | `v2-build.yml` cannot run until it is on `main` | V2 | 4 |
| 10 | Pages, the `production` environment and the two switches need setting up | Project owner | 4 |

Closed: 1 (push access), 3 (Ultimate and Facebook), 4 (upstream exceptions), 5 (list addresses), 6 (dating bundled with adult).
