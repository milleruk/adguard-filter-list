# Ultimate beta hotfix (28 December 2026)

## Evidence

Published Ultimate version `2026.12.28-33568f6f` (04:30:33 UTC):
420,728 rules, 214 exceptions (including the project banking and Facebook
exceptions). A phone using Ultimate + Shield reported 16% weighted
protection and 18% raw block rate on Super Adblock Test at 08:22; an
earlier run returned 14% weighted (72 of 482 probes blocked). AdGuard
Home's query log independently identified the Ultimate allowlist as the
reason `pagead.l.doubleclick.net` was allowed.

The published list contains both `||doubleclick.net^` and
`@@||pagead.l.doubleclick.net^|`. The upstream exception wins.
Screening all 214 published exceptions found 108 with an underlying
plain domain block (including intentional compatibility exceptions).
The other 106 have no matching plain domain block for the literal host
or are non-literal patterns; this does not exclude a pattern block.

## Proposed disposition

Remove only the 35 exact upstream exceptions documented in
`rules/exceptions-denied-ultimate.txt`. Each has a matching plain
block in the observed Ultimate file. Their purpose is assessed from
the named service/endpoint, the existing upstream block, and the beta
report; not from end-to-end application tests. The 35 explicit
regression hosts in `tests/fixtures/block/ultimate-beta.txt` are tested
by the existing validator and real AdGuard Home CI (including Ultimate
plus Shield). Do not add a broad `$important` rule or strip all exceptions.

| Audit disposition | Count |
| --- | ---: |
| Remove: identified ads, attribution, telemetry and affiliate endpoints, Ultimate only | 35 |
| Retain/defer: matching plain block but compatibility purpose or uncertainty | 73 |
| Retain/defer: no demonstrated plain block conflict or non-literal pattern | 106 |
| Total | 214 |

Retain the approved 14 banking exceptions and two Facebook sign-in
exceptions. Other retained/deferred exceptions include financial sites
(e.g. CIBC, Capital One, Consorsbank), consent and CAPTCHA endpoints,
notification/commerce/email unsubscribe links, legitimate dashboards
(e.g. Crazy Egg, Statcounter, Tealium), identity, messaging, media,
retail and support services, and unclear/mixed-use tracking endpoints.
Retention is conservative, not a finding that these are all essential.
Do not remove remaining exceptions simply to improve a test score.

Stricter behaviour is opt-in to Ultimate: sponsored search and affiliate
links, referral/deep links, error reporting, or video playback depending
on an ad-insertion host may stop working. Standard, Pro and all add-ons
are unchanged by this patch. Users should select only one main tier;
another tier's allowlists can override Ultimate's blocks.

## Before/after snapshot comparison

A read-only hostname-rule simulation using the published Ultimate file
(including plain and pattern rules, normal exception precedence for A
queries) gave:

- Reviewed beta regression hosts: 0/35 blocked before; 35/35 after
  excluding the proposed exact exceptions.
- Independent historical [d3ward Toolz host benchmark](https://github.com/d3ward/toolz/blob/master/src/data/adblock_data.json):
  131/131 blocked before and after (ads 20/20, analytics 30/30, error
  trackers 6/6, social 20/20, mix 20/20, OEM 35/35).

The d3ward project is archived, with a CC BY-NC-SA licence. Its probes
were used only for an ad hoc external comparison and are not imported
into this repository or compiled into any list. The result is a static
DNS decision estimate, not a browser score, live DNS result, or evidence
of coverage for Super Adblock Test's current probes.

[Super Adblock Test methodology](https://superadblocktest.com/guides/dns-adblock-test/)
explains that the browser result measures combined reachability and
does not attribute blocks to a DNS resolver; shared first-party video
and path-specific advertising cannot safely be blocked by hostname
alone. No score improvement is promised. We need a controlled retest,
including the same browser, Tailscale path, enabled lists and query-log
evidence for the previously missed probes.

## Release gate

The new must-block fixture prevents an altered upstream exception or
disappearing block from silently regressing these hosts. Keep existing
min-exception and rule-count safeguards. Local unit/failure-injection
tests and manifest validation pass; full live-source build, deterministic
rebuild, real AdGuard Home tests and browser checks must pass in GitHub
CI before merge approval. Keep V1 and the published lists unchanged
until explicit approval. After publication, refresh Ultimate and check
the current list version; test the target hostname in the query log
(should be blocked by Ultimate), then repeat the phone benchmark and
normal banking/sign-in/streaming use. Review remaining reachable
dedicated ad/tracker hosts individually; do not indiscriminately block
shared domains.
