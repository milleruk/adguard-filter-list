# Moving from V1 to MillerDNS Standard

**Draft. Do not post until the owner has approved a migration date.**

## Announcement

> **This list is becoming MillerDNS on [DATE]**
>
> The list at this address has not been rebuilt since December 2024. On [DATE] it will be replaced by a maintained list
> that updates daily. You do not need to change the address in AdGuard Home.
>
> **The new list blocks advertising, tracking and telemetry only.** The old one also blocked dating sites, VPNs, Tor,
> encrypted DNS, web proxies and some adult and gambling sites, without saying so. Those will start working again.
>
> **If you rely on that blocking, act before [DATE].** Add MillerDNS Family, Adult,
> Gambling, Dating or Bypass, whichever you need, from https://dns.miller.host. The old list never blocked adult or gambling sites
> reliably, so please don't treat it as a parental control.
>
> Sites and apps that were blocked by mistake should also start working, including Google Translate, Apple software
> updates and some banking and parcel-tracking pages.
>
> To keep the old behaviour for now, use the frozen V1 list: [V1 URL]. It will not be updated.

## What changes

| Category | V1 | V2 Standard | To block it in V2 |
| --- | --- | --- | --- |
| Advertising, tracking, telemetry | Blocked, December 2024 data | Blocked, updated daily | Included |
| Dating (Tinder, Match, Bumble, Hinge) | Blocked | Allowed | MillerDNS Dating, or Family |
| VPNs, Tor, encrypted DNS, iCloud Private Relay | Blocked | Allowed | MillerDNS Bypass |
| Web proxies | Many blocked | Allowed | MillerDNS Bypass |
| Adult sites | Some blocked | Allowed, except advertising domains | MillerDNS Adult, or Family |
| Gambling (for example bet365) | Some blocked | Allowed | MillerDNS Gambling, or Family |
| Torrent sites such as The Pirate Bay | Some blocked | Allowed | Custom rules |
| Link shorteners, dynamic DNS | Amazon and Geniuslink short links, DuckDNS blocked | Allowed | Custom rules |
| Malware and phishing | December 2024 data | Limited | MillerDNS Shield |
| Cookie-consent platforms, some support chat | Blocked | Mostly allowed | Pro or custom rules |

### Scale

Among about one million most-visited web hosts (the public CrUX list):

- V1 blocks about 4,300 and V2 Standard about 1,900.
- About 3,260 stop being blocked. At least 660 are covered by Family and 220 by Bypass.
- About 840 become newly blocked, mostly current advertising domains.

### Security

MillerDNS Standard is not a malware list. Someone moving from V1 should add Shield too: V1 blocks about 9% of today's
medium threat list and V2 Standard about 11%.

## Before the switch

- [ ] Owner approves the date and this text
- [ ] Add-on lists have published URLs, so people who need them can add them first
- [ ] Frozen V1 is available at its own URL (tag `v1-final`)
- [ ] Announcement pinned in the README and as a GitHub issue for at least 14 days
- [ ] Server handover complete ([SERVER-HANDOVER.md](SERVER-HANDOVER.md))
- [ ] Rollback rehearsed ([ROLLBACK.md](ROLLBACK.md))
