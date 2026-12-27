"use strict";
(() => {
  const $ = (s) => document.querySelector(s);
  const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };
  const num = (n) => n.toLocaleString("en-GB");
  const size = (b) => b < 1048576 ? `${Math.max(1, Math.round(b / 1024))} KB` : `${(b / 1048576).toFixed(1)} MB`;
  const day = (t) => t ? new Date(t).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "Not stated";
  const ago = (t) => {
    const h = Math.floor((Date.now() - new Date(t)) / 36e5);
    return h < 1 ? "less than an hour ago" : h < 48 ? `${h} hour${h === 1 ? "" : "s"} ago` : `${Math.floor(h / 24)} days ago`;
  };
  const short = (p) => p.name.replace("MillerDNS ", "");
  // "Maker: Amazon", "Maker: Apple" reads better as "Maker: Amazon, Apple".
  const grouped = (all) => {
    const out = new Map();
    all.forEach((n) => { const [head, tail] = n.split(": "); out.set(head, [...(out.get(head) || []), ...(tail ? [tail] : [])]); });
    return [...out].map(([h, t]) => t.length ? `${h}: ${t.join(", ")}` : h).join("; ");
  };
  const MESH = { standard: "1.7rem", pro: "1.05rem", ultimate: ".6rem" };

  async function copy(text, done) {
    let ok = true;
    try { await navigator.clipboard.writeText(text); }
    catch {
      const t = el("textarea", { value: text }); document.body.append(t); t.select();
      ok = document.execCommand("copy"); t.remove();
    }
    $("#said").textContent = ok ? done : "Could not copy. Select the link and copy it yourself.";
    return ok;
  }
  function copyButton(p, label = "Copy") {
    const b = el("button", { type: "button", textContent: label });
    b.setAttribute("aria-label", `Copy ${p.name} link`);
    if (!p.url) { b.disabled = true; b.setAttribute("aria-label", `${p.name} link, not available yet`); return b; }
    b.onclick = async () => { if (await copy(p.url, `${p.name} link copied.`)) { b.textContent = "Copied"; setTimeout(() => { b.textContent = label; }, 2000); } };
    return b;
  }

  function start(s) {
    const by = Object.fromEntries(s.profiles.map((p) => [p.id, p]));
    const parent = {};
    s.profiles.forEach((p) => p.includes.forEach((c) => { parent[c] = p.id; }));
    if (!s.preview) $("#preview").hidden = s.live;
    const tested = day(s.checked);

    for (const p of s.profiles.filter((x) => x.type === "base")) {
      const mesh = el("span", { className: "mesh" }); mesh.style.setProperty("--gap", MESH[p.id]);
      $("#mains").append(el("label", { className: "main" }, el("input", { type: "radio", name: "main", value: p.id, checked: p.id === "standard" }), mesh,
        el("span", { className: "words" }, el("b", { textContent: short(p) }), el("span", { textContent: p.description }), el("span", { className: "who", textContent: p.audience }))));
    }
    const addon = (p) => $("#extras").append(el("label", { className: "extra" + (parent[p.id] ? " sub" : "") },
      el("input", { type: "checkbox", value: p.id, checked: p.id === "shield" }),
      el("span", {}, el("b", { textContent: short(p) }), el("span", { textContent: p.description }), el("span", { className: "who", textContent: p.audience }))));
    s.profiles.filter((p) => p.type === "addon" && !parent[p.id]).forEach((p) => { addon(p); p.includes.forEach((c) => addon(by[c])); });

    const refresh = () => {
      // A combined list already contains its parts, so those are not offered twice.
      document.querySelectorAll("#extras input").forEach((i) => {
        const up = parent[i.value] && $(`#extras input[value="${parent[i.value]}"]`);
        if (up) { if (up.checked && !i.disabled) i.dataset.was = i.checked ? "1" : ""; if (!up.checked && i.disabled) i.checked = i.dataset.was === "1"; i.disabled = up.checked; if (up.checked) i.checked = true; }
      });
      const chosen = [$("#mains input:checked").value, ...[...document.querySelectorAll("#extras input:checked:not(:disabled)")].map((i) => i.value)].map((i) => by[i]);
      $("#links").replaceChildren(...chosen.map((p) => el("li", {}, el("div", {}, el("strong", { textContent: p.name }), copyButton(p)), p.url ? el("code", { textContent: p.url }) : el("span", { textContent: "Not available yet" }))));
      $("#total").textContent = `${chosen.length} list${chosen.length === 1 ? "" : "s"}, ${num(chosen.reduce((a, p) => a + p.rules, 0))} rules${s.preview ? " in the test build" : ""}`;
      if (!s.preview) $("#copy-all").onclick = () => copy(chosen.map((p) => p.url).join("\n"), chosen.length === 1 ? "Link copied." : `${chosen.length} links copied, one per line.`);
      $("#said").textContent = "";
    };
    $("#choose").addEventListener("change", refresh);
    $("#choose").addEventListener("submit", (e) => e.preventDefault());
    refresh();

    const names = Object.fromEntries(s.sources.map((x) => [x.id, x.name]));
    $("#lists tbody").append(...s.profiles.map((p) => el("tr", {},
      el("th", { scope: "row" }, p.name, el("small", { textContent: p.description }), s.preview ? el("span", { className: "pill", textContent: "Not available yet" }) : ""),
      el("td", { className: "n", textContent: num(p.rules) }), el("td", { className: "n", textContent: size(p.bytes) }), ...(s.preview ? [el("td", { textContent: grouped(p.sources.map((i) => names[i])) })]
        : [el("td", { textContent: day(p.updated) }), p.state === "passed" ? el("td", { className: "ok", textContent: "Passed" }) : el("td", {}, el("span", { className: "warn", textContent: "On hold" }), " Showing the last good version.")]),
      el("td", {}, copyButton(p, "Copy link")))));

    const bad = s.sources.filter((x) => x.status !== "fresh");
    $("#health").textContent = bad.length ? `${s.sources.length - bad.length} of ${s.sources.length} sources updated normally. For ${bad.map((x) => x.name).join(", ")}, the last good copy is in use.`
      : `All ${s.sources.length} sources updated normally at the last check.`;
    $("#sources tbody").append(...s.sources.map((x) => el("tr", {},
      el("th", { scope: "row" }, el("a", { href: x.homepage, textContent: x.name }), x.role === "reference" ? el("small", { textContent: "Used only to check coverage, not included in any list" }) : ""),
      el("td", { textContent: x.licence }), el("td", { className: "n", textContent: num(x.rules) }), el("td", { textContent: day(x.updated) }),
      x.status === "fresh" ? el("td", { className: "ok", textContent: s.preview ? "Used" : "Updated" }) : el("td", {}, el("span", { className: "warn", textContent: "Using last good copy" }), ` ${x.problem || ""}`))));

    if (s.preview) {
      $("#repo").href = `https://github.com/${s.repository}/tree/v2-development`;
      $("#tested").textContent = `Validation results from a test build on ${tested}, not live figures. Rule counts and sizes will change before launch.`;
      $("#health").textContent = bad.length ? `In the test build on ${tested}, ${s.sources.length - bad.length} of ${s.sources.length} sources downloaded normally.` : `In the test build on ${tested}, all ${s.sources.length} sources downloaded normally.`;
      $("#stats").textContent = `Validation results, not live figures: ${s.profiles.length} lists built from ${num(s.totals.source_rules)} source rules. All ${s.profiles.length} passed their checks, and none of the ${num(s.totals.hosts_tested)} everyday addresses tested against Standard was blocked.`;
      return;
    }
    $("#legacy").replaceChildren(s.migrated ? "The original address still works and now gives you MillerDNS Standard: " : "The original address still serves the old, out-of-date list. It will change to MillerDNS Standard later, with notice. You can switch now by using the links above. Original address: ", el("code", { textContent: s.legacy_url }));
    $("#repo").href = `https://github.com/${s.repository}`;
    $("#report").href = `https://github.com/${s.repository}/issues/new?template=wrongly-blocked.yml`;
    const st = $("#stats");
    st.textContent = `This build has ${num(s.totals.rules)} rules across ${s.profiles.length} lists, from ${num(s.totals.source_rules)} source rules. ${num(s.totals.hosts_tested)} everyday services were checked to make sure they still work. `;
    if (/^https:\/\/github\.com\//.test(s.run_url)) st.append(el("a", { href: s.run_url, textContent: "See the build" }));

    const say = (text, isBad) => { $("#build").textContent = text; $("#build").classList.toggle("bad", isBad); };
    const held = s.profiles.filter((p) => p.state !== "passed").length;
    const old = Date.now() - new Date(s.checked) > 48 * 36e5;
    const base = `Last checked ${ago(s.checked)}`;
    say(old ? `${base}. Updates may have stopped.` : held ? `${base}. ${held} list${held === 1 ? " is" : "s are"} on hold.` : `${base}. All ${s.profiles.length} lists passed.`, old || held > 0);
    if (s.live) fetch(`https://api.github.com/repos/${s.repository}/actions/workflows/v2-build.yml/runs?branch=main&status=completed&per_page=1`)
      .then((r) => r.ok ? r.json() : null).then((d) => {
        const run = d && d.workflow_runs[0];
        if (run && run.conclusion !== "success") say(`${base}. The latest build failed, so you still have the last good lists.`, true);
      }).catch(() => {});
  }

  if (window.__STATUS__) start(window.__STATUS__);
  else fetch("status.json", { cache: "no-cache" }).then((r) => { if (!r.ok) throw 0; return r.json(); }).then(start)
    .catch(() => { $("#build").textContent = "List details could not be loaded. Reload the page to try again."; $("#build").classList.add("bad"); $("#choose").hidden = true; });
})();
