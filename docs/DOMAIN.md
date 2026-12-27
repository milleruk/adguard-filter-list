# dns.miller.host

**DNS is ready. Pages is prepared but not activated.**

| Address | Content |
| --- | --- |
| `https://dns.miller.host/` | Dashboard |
| `https://dns.miller.host/filters/standard.txt` | One file per list; all 14 are in [PROFILES.md](PROFILES.md) |
| `https://dns.miller.host/filters/SHA256SUMS` | Checksums |
| `https://dns.miller.host/status.json` | Build and source status |
| The original GitHub address | Unchanged. Serves MillerDNS Standard after migration. |

## State on 27 December 2026

| Item | State |
| --- | --- |
| Domain verified on GitHub | Done by the owner. TXT `_github-pages-challenge-milleruk.dns.miller.host` is public. |
| `dns.miller.host` record | CNAME to `milleruk.github.io`, which resolves to GitHub's four IPv4 addresses. No IPv6 (AAAA) answer. |
| Cloudflare proxy | Off (DNS only). Changed by the owner and rechecked in public DNS. |
| CAA record | None, so nothing stops GitHub from getting a certificate |
| Pages in the repository | Not enabled |

The verification covers `dns.miller.host`, not the whole of `miller.host`. That is enough, and stops anyone else claiming this
name on GitHub Pages.

GitHub Pages serves only a website. If you may want a public DNS service later, keep another name for it, such as
`resolver.miller.host`.

## Cloudflare records

| Type | Name | Content | Proxy | TTL | Action |
| --- | --- | --- | --- | --- | --- |
| TXT | `_github-pages-challenge-milleruk.dns` | The code from GitHub | n/a | Auto | Keep permanently |
| CNAME | `dns` | `milleruk.github.io` | **DNS only** (grey cloud) | Auto | Done. Keep the proxy off. |

Leave the `*.miller.host` wildcard alone. The specific `dns` record takes priority over it.

**Why the proxy must be off:** GitHub gets its certificate by checking that the name leads to GitHub. The proxy hides that, so
the first certificate and later renewals can fail. The proxy also adds a second cache, which could serve old lists.

## Activation, in order

Do steps 2 to 6 only after launch stage 3 is approved.

1. **Cloudflare:** set the `dns` record to **DNS only**. Done.
2. **Repository, Settings, Pages, Source:** choose **GitHub Actions**.
3. **Same page, Custom domain:** `dns.miller.host`, then **Save**. Wait for the DNS check to pass.
4. **Settings, Environments, `github-pages`:** allow deployments from `main` only.
5. **Settings, Secrets and variables, Actions, Variables:** add `MILLERDNS_PAGES_ENABLED` with the value `true`. Then run
   **V2 build and publish** from the Actions tab, with **first_migration** left unticked.
6. **Settings, Pages:** tick **Enforce HTTPS** when it becomes available. This can take up to 24 hours. If it has not appeared,
   remove the custom domain, save, then add it again.

The workflow must be on `main` before step 5. No `CNAME` file is needed, because GitHub Actions deploys the site. The preview
banner disappears by itself when the variable is on.

This does not touch the original list. That needs a separate switch, `V2_PUBLISH_ENABLED`, at stage 6.

## Check

```bash
dig +short CNAME dns.miller.host                 # milleruk.github.io. (blank means the proxy is on)
dig +short TXT _github-pages-challenge-milleruk.dns.miller.host
curl -sI https://dns.miller.host/ | head -1       # 200
curl -s https://dns.miller.host/filters/standard.txt | head -8
curl -sI http://dns.miller.host/ | grep -i location   # https://dns.miller.host/
```

**On your own network,** check AdGuard Home for a DNS rewrite covering `*.miller.host`. It would send your devices to your
server instead of GitHub. If there is one, add a rewrite for `dns.miller.host` that points to itself.

## Undo

Set `MILLERDNS_PAGES_ENABLED` to `false`, delete the CNAME, and remove the custom domain in GitHub. The name then falls back to
the wildcard. Always delete the CNAME when Pages is switched off.

People subscribed to `/filters/` addresses keep their last copy but get no updates. The original address is unaffected.

## Limits

GitHub Pages has a soft limit of 100 GB a month and a 1 GB site size. The site is about 52 MB. Standard plus Shield is about
4.1 MB compressed, so 100 GB covers very roughly 800 homes updating daily.
