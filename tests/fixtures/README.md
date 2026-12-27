# Regression fixtures

| Folder | Applied to | Meaning |
| --- | --- | --- |
| `allow/essential` | every profile except regional exemptions in `profiles.json` | must never be blocked |
| `allow/policy` | Standard, Pro, Ultimate | dating, VPN, Tor and shorteners; blocked only by add-ons |
| `allow/comfort` | Standard | services stricter tiers may block |
| `block` | as listed in `profiles.json` | must be blocked |

Hosts considered and left out on purpose, because blocking them is correct or a tier choice:

- `androidtvchannels-pa.googleapis.com`: Android TV home-screen recommendations and promoted rows
- `bdcore-apr-lb.bda.ndmdhs.com`: Sony TV analytics
- `js.hs-scripts.com`: HubSpot tracking loader (some HubSpot chat widgets stop working)
- `sb.scorecardresearch.com`: blocked by Pro and Ultimate, not by Standard

A fixture shows that a hostname resolves. It does not show that an app works end to end.
