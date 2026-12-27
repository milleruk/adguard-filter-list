# Decision log

| No. | Date | Decision | Status | Reason |
| --- | --- | --- | --- | --- |
| 1 | 27 Dec 2026 | No history rewrite, merge, publication or production change without owner approval | Owner | Governance |
| 2 | 27 Dec 2026 | Phase 0 accepted; V2 branch and Phase 1 approved | Owner | |
| 3 | 27 Dec 2026 | V1 hotfix is a separate branch, not merged | Owner | |
| 4 | 27 Dec 2026 | V2 Standard will replace the list at the existing URL, after an announcement | Owner | |
| 5 | 27 Dec 2026 | HaGeZi and AdGuard are the core sources | Owner | |
| 6 | 27 Dec 2026 | Regional lists are optional only, and need evidence of value | Owner | |
| 7 | 27 Dec 2026 | Exclude incompatible, non-commercial, missing or unverifiable licences | Owner | |
| 8 | 27 Dec 2026 | OISD is a reference benchmark, not compiled in | Proposed | 63% of its additions are already in threat intelligence |
| 9 | 27 Dec 2026 | Keep China, Vietnam and Poland as optional regional lists | Proposed | Only three show value, maintenance and a clear licence |
| 10 | 27 Dec 2026 | Python standard library in place of hostlist-compiler (changes the Phase 0 recommendation) | Proposed | It stamps the clock into output, aborts on one bad source, and has no last-known-good support |
| 11 | 27 Dec 2026 | Test with the real AdGuard Home, pinned by version and checksum | Adopted | Strongest compatibility evidence available |
| 12 | 27 Dec 2026 | Deny 15 upstream exceptions that would unblock ad networks | Proposed | HaGeZi Multi blocks them deliberately |
| 13 | 27 Dec 2026 | Security uses the medium threat list | Proposed | Lower memory; review in Phase 2 |
| 14 | 27 Dec 2026 | Publishing needs a repository variable, an approved environment and a first-migration flag | Adopted | A merge alone cannot change the live list |
| 15 | 27 Dec 2026 | Commit only `blocklist`, only when rules change, at most once a day | Adopted | About 12 MiB a year, measured on nine days of upstream history |
