# MillerDNS

Free block lists for [AdGuard Home](https://github.com/AdguardTeam/AdGuardHome), rebuilt and tested every day.

> **In development.** This README belongs to the V2 branch. The addresses below are not live yet.

**Choose your lists and copy the links at [dns.miller.host](https://dns.miller.host).**

| List | Blocks | Address |
| --- | --- | --- |
| **Standard** | Ads, tracking and telemetry. Start here. | `https://dns.miller.host/filters/standard.txt` |
| **Pro** | The same, with stronger tracking protection | `https://dns.miller.host/filters/pro.txt` |
| **Ultimate** | Aggressive; expect some breakage | `https://dns.miller.host/filters/ultimate.txt` |
| Shield | Malware, phishing and scams | `https://dns.miller.host/filters/shield.txt` |
| Family | Adult, gambling and dating | `https://dns.miller.host/filters/family.txt` |
| Adult | Adult sites | `https://dns.miller.host/filters/adult.txt` |
| Gambling | Betting, casinos and lotteries | `https://dns.miller.host/filters/gambling.txt` |
| Dating | Dating sites and apps | `https://dns.miller.host/filters/dating.txt` |
| IoT | Trackers in TVs, phones and speakers | `https://dns.miller.host/filters/iot.txt` |
| Bypass | VPNs, proxies, Tor, encrypted DNS | `https://dns.miller.host/filters/bypass.txt` |
| Regional | Chinese, Vietnamese and Polish lists | `https://dns.miller.host/filters/regional.txt` |

Use **one** main list (Standard, Pro or Ultimate) and any extras. Most homes need Standard and Shield.

## Install

1. In AdGuard Home open **Filters**, **Blocklists** (**DNS blocklists** before version 1.0).
2. Select **Add blocklist**, then **Add manually** (or **Add a custom list**).
3. Paste an address and save.

## Something stopped working?

Find the blocked name in the AdGuard Home query log and select **Unblock**. If that fixes it, please
[report it](https://github.com/milleruk/adguard-filter-list/issues/new?template=wrongly-blocked.yml). Reports are public, so
send only the blocked name.

## Using the original address?

It keeps working and will serve MillerDNS Standard, which blocks less than the old list did. See [what changes](docs/MIGRATION.md).

## More

[Lists in detail](docs/PROFILES.md) · [How it is built](docs/ARCHITECTURE.md) · [Sources and licences](docs/LICENCES.md) ·
[Decisions](docs/DECISIONS.md) · [Progress](docs/TRACKER.md)

Published under [GPL-3.0](LICENSE). MillerDNS is independent and is not affiliated with AdGuard.
