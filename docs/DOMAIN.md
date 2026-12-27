# dns.miller.host

**Live. The website is a public preview; no list is available and every copy button is off.**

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
| Pages in the repository | On, from the `landing` branch |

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

## Now: the public preview (steps done)

The `landing` branch holds the built website: the dashboard, its error page, fonts and `status.json`. It shares no history with
`main` or V2, and has no lists, checksums or workflows. Planned addresses are shown as non-clickable text; the copy controls are disabled. Figures are marked as validation results.

To update it: `python -m pipeline site --preview --out site_preview`, then `python tests/preview_check.py site_preview`, then copy
the files into `landing`, keeping its `CNAME`. Run the check again on the branch before pushing.

 Every `/filters/` address returns 404, which AdGuard Home ignores safely.

1. **Settings, Pages, Source:** choose **Deploy from a branch**. Do not choose GitHub Actions yet.
2. **Branch:** `landing`, folder `/ (root)`, then **Save**. Wait for the first deployment to finish.
3. **Custom domain:** `dns.miller.host`, then **Save**. Wait for the DNS check to pass. GitHub may commit a `CNAME` file to `landing`.
4. **Enforce HTTPS:** tick it when it becomes available, which can take up to 24 hours.
5. **Settings, Environments, `github-pages`:** confirm that only `landing` may deploy.

Do not add `MILLERDNS_PAGES_ENABLED` or `V2_PUBLISH_ENABLED`.

**Undo:** in **Settings, Pages**, unpublish the site, then delete the Cloudflare CNAME if the site will stay off.

## At launch stage 3: the full site

The owner approved an accelerated, opt-in public beta on 27 December 2026: after the redesigned V2 site passes CI and `main` is merged with both switches unset, activate Pages alone. The seven clean daily builds and real-device trial remain requirements for stable release and legacy migration; beta monitoring continues. The off-container backup and HTTPS enforcement were confirmed by the owner.

1. **Settings, Environments, `github-pages`:** allow `main` and remove `landing`.
2. **Settings, Pages, Source:** choose **GitHub Actions**. Confirm that the custom domain and **Enforce HTTPS** are still set.
3. **Settings, Secrets and variables, Actions, Variables:** add `MILLERDNS_PAGES_ENABLED` with the value `true`. Then run
   **V2 build and publish**, with **first_migration** left unticked.

The first deployment replaces the preview. To go back to it, set the variable to `false`, allow `landing` in the environment
and choose **Deploy from a branch** again.

This does not touch the original list. That needs a separate switch, `V2_PUBLISH_ENABLED`, at stage 6.

## Check

```bash
dig +short CNAME dns.miller.host                 # milleruk.github.io. (blank means the proxy is on)
dig +short TXT _github-pages-challenge-milleruk.dns.miller.host
curl -sI https://dns.miller.host/ | head -1       # 200
curl -sI https://dns.miller.host/filters/standard.txt | head -1   # 404 until launch, then 200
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
