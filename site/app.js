"use strict";
(() => {
  const $ = (s) => document.querySelector(s);
  const el = (tag, props = {}, ...kids) => {
    const n = Object.assign(document.createElement(tag), props);
    n.append(...kids);
    return n;
  };
  const num = (n) => Number(n || 0).toLocaleString("en-GB");
  const size = (b) => b < 1048576 ? `${Math.max(1, Math.round(b / 1024))} KB` : `${(b / 1048576).toFixed(1)} MB`;
  const day = (t) => t ? new Date(t).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "Not stated";
  const ago = (t) => {
    const h = Math.max(0, Math.floor((Date.now() - new Date(t)) / 36e5));
    return h < 1 ? "less than an hour ago" : h < 48 ? `${h} hour${h === 1 ? "" : "s"} ago` : `${Math.floor(h / 24)} days ago`;
  };
  const short = (p) => p.name.replace("MillerDNS ", "");
  const https = (url) => typeof url === "string" && /^https:\/\//i.test(url);
  const grouped = (all) => {
    const out = new Map();
    all.forEach((name) => {
      if (!name) return;
      const [head, tail] = name.split(": ");
      out.set(head, [...(out.get(head) || []), ...(tail ? [tail] : [])]);
    });
    return [...out].map(([h,t]) => t.length ? `${h}: ${t.join(", ")}` : h).join("; ");
  };
  const toggle = $("#theme-toggle");
  function applyTheme(dark) {
    document.documentElement.dataset.theme = dark ? "dark" : "light";
    toggle.firstElementChild.textContent = dark ? "☀" : "☾";
    toggle.setAttribute("aria-label", dark ? "Switch to light mode" : "Switch to dark mode");
    toggle.setAttribute("aria-pressed", String(dark));
  }
  let prefersDark = true;
  try { prefersDark = localStorage.getItem("millerdns-theme") !== "light"; } catch { /* Storage may be unavailable. */ }
  applyTheme(prefersDark);
  toggle.addEventListener("click", () => {
    const dark = document.documentElement.dataset.theme !== "dark";
    applyTheme(dark);
    try { localStorage.setItem("millerdns-theme", dark ? "dark" : "light"); } catch { /* Still works without storage. */ }
  });

  async function copy(text, done) {
    let success = true;
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      const t = el("textarea", { value: text });
      document.body.append(t);
      t.select();
      try { success = document.execCommand("copy"); } catch { success = false; }
      t.remove();
    }
    $("#said").textContent = success ? done : "Could not copy. Select the link and copy it yourself.";
    return success;
  }

  function start(s) {
    const preview = s.preview !== false || s.live !== true;
    const plannedUrl = (p) => /^[a-z0-9-]+$/.test(p.id) ? `https://dns.miller.host/filters/${p.id}.txt` : null;
    const url = (p) => !preview && plannedUrl(p) && p.url === plannedUrl(p) ? p.url : null;
    const endpoint = (p) => {
      const actual = url(p);
      if (actual) return el("a", {className:"subscription-url",href:actual,textContent:actual});
      const planned = plannedUrl(p);
      return planned ? el("div", {className:"planned-endpoint"},el("span",{className:"endpoint-label",textContent:"Planned URL · not active"}),el("code",{className:"subscription-url",textContent:planned})) : el("span",{textContent:"Link available at launch"});
    };
    const repo = /^[\w.-]+\/[\w.-]+$/.test(s.repository || "") ? s.repository : "milleruk/adguard-filter-list";
    const tested = day(s.checked);
    const by = Object.fromEntries(s.profiles.map(p => [p.id,p]));
    const parent = {};
    s.profiles.forEach(p => (p.includes || []).forEach(c => { parent[c] = p.id; }));

    function copyButton(p, label = "Copy") {
      const subscription = url(p);
      const b = el("button", { className: "copy-button", type: "button", textContent: subscription ? label : "At launch", disabled: !subscription });
      b.setAttribute("aria-label", subscription ? `Copy ${p.name} link` : `${p.name} link not available yet`);
      if (subscription) b.onclick = async () => {
        if (await copy(subscription, `${p.name} link copied.`)) {
          b.textContent = "Copied";
          setTimeout(() => { b.textContent = label; }, 2000);
        }
      };
      return b;
    }

    $("#preview").hidden = !preview;
    $("#beta").hidden = preview || s.migrated === true;
    $("#setup-intro").textContent = preview ? "Once subscriptions launch, add your selected links to your existing installation." : "Add your selected subscription links to your existing installation. Start with Standard and Shield.";

    $("#metric-profiles").textContent = num(s.profiles.length);
    $("#metric-hosts").textContent = num(s.totals.hosts_tested);
    $("#build").textContent = preview ? `Test build · ${tested}` : `Last checked ${ago(s.checked)}`;
    $("#metric-note").textContent = preview ? "Validation snapshot, not live production figures." : "Published build validation.";
    const profileTags = {standard:"Recommended",pro:"Enhanced",ultimate:"Advanced"};
    for (const p of s.profiles.filter(x => x.type === "base")) {
      $("#mains").append(el("label", { className:"main" },
        el("input", { type:"radio", name:"main", value:p.id, checked:p.id === "standard" }),
        el("span", { className:`profile-tag${p.id === "standard" ? " recommended" : ""}`, textContent:profileTags[p.id] || "Primary" }),
        el("span", { className:"words" },
          el("b", { textContent:short(p) }),
          el("span", { textContent:p.description }),
          el("span", { className:"who", textContent:p.audience })),
        el("span", { className:"profile-count", textContent:`${num(p.rules)} rules${preview ? " · test build" : ""}` })
      ));
    }
    const addon = p => {
      const bundle = (p.includes || []).length > 0;
      let description = p.description;
      if (p.id === "bypass") description = "Blocks known VPN, proxy, Tor and encrypted DNS endpoints, including iCloud Private Relay.";
      const label = el("label", { className:"extra" + (parent[p.id] ? " sub" : "") },
        el("input", { type:"checkbox", value:p.id, checked:p.id === "shield" }),
        el("span", {},
          el("b", { textContent:short(p) }),
          el("span", { className:"extra-description", textContent:description }),
          el("span", { className:"who", textContent:p.audience }),
          ...(bundle ? [el("span",{className:"extra-type",textContent:`Bundle · includes ${p.includes.length} filters`})] :
          p.id === "shield" ? [el("span",{className:"extra-type",textContent:"Recommended add-on"})] : [])
        ));
      $("#extras").append(label);
    };
    s.profiles.filter(p => p.type === "addon" && !parent[p.id]).forEach(p => {
      addon(p);
      (p.includes || []).forEach(c => addon(by[c]));
    });

    const refresh = () => {
      // A bundle contains its components; retain the user's previous choices when unselecting it.
      document.querySelectorAll("#extras input").forEach(i => {
        const up = parent[i.value] && document.querySelector(`#extras input[value="${CSS.escape(parent[i.value])}"]`);
        if (!up) return;
        if (up.checked && !i.disabled) i.dataset.was = i.checked ? "1" : "";
        if (!up.checked && i.disabled) i.checked = i.dataset.was === "1";
        i.disabled = up.checked;
        if (up.checked) i.checked = true;
      });
      const main = $("#mains input:checked");
      if (!main) return;
      const chosen = [main.value, ...[...document.querySelectorAll("#extras input:checked:not(:disabled)")].map(i => i.value)].map(i => by[i]);
      const total = chosen.reduce((a,p)=>a+p.rules,0), bytes = chosen.reduce((a,p)=>a+p.bytes,0);
      $("#total").textContent = `${chosen.length} list${chosen.length === 1 ? "" : "s"} · ${num(total)} rules`;
      $("#total-note").textContent = `${preview ? "Test build" : "Selected lists"} · ${size(bytes)} total. Rules are summed and may overlap.`;
      $("#links").replaceChildren(...chosen.map(p => el("li",{},
        el("div",{},el("strong",{textContent:p.name}),copyButton(p)),
        endpoint(p),
        el("span",{textContent:`${num(p.rules)} rules · ${size(p.bytes)}`})
      )));
      const links = chosen.map(url);
      const ready = links.every(Boolean);
      const all = $("#copy-all");
      all.disabled = !ready;
      all.textContent = ready ? "Copy subscription links" : "Subscriptions open at launch";
      all.onclick = ready ? () => copy(links.join("\n"), chosen.length===1 ? "Link copied." : `${chosen.length} links copied, one per line.`) : null;
      $("#said").textContent = "";
    };
    $("#choose").addEventListener("change", refresh);
    $("#choose").addEventListener("submit", e => e.preventDefault());
    refresh();

    const names = Object.fromEntries(s.sources.map(x=>[x.id,x.name]));
    $("#tested").textContent = preview ? `Validation snapshot from ${tested}. Rule counts and sizes are test figures and may change before launch. Planned URLs are shown for reference only.` : `Published build · ${tested}`;
    if (!preview) {
      $("#source-heading").textContent = "Updated";
      $("#source-heading").after(el("th",{scope:"col",textContent:"Status"}));
    }
    $("#lists tbody").append(...s.profiles.map(p=>el("tr",{},
      el("th",{scope:"row"},p.name,el("small",{textContent:p.id === "bypass" ? "Blocks known bypass-service domains." : p.description}),endpoint(p)),
      el("td",{className:"n",textContent:num(p.rules)}),
      el("td",{className:"n",textContent:size(p.bytes)}),
      ...(preview ? [el("td",{textContent:grouped(p.sources.map(i=>names[i]))})] :
        [el("td",{textContent:day(p.updated)}),el("td",{className:p.state==="passed"?"ok":"warn",textContent:p.state==="passed"?"Passed":"On hold · last good build"})]),
      el("td",{},copyButton(p,"Copy link"))
    )));
    const bad = s.sources.filter(x=>x.status!=="fresh");
    const fresh = s.sources.length-bad.length;
    $("#health").textContent = preview ? `${fresh} of ${s.sources.length} sources downloaded normally in the test build.` :
      bad.length ? `${fresh} of ${s.sources.length} sources updated normally. Last-good cached copies are in use for ${bad.map(x=>x.name).join(", ")}.` :
      `All ${s.sources.length} sources updated normally at the last check.`;
    $("#sources tbody").append(...s.sources.map(x=>el("tr",{},
      el("th",{scope:"row"},https(x.homepage)?el("a",{href:x.homepage,textContent:x.name}):x.name,x.role==="reference"?el("small",{textContent:"Reference only; not included in any filter."}):""),
      el("td",{textContent:x.licence}),
      el("td",{className:"n",textContent:num(x.rules)}),
      el("td",{textContent:day(x.updated)}),
      el("td",{className:x.status==="fresh"?"ok":"warn",textContent:x.status==="fresh"?(preview?"Available":"Updated"):`Last-good copy${x.problem ? " · "+x.problem : ""}`})
    )));
    if (preview) {
      $("#repo").href=`https://github.com/${repo}/tree/v2-development`;
      $("#stats").textContent=`Validation results from ${tested}: ${s.profiles.length} profiles from ${num(s.totals.source_rules)} source rules; ${num(s.totals.hosts_tested)} everyday hostnames tested against Standard. Real-device trial remains part of launch validation.`;
      return;
    }
    $("#legacy").replaceChildren(s.migrated ? "The legacy address now supplies MillerDNS Standard: " : "The original address continues serving the old list until an announced migration: ",el("code",{textContent:s.legacy_url || ""}));
    $("#repo").href=`https://github.com/${repo}`;
    $("#report").href=`https://github.com/${repo}/issues/new?template=wrongly-blocked.yml`;
    $("#report").textContent="Report a false positive";
    $("#report").removeAttribute("aria-disabled");
    $(".source-badge").textContent="Published build";
    $("#stats").textContent=`This build has ${num(s.totals.rules)} total rules across ${s.profiles.length} lists, from ${num(s.totals.source_rules)} source rules. ${num(s.totals.hosts_tested)} everyday services were tested.`;
    if (/^https:\/\/github\.com\//.test(s.run_url || "")) $("#stats").append(" ",el("a",{href:s.run_url,textContent:"See the build."}));
    const say = (message,badStatus) => { $("#build").textContent=message; $("#build").classList.toggle("bad",badStatus); };
    const held=s.profiles.filter(p=>p.state!=="passed").length;
    const old=Date.now()-new Date(s.checked)>48*36e5;
    const checked=`Last checked ${ago(s.checked)}`;
    say(old?`${checked} · May be stale`:held?`${checked} · ${held} on hold`:`${checked} · All passed`,old||held>0);
    fetch(`https://api.github.com/repos/${repo}/actions/workflows/v2-build.yml/runs?branch=main&status=completed&per_page=1`)
      .then(r=>r.ok?r.json():null).then(d=>{
        const run=d&&d.workflow_runs&&d.workflow_runs[0];
        if(run&&run.conclusion!=="success")say(`${checked} · latest build failed · Last-good build retained`,true);
      }).catch(()=>{});
  }

  const failed = () => {
    $("#build").textContent="Validation details could not be loaded. Reload to try again.";
    $("#build").classList.add("bad");
    $("#choose").hidden=true;
  };
  if(window.__STATUS__) {
    try { start(window.__STATUS__); } catch { failed(); }
  } else fetch("status.json",{cache:"no-cache"}).then(r=>{
    if(!r.ok)throw new Error("Status unavailable");
    return r.json();
  }).then(start).catch(failed);
})();
