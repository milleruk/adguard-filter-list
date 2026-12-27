# Banking exceptions

**Status: provisionally accepted. Purpose verified by DNS on 27 December 2026. Effect on real banking apps not yet tested.**

Fourteen exact hosts are allowed in every list (`rules/allow-banking.txt`). HaGeZi Ultimate blocks 13 of them, and HaGeZi
Multi and Pro block three: `tags.rbs.co.uk`, `bcdn-16c9d93d.bankofscotland.co.uk` and `log.ato.santander.co.uk`.

## Evidence

Each host is an alias for a fraud-detection provider:

| Host | Points to | Provider |
| --- | --- | --- |
| `wup-16c9d93d.lloydsbank.co.uk` | `wup-16c9d93d.eu.v2.we-stats.com` | BioCatch |
| `logs-16c9d93d.lloydsbank.co.uk` | `logs-16c9d93d.eu.v2.we-stats.com` | BioCatch |
| `wup-16c9d93d.halifax-online.co.uk` | `wup-16c9d93d.eu.v2.we-stats.com` | BioCatch |
| `bcdn-16c9d93d.halifax-online.co.uk` | `bcdn-16c9d93d.we-stats.com` | BioCatch |
| `wup-16c9d93d.bankofscotland.co.uk` | `wup-16c9d93d.eu.v2.we-stats.com` | BioCatch |
| `bcdn-16c9d93d.bankofscotland.co.uk` | `bcdn-16c9d93d.we-stats.com` | BioCatch |
| `wup-16c9d93d.mbna.co.uk` | `wup-16c9d93d.eu.v2.we-stats.com` | BioCatch |
| `bcwup.nationwide.co.uk` | `wup-788fdc13.suk.v2.we-stats.com` | BioCatch |
| `cdnbc-wup.firstdirect.com` | `wup-beed83c9.eu.v2.we-stats.com` | BioCatch |
| `cdnbc-logs.hsbc.co.uk` | `log-beed83c9.eu.v2.we-stats.com` | BioCatch |
| `cdn.ato.santander.co.uk` | `bcdn-87e12e85.we-stats.com` | BioCatch |
| `events.ato.santander.co.uk` | `wup-87e12e85.suk.v2.we-stats.com` | BioCatch |
| `log.ato.santander.co.uk` | `log-87e12e85.suk.v2.we-stats.com` | BioCatch |
| `tags.rbs.co.uk` | `h-rbs-bank.online-metrix.net` | ThreatMetrix (LexisNexis) |

- **BioCatch** sells behavioural fraud detection to banks. `we-stats.com` is linked to it by a third-party directory
  (runsonwhat.com) and by the banks' own shared identifiers, not by a BioCatch page.
- **ThreatMetrix** is a LexisNexis fraud-prevention product. Netify lists `h-rbs-bank.online-metrix.net` under LexisNexis Risk.
- AdGuard Home also checks where an alias points. Tested with these aliases, the exceptions work in Standard, Pro and
  Ultimate, although Ultimate blocks `online-metrix.net` itself.

## The trade-off

These services record how a customer types, taps and moves the mouse during a banking session. That is tracking, but it
protects the customer's own account. Blocking it may weaken fraud checks or cause extra ones. The exceptions cover only the
banks' own names, not the providers' domains.

## Still to verify

- [ ] Sign in to each available bank with Ultimate, in the app and the website
- [ ] Compare with the exceptions removed. If nothing changes, reconsider them.
- [ ] Repeat the alias check every six months. Next: June 2027. Remove any host that no longer points to a fraud provider.
