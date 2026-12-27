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
| 8 | 27 Dec 2026 | OISD is a reference benchmark, not compiled in | Accepted with Phase 1 | 63% of its additions are already in threat intelligence |
| 9 | 27 Dec 2026 | Keep China, Vietnam and Poland as optional regional lists | Accepted with Phase 1 | Only three show value, maintenance and a clear licence |
| 10 | 27 Dec 2026 | Python standard library in place of hostlist-compiler (changes the Phase 0 recommendation) | Owner | It stamps the clock into output, aborts on one bad source, and has no last-known-good support |
| 11 | 27 Dec 2026 | Test with the real AdGuard Home, pinned by version and checksum | Adopted | Strongest compatibility evidence available |
| 12 | 27 Dec 2026 | Deny 15 upstream exceptions that would unblock ad networks | Accepted with Phase 1 | HaGeZi Multi blocks them deliberately |
| 13 | 27 Dec 2026 | Security uses the medium threat list | Proposed | Lower memory; review in Phase 2 |
| 14 | 27 Dec 2026 | Publishing needs a repository variable, an approved environment and a first-migration flag | Adopted | A merge alone cannot change the live list |
| 15 | 27 Dec 2026 | Commit only `blocklist`, only when rules change, at most once a day | Adopted | About 12 MiB a year, measured on nine days of upstream history |
| 16 | 27 Dec 2026 | MillerDNS is the public product name; the repository name and original address stay | Owner | |
| 17 | 27 Dec 2026 | GitHub Pages is the distribution platform; not to be activated yet | Owner | |
| 18 | 27 Dec 2026 | Adult, Gambling and Dating are separate lists; Family is exactly the three combined | Owner | |
| 19 | 27 Dec 2026 | Dating uses ShadowWhisperer (public domain) plus 19 project rules | Proposed | The larger UT1 list was rejected: it includes Eventbrite and a national broadcaster |
| 20 | 27 Dec 2026 | Explicitly sexual dating sites are in both Adult and Dating | Proposed | Someone using only Adult expects them blocked |
| 21 | 27 Dec 2026 | Ultimate allows exactly `graph.facebook.com` and `connect.facebook.net` | Proposed | Facebook sign-in needs both; the second also loads Meta's advertising script, as in Standard and Pro |
| 22 | 27 Dec 2026 | Allow 14 exact fraud-protection hosts on UK bank domains in every list | Proposed | Purpose inferred from hostnames |
| 23 | 27 Dec 2026 | Deny three more upstream exceptions; keep the other 11 | Proposed | Ad servers. The 11 are dashboards, sign-in and video hosts |
| 24 | 27 Dec 2026 | An add-on that fails stays at its last published copy; a Standard failure stops everything | Adopted | Protects users without blocking unrelated updates |
| 25 | 27 Dec 2026 | Pages and the original address have separate switches | Adopted | Add-ons must be live before the original address changes |
| 26 | 27 Dec 2026 | The dashboard hosts its own fonts and loads nothing from third parties except GitHub's build status | Adopted | A privacy product should not leak its visitors |
| 27 | 27 Dec 2026 | `https://dns.miller.host` is the proposed website and `/filters/` the list address | Owner | Confirmed as the official domain; verified on GitHub |
| 28 | 27 Dec 2026 | Facebook exceptions accepted (decision 21) | Owner | |
| 29 | 27 Dec 2026 | Banking exceptions accepted provisionally (decision 22) | Owner | Purpose since verified by DNS; see BANKING.md |
| 30 | 27 Dec 2026 | Trial on the owner's AdGuard Home, filtering only chosen devices | Owner | Filtering stays off globally |
| 31 | 27 Dec 2026 | Main test version is AdGuard Home v1.0.3; also v1.1.0-b.3, v0.107.80 and v0.107.65 | Adopted | Phases 1 and 2 used v0.107.80, which was no longer the current release |
| 32 | 27 Dec 2026 | Cloudflare proxy stays off for `dns.miller.host` | Done by owner | Protects certificate renewal |
| 33 | 27 Dec 2026 | Stop the server job before V2 is merged, not at stage 5 | Done by owner | In rehearsal it stripped all 212 exceptions from V2 and published the result |
| 34 | 27 Dec 2026 | No operating system upgrade in this programme | Owner | The container is handled in the Proxmox hardware replacement |
| 35 | 27 Dec 2026 | V2 merge and list publication remain unauthorised after the server job was retired | Owner | External backup, 24-hour check and private trial come first |
| 36 | 27 Dec 2026 | Publish a coming-soon page at `dns.miller.host` from the isolated `landing` branch | Owner | Activates the domain and HTTPS early; dashboard and lists stay gated |
| 37 | 27 Dec 2026 | The website may be public before the lists. Website launch and filter publication are separate approvals | Owner | The preview build cannot contain list files or addresses, and a test enforces it |
