# dns.miller.host

**Prepared, not applied. Change nothing until the launch is approved.**

| Address | Content |
| --- | --- |
| `https://dns.miller.host/` | Dashboard |
| `https://dns.miller.host/filters/standard.txt` | One file per list; all 14 are in [PROFILES.md](PROFILES.md) |
| `https://dns.miller.host/filters/SHA256SUMS` | Checksums |
| `https://dns.miller.host/status.json` | Build and source status |
| The original GitHub address | Unchanged. Serves MillerDNS Standard after migration. |

## What is there now (checked 27 December 2026)

- `miller.host` uses Cloudflare DNS.
- `dns.miller.host` already resolves to `78.46.99.212`. So does any made-up name, so a wildcard record `*.miller.host` exists.
- `https://dns.miller.host/` answers "404 page not found", so a web server is there with no site set up under that name.
- There is no CAA record, so nothing stops GitHub from getting a certificate.

**Confirm first:** nothing at home or on that server uses `dns.miller.host`, for example as an encrypted DNS address. GitHub
Pages serves only a website. If you may want a public DNS service later, keep another name for it, such as
`resolver.miller.host`.

## Records to add in Cloudflare

| Order | Type | Name | Content | Proxy | TTL |
| --- | --- | --- | --- | --- | --- |
| 1 | TXT | `_github-pages-challenge-milleruk` | The code GitHub shows you | n/a | Auto |
| 2 | CNAME | `dns` | `milleruk.github.io` | **DNS only** (grey cloud) | Auto |

- A specific `dns` record takes priority over the wildcard, so leave the wildcard alone. Your other names are not affected.
- If a separate `dns` A or AAAA record exists, delete it when you add the CNAME. The two cannot coexist.
- Keep the TXT record permanently. It stops anyone else claiming the domain on GitHub.
- Leave Cloudflare's proxy off. It hides GitHub from the certificate check and can break HTTPS renewal.

## Steps, in order

1. **Verify the domain.** GitHub profile picture, **Settings**, **Pages**, **Add a domain**, `miller.host`. Add record 1, wait,
   then select **Verify**. This also covers `dns.miller.host`.
2. **Set the source.** In the repository: **Settings**, **Pages**, **Source**, **GitHub Actions**.
3. **Set the custom domain** on the same page: `dns.miller.host`, then **Save**. Always do this before adding the CNAME.
4. **Add record 2.**
5. **Deploy.** Set the repository variable `MILLERDNS_PAGES_ENABLED` to `true`, and run the build workflow.
6. **HTTPS.** Tick **Enforce HTTPS** when it becomes available. This can take up to 24 hours. If it has not appeared, remove the
   custom domain, save, then add it again.

No `CNAME` file is needed, because the site is deployed by GitHub Actions.

## Check

```bash
dig +short CNAME dns.miller.host                 # milleruk.github.io.
dig +short TXT _github-pages-challenge-milleruk.miller.host
curl -sI https://dns.miller.host/ | head -1       # 200
curl -s https://dns.miller.host/filters/standard.txt | head -8
curl -sI http://dns.miller.host/ | grep -i location   # https://dns.miller.host/
```

**On your own network,** check AdGuard Home for a DNS rewrite covering `*.miller.host`. It would send your devices to your
server instead of GitHub. If there is one, add a rewrite for `dns.miller.host` that points to itself.

## Undo

Set `MILLERDNS_PAGES_ENABLED` to `false`, delete the CNAME, and remove the custom domain in GitHub. The name then falls back to
the wildcard, as now. Always delete the CNAME when Pages is switched off.

People subscribed to `/filters/` addresses keep their last copy but get no updates. The original address is unaffected.

## Limits

GitHub Pages has a soft limit of 100 GB a month and a 1 GB site size. The site is about 52 MB. Standard plus Shield is about
4.1 MB compressed, so 100 GB covers very roughly 800 homes updating daily.
