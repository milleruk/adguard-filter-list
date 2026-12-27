# Source evaluation, 27 December 2026

"New" means not already blocked by Standard's sources (AdGuard DNS filter and HaGeZi Multi). "Visited" counts hosts on the
public CrUX list of about one million most-visited sites: a high number suggests more false positives.

## OISD Big: use as a benchmark, not an ingredient

| Measure | Result |
| --- | ---: |
| Domains | 218,744 |
| New against Standard | 113,653 (52%) |
| Of those, already in HaGeZi Threat Intelligence (full) | 71,658 (63%) |
| New against both | 41,995 |
| Also not in HaGeZi Pro | 41,648 |
| Visited hosts it would newly block, beyond threat intelligence | 53 |

- The remainder is mostly not advertising. The largest groups are pages on free hosts such as `web.app`,
  `firebaseapp.com`, `r2.dev`, `pages.dev` and `weebly.com`, which are typical of phishing.
- The 53 visited hosts include likely mistakes, such as `ee.kobotoolbox.org` (survey tool), `optout.aboutads.info` and
  `www.termsfeed.com`.
- It is well maintained and GPL-3.0, so it makes a good independent check. The pipeline reports how much of it Standard
  covers. A sudden fall would show a problem with the core sources.

## Regional lists

| List | Licence | Last change | New | Visited | Decision |
| --- | --- | --- | ---: | ---: | --- |
| anti-AD (China) | MIT | 25 Dec 2026 | 19,925 | 333 | Optional |
| hostsVN (Vietnam) | MIT | 22 Dec 2026 | 2,005 | 109 | Optional |
| KADhosts (Poland) | CC BY-SA 4.0 | 27 Dec 2026 | 21,490 | 48 | Optional; mainly scams |
| YousList (Korea) | CC BY 4.0 | 27 Feb 2026 | 110 | 0 | Excluded: one update in a year, little added |
| Frellwit (Sweden) | GPL-3.0 | 13 Dec 2026 | 36 | 11 | Excluded: little added |
| ABPVN (Vietnam) | GPL-3.0 | 22 Dec 2026 | 2 | 0 | Excluded: nothing meaningful added |
| ABPindo (Indonesia) | GPL-3.0 or CC BY-SA 3.0 | 25 Dec 2026 | 1 | 0 | Excluded: browser rules |
| Unwanted Iranian domains | MIT | 16 Jun 2023 | n/a | n/a | Excluded: not maintained |
| Macedonian Pi-hole list | None found | 20 Apr 2026 | n/a | n/a | Excluded: licence |
| Nordic filters | Dandelicence | 25 Nov 2026 | n/a | n/a | Excluded: GPL compatibility not established |
| Polish Pi-hole filters | CC BY-NC-SA 4.0 | 27 Dec 2026 | n/a | n/a | Excluded: non-commercial |

ABPVN was measured from its repository file, which differs from its Android list.

## Excluded on licence grounds

| Source | Reason |
| --- | --- |
| MVPS Hosts | CC BY-NC-SA 4.0, and re-hosting is barred |
| Polish Pi-hole filters | CC BY-NC-SA 4.0 |
| Dandelion Sprout lists (Nordic, Anti-Malware, Game Console) | Custom licence; compatibility with GPL-3.0 not established |
| Matomo, yhosts, ad-wars, Macedonian list | No licence file found |
| malware-filter (URLhaus, phishing), first-party trackers (frogeye) | Licence text not verified |
| Peter Lowe, Disconnect, Dan Pollock, NoTrack, Firebog | Redistribution terms not verified |

Accepted licences are listed in [LICENCES.md](LICENCES.md). Upstream lists combine many sources themselves; this register
relies on each upstream's own licence statement and does not audit what lies behind it.

## Dating sources (Phase 2)

| List | Licence | Last change | Domains | Decision |
| --- | --- | --- | ---: | --- |
| ShadowWhisperer Dating | Unlicense (public domain) | 16 Dec 2026 | 1,466 | Used |
| UT1 dating category | CC BY-SA 4.0 | 5 Oct 2026 | 10,548 | Rejected: blocks unrelated sites such as Eventbrite and TV Republika, and porn sites |
