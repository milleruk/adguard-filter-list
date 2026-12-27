"""Parse upstream lists into DNS-level rules, and match hostnames against them."""
import ipaddress
import re
from dataclasses import dataclass, field

HOST = re.compile(r"^(?=.{1,253}$)(?:[a-z0-9_](?:[a-z0-9_-]{0,61}[a-z0-9_])?\.)+[a-z0-9-]{2,63}$")
PLAIN_BLOCK = re.compile(r"^\|\|([^\^|*/$]+)\^\|?$")
COSMETIC = re.compile(r"#@?[?$%]?#|\$\$|\$@\$")
PATTERN_CHARS = re.compile(r"^[a-z0-9_.*|^:/-]+$")
# Modifiers AdGuard Home understands in DNS filtering.
DNS_MODIFIERS = {"important", "badfilter", "denyallow", "dnstype", "client", "ctag", "dnsrewrite"}
HOSTS_ADDR = {"0.0.0.0", "127.0.0.1", "::", "::1"}
HOSTS_SELF = {"localhost", "localhost.localdomain", "local", "broadcasthost", "ip6-localhost",
              "ip6-loopback", "ip6-localnet", "ip6-mcastprefix", "ip6-allnodes", "ip6-allrouters",
              "ip6-allhosts", "0.0.0.0"}


@dataclass
class Parsed:
    domains: set = field(default_factory=set)      # ||domain^
    patterns: set = field(default_factory=set)     # wildcards, regex, rules with modifiers, IPs
    exceptions: set = field(default_factory=set)   # @@...
    rejected: dict = field(default_factory=dict)   # reason -> count
    declined: set = field(default_factory=set)     # valid exceptions from a source that may not supply them
    lines: int = 0

    @property
    def total(self):
        return len(self.domains) + len(self.patterns) + len(self.exceptions)

    def reject(self, reason):
        self.rejected[reason] = self.rejected.get(reason, 0) + 1


def is_ip(text):
    try:
        ipaddress.ip_address(text)
        return True
    except ValueError:
        return False


def valid_domain(name):
    return bool(HOST.match(name)) and not is_ip(name)


def split_modifiers(rule):
    """Return (pattern, [modifiers]). A regex may contain '$', so split after its closing slash."""
    if rule.startswith("/") and rule.rfind("/") > 0:
        end = rule.rfind("/")
        dollar = rule.find("$", end)
    else:
        dollar = rule.rfind("$")
    if dollar < 0:
        return rule, []
    return rule[:dollar], [m.strip() for m in rule[dollar + 1:].split(",") if m.strip()]


def check_pattern(rule):
    """Return a rejection reason, or None if the rule is usable for DNS filtering."""
    pattern, mods = split_modifiers(rule)
    for mod in mods:
        if mod.lstrip("~").split("=", 1)[0] not in DNS_MODIFIERS:
            return "browser_modifier"
    if pattern.startswith("/") and pattern.endswith("/") and len(pattern) > 2:
        try:
            re.compile(pattern[1:-1])
        except re.error:
            return "bad_regex"
        return None
    if not PATTERN_CHARS.match(pattern):
        return "not_dns_syntax"
    body = pattern[3:] if pattern.startswith("://") else pattern
    if "/" in body or ":" in body:
        return "url_path"
    if len(re.sub(r"[^a-z0-9]", "", body)) < 3:
        return "too_broad"
    return None


