# MillerDNS lists

Each list has its own address: `https://dns.miller.host/filters/<id>.txt`. **Not live yet.**

| List | id | Use |
| --- | --- | --- |
| Standard | `standard` | Main list for most homes. Will also be served at the original address. |
| Pro | `pro` | Main list with stronger tracking protection |
| Ultimate | `ultimate` | Main list for experienced users |
| Shield | `shield` | Malware, phishing and scams |
| Family | `family` | Adult, Gambling and Dating combined |
| Adult | `adult` | Adult sites |
| Gambling | `gambling` | Betting, casino and lottery sites |
| Dating | `dating` | Dating sites and apps |
| IoT | `iot` | Trackers built into TVs, phones, speakers and other devices |
| Bypass | `bypass` | VPNs, proxies, Tor, encrypted DNS, iCloud Private Relay |
| Regional | `regional` | China, Vietnam and Poland combined |
| Regional: China, Vietnam, Poland | `regional-china`, `regional-vietnam`, `regional-poland` | One country each |

## Rules between lists

- Use one main list. Pro blocks 99.99% of what Standard blocks, and Ultimate 99.99% of what Pro blocks, so stacking them
  adds almost nothing.
- Add-ons contain no exceptions. A build fails if a main list's exception would unblock something in Shield.
- Family and Regional are exactly the sum of their parts.
- An add-on that fails its checks stays at its last published version. If Standard fails, nothing is published.

## Known limits

- **Ultimate** blocks some Facebook app hosts (`b-graph`, `web.facebook.com`), Instagram's `graph` host, Stripe error
  reporting and IP lookup services. Facebook sign-in is allowed.
  Reviewed ad/attribution and affiliate exceptions are suppressed in Ultimate; sponsored search,
  referral/deep links and some ad-supported video playback may fail. See [the beta hotfix](ULTIMATE-BETA-HOTFIX.md).
- **Regional** is broad: some hosts it blocks are ordinary analytics and link services. The main lists' exceptions still win.
- **Adult** still includes some dating sites that its source classes as adult and the dating list does not know.
- **Bypass** cannot stop a VPN that connects by IP address.
