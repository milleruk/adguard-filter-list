import unittest

from pipeline import rules


class Parsing(unittest.TestCase):
    def test_wildcard_lines_block_the_domain_itself(self):
        """The V1 OISD defect: '*.example.com' left example.com unblocked."""
        p = rules.parse("*.example.com\n", "wildcard")
        self.assertEqual(p.domains, {"example.com"})
        self.assertEqual(rules.Matcher(p.domains).match("example.com")[0], "block")

    def test_hosts_format(self):
        p = rules.parse("# c\n127.0.0.1 localhost\n0.0.0.0 a.example.com b.example.com # x\nnonsense\n", "hosts")
        self.assertEqual(p.domains, {"a.example.com", "b.example.com"})
        self.assertEqual(p.rejected, {"bad_hosts_line": 1})

    def test_browser_rules_are_rejected(self):
        text = "\n".join(["example.com##.ad", "example.com#@#.ad", "||a.example^$script,third-party",
                          "||example.com/ads/x.js", "example.com#%#//scriptlet('x')", "||ok.example.com^"])
        p = rules.parse(text, "adblock", True, True)
        self.assertEqual((p.domains, p.patterns), ({"ok.example.com"}, set()))
        self.assertEqual(sum(p.rejected.values()), 5)

    def test_dns_modifiers_regex_and_exceptions_survive(self):
        text = "||x.example.com^$dnstype=~CNAME\n/^ads?\\d+\\./$denyallow=good.net\n@@||ok.example.com^|\n"
        p = rules.parse(text, "adblock", True, True)
        self.assertEqual(len(p.patterns), 2)
        self.assertEqual(p.exceptions, {"@@||ok.example.com^|"})

    def test_exceptions_need_an_opt_in(self):
        self.assertFalse(rules.parse("@@||x.example.com^", "adblock").exceptions)

    def test_invalid_and_ip_rules(self):
        p = rules.parse("||1.2.3.4^\n||com^\n||bad..name^\n", "adblock")
        self.assertEqual(p.total, 0)
        self.assertEqual(rules.parse("||1.2.3.4^", "adblock", allow_ips=True).patterns, {"||1.2.3.4^"})

    def test_compress(self):
        self.assertEqual(rules.compress({"a.com", "x.a.com", "y.x.a.com", "ba.com"}), {"a.com", "ba.com"})


class Matching(unittest.TestCase):
    def test_exception_beats_block_unless_important(self):
        m = rules.Matcher({"example.com"}, set(), {"@@||ok.example.com^|"})
        self.assertEqual(m.match("ok.example.com")[0], "allow")
        self.assertEqual(m.match("other.example.com")[0], "block")
        m = rules.Matcher(set(), {"||ok.example.com^$important"}, {"@@||ok.example.com^"})
        self.assertEqual(m.match("ok.example.com")[0], "block")

    def test_exact_exception_does_not_cover_subdomains(self):
        m = rules.Matcher({"example.com"}, set(), {"@@|example.com^|"})
        self.assertEqual(m.match("example.com")[0], "allow")
        self.assertEqual(m.match("ads.example.com")[0], "block")

    def test_similar_names_do_not_match(self):
        self.assertIsNone(rules.Matcher({"example.com"}).match("notexample.com")[0])

    def test_denyallow_dnstype_badfilter(self):
        m = rules.Matcher(set(), {"/^ads\\./$denyallow=good.net", "||t.example.com^$dnstype=TXT",
                                  "||b.example.com^", "||b.example.com^$badfilter"})
        self.assertEqual(m.match("ads.bad.net")[0], "block")
        for host in ("ads.good.net", "t.example.com", "b.example.com"):
            self.assertIsNone(m.match(host)[0], host)


if __name__ == "__main__":
    unittest.main()