def parse(text, fmt, allow_patterns=False, allow_exceptions=False, allow_ips=False):
    out = Parsed()
    for raw in text.splitlines():
        line = raw.strip().lstrip("\ufeff")
        if not line or line[0] in "![" or (line[0] == "#" and not line.startswith("##")):
            continue
        out.lines += 1
        if fmt == "hosts":
            parts = line.split("#", 1)[0].lower().split()
            if len(parts) < 2 or parts[0] not in HOSTS_ADDR:
                out.reject("bad_hosts_line")
                continue
            for name in parts[1:]:
                if name in HOSTS_SELF:
                    continue
                if valid_domain(name):
                    out.domains.add(name)
                else:
                    out.reject("invalid_domain")
            continue
        if fmt in ("domains", "wildcard"):
            # "*.example.com" means the domain and its subdomains; AdGuard Home would read the
            # raw line as subdomains only, so it is converted here.
            name = line.split("#", 1)[0].strip().lower()
            name = name[2:] if name.startswith("*.") else name
            if valid_domain(name):
                out.domains.add(name)
            else:
                out.reject("invalid_domain")
            continue
        if COSMETIC.search(line):
            out.reject("cosmetic")
            continue
        exception = line.startswith("@@")
        rule = line[2:] if exception else line
        rule = rule if rule.startswith("/") else rule.lower()
        plain = PLAIN_BLOCK.match(rule)
        if plain and not exception:
            name = plain.group(1)
            if valid_domain(name):
                out.domains.add(name)
            elif is_ip(name):
                out.patterns.add(f"||{name}^") if allow_ips else out.reject("ip_rule")
            else:
                out.reject("invalid_domain")
            continue
        reason = check_pattern(rule)
        if reason:
            out.reject(reason)
        elif exception:
            if allow_exceptions:
                out.exceptions.add("@@" + rule)
            else:
                out.declined.add("@@" + rule)
                out.reject("exception_not_accepted")
        elif allow_patterns:
            out.patterns.add(rule)
        else:
            out.reject("pattern_not_accepted")
    return out


def parents(name, include_self=True):
    labels = name.split(".")
    for i in range(0 if include_self else 1, len(labels) - 1):
        yield ".".join(labels[i:])


def compress(domains):
    """Drop domains already covered by a blocked parent."""
    return {d for d in domains if not any(p in domains for p in parents(d, include_self=False))}


def exception_host(rule):
    """Literal hostname of an exception, or None if it uses wildcards or regex."""
    pattern, _ = split_modifiers(rule[2:])
    name = pattern.strip("|").rstrip("^").strip("|")
    name = name[:-1] if name.endswith("^") else name
    return name if valid_domain(name) else None


class Matcher:
    """Approximates AdGuard Home's decision for an A query. The real binary is the final check."""

    def __init__(self, domains=(), patterns=(), exceptions=()):
        self.domains = set(domains)
        bad = {p.replace("$badfilter", "") for p in patterns if "badfilter" in p}
        self.block = [c for c in map(self._compile, sorted(patterns)) if c and c[0] not in bad]
        self.allow = [c for c in (self._compile(e[2:]) for e in sorted(exceptions)) if c]

    @staticmethod
    def _compile(rule):
        pattern, mods = split_modifiers(rule)
        opts = {m.split("=", 1)[0]: (m.split("=", 1) + [""])[1] for m in mods}
        if "badfilter" in opts or "client" in opts or "ctag" in opts or "dnsrewrite" in opts:
            return None
        if "dnstype" in opts:
            types = opts["dnstype"].lower().split("|")
            negated = [t[1:] for t in types if t.startswith("~")]
            if ("a" in negated) or (not negated and "a" not in types):
                return None
        if pattern.startswith("/") and pattern.endswith("/"):
            rx = pattern[1:-1]
        else:
            p = pattern[3:] if pattern.startswith("://") else pattern
            head = "^" if pattern.startswith("://") else ""
            if p.startswith("||"):
                head, p = r"^(?:[a-z0-9_-]+\.)*", p[2:]
            elif p.startswith("|"):
                head, p = "^", p[1:]
            tail = ""
            if p.endswith("|"):
                tail, p = "$", p[:-1]
            rx = head + "".join({"*": ".*", "^": "$"}.get(c, re.escape(c)) for c in p) + tail
        deny = [d for d in opts.get("denyallow", "").split("|") if d]
        return rule, re.compile(rx, re.I), deny, "important" in opts

    @staticmethod
    def _hit(entries, host):
        found = None
        for rule, rx, deny, important in entries:
            if rx.search(host) and not any(host == d or host.endswith("." + d) for d in deny):
                if important:
                    return rule, True
                found = found or (rule, False)
        return found

    def match(self, host):
        """Return ('block'|'allow'|None, rule)."""
        block = self._hit(self.block, host)
        if not (block and block[1]):
            literal = next((p for p in parents(host) if p in self.domains), None)
            if literal:
                block = (f"||{literal}^", False)
        allow = self._hit(self.allow, host)
        if allow and not (block and block[1] and not allow[1]):
            return "allow", "@@" + allow[0]
        return ("block", block[0]) if block else (None, None)
