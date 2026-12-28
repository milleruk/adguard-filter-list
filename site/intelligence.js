/* MillerDNS intelligence: static snapshot only; queries never leave this device. */
(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const fmt = n => n.toLocaleString("en-GB");
  const make = (tag, value, cls) => {
    const node = document.createElement(tag);
    if (value !== undefined) node.textContent = value;
    if (cls) node.className = cls;
    return node;
  };
  const add = (parent, tag, value, cls) => parent.appendChild(make(tag, value, cls));
  const notice = $("intel-status");
  if (!notice) return;
  let status, intel, zipped, busy = false;
  const selection = () => [...document.querySelectorAll("#mains input:checked,#extras input:checked:not(:disabled)")].map(e => e.value);
  const selectedMask = ids => status.profiles.reduce((mask, p, i) => ids.includes(p.id) ? mask | (1 << i) : mask, 0);
  const selectedNames = ids => status.profiles.filter(p => ids.includes(p.id)).map(p => p.name).join(" + ");
  const domain = value => {
    let v = value.trim().toLowerCase().replace(/\.$/, "");
    // Only hostnames, not URLs, IPs, ports, paths, credentials or query strings.
    if (!v || !/^[a-z0-9_.-]+$/.test(v) || v.length > 253 || !v.includes(".") ||
        /^\d+(\.\d+){3}$/.test(v) || !v.split(".").every(x => /^[a-z0-9_](?:[a-z0-9_-]{0,61}[a-z0-9_])?$/.test(x)))
      throw Error("Enter a hostname such as pagead.l.doubleclick.net (ASCII or punycode, no URL).");
    return v;
  };
  const sample = [
    ["Ads", "pagead.l.doubleclick.net", true], ["Ads", "c.amazon-adsystem.com", true],
    ["Ads", "adservice.google.com", true], ["Ads", "ads.mozilla.org", true],
    ["Ads", "ads.pubmatic.com", true], ["Ads", "match.adsrvr.org", true],
    ["Tracking", "api.segment.io", true], ["Tracking", "analytics.google.com", true],
    ["Tracking", "bat.bing.com", true], ["Tracking", "pixel.facebook.com", true],
    ["Tracking", "cdn.mouseflow.com", true], ["Tracking", "stats.g.doubleclick.net", true],
    ["Telemetry", "nrdp25.logs.netflix.com", true], ["Telemetry", "vortex.data.microsoft.com", true],
    ["Telemetry", "telemetry.mozilla.org", true], ["Telemetry", "metrics.icloud.com", true],
    ["Essential services", "example.com", false], ["Essential services", "www.apple.com", false],
    ["Essential services", "login.microsoftonline.com", false], ["Essential services", "accounts.google.com", false],
    ["Essential services", "www.gov.uk", false], ["Essential services", "github.com", false]
  ];
  // DNS-oriented subset. Raw regex and contextual rules are not evaluated: JavaScript regexes
  // differ from AGH's engine and arbitrary regex execution could freeze a phone.
  const literal = /^(?:@@)?\|\|([a-z0-9_.-]+)\^\|?$/;
  function parse(rule) {
    const allow = rule.startsWith("@@"), body = allow ? rule.slice(2) : rule;
    if (body.startsWith("/")) return null;
    const dollar = body.lastIndexOf("$");
    const pattern = dollar < 0 ? body : body.slice(0, dollar);
    const mods = dollar < 0 ? [] : body.slice(dollar + 1).split(",");
    const options = Object.fromEntries(mods.map(m => {const i=m.indexOf("=");return i<0?[m,""]:[m.slice(0,i),m.slice(i+1)];}));
    if (Object.keys(options).some(k => !["important","badfilter","denyallow","dnstype"].includes(k))) return null;
    if (options.dnstype) {
      const types=options.dnstype.toLowerCase().split("|"), neg=types.filter(t=>t.startsWith("~"));
      if (neg.includes("~a") || (!neg.length && !types.includes("a"))) return {irrelevant:true};
    }
    const plain = literal.exec(pattern);
    let match;
    if (plain) match = host => host === plain[1] || host.endsWith("." + plain[1]);
    else {
      // Restrict wildcard complexity and length; no regex syntax from upstream is executed.
      if (!/^[a-z0-9_.*|^:/-]+$/.test(pattern) || pattern.length > 253 || (pattern.match(/\*/g)||[]).length > 2) return null;
      let p=pattern, head="", tail="";
      if(p.startsWith("://")) {head="^";p=p.slice(3);}
      else if(p.startsWith("||")) {head="^(?:[a-z0-9_-]+\\.)*";p=p.slice(2);}
      else if(p.startsWith("|")) {head="^";p=p.slice(1);}
      if(p.endsWith("|")) {tail="$";p=p.slice(0,-1);}
      if (/[|/:]/.test(p)) return null;
      const rx = new RegExp(head + [...p].map(c => c==="*" ? ".*" : c==="^" ? "$" : c.replace(/[.*+?^${}()|[\]\\]/g,"\\$&")).join("") + tail, "i");
      match = host => rx.test(host);
    }
    const deny=(options.denyallow||"").split("|").filter(Boolean);
    return {allow, important:Object.hasOwn(options,"important"), bad:Object.hasOwn(options,"badfilter"),
      target:(allow?"@@":"")+pattern+ (mods.filter(m=>m!=="badfilter").length ? "$"+mods.filter(m=>m!=="badfilter").join(",") : ""),
      matches:host=>match(host)&&!deny.some(d=>host===d||host.endsWith("."+d))};
  }
  async function loadIndex() {
    if (!zipped) {
      if (!/^lookup-[a-f0-9]{16}\.tsv\.gz$/.test(intel.index.file)) throw Error("Invalid snapshot index address.");
      const r=await fetch(intel.index.file);
      if(!r.ok) throw Error("The rule index could not be downloaded. Refresh the page and try again.");
      const bytes=await r.arrayBuffer();
      if (!globalThis.crypto?.subtle) throw Error("An HTTPS connection is required to verify the index.");
      const hash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),x=>x.toString(16).padStart(2,"0")).join("");
      if(hash!==intel.index.sha256) throw Error("The index checksum does not match this build. Refresh and try again.");
      zipped=bytes;
    }
    if (!("DecompressionStream" in window)) throw Error("This browser does not support the compressed index. Try a current browser.");
    return new Blob([zipped]).stream().pipeThrough(new DecompressionStream("gzip")).pipeThrough(new TextDecoderStream()).getReader();
  }
  async function scan(hosts) {
    const results = new Map(hosts.map(h=>[h,[]])), suffixes=new Map();
    for (const h of hosts) {
      const labels=h.split(".");
      for(let i=0;i<labels.length;i++){
        const s=labels.slice(i).join(".");
        if(!suffixes.has(s)) suffixes.set(s,[]);
        suffixes.get(s).push(h);
      }
    }
    const reader=await loadIndex();
    let rest="", unsupported=0, lines=0;
    const process=line=>{
      if(!line) return;
      const tab=line.indexOf("\t");
      if(tab<1) throw Error("The index is malformed.");
      const mask=parseInt(line.slice(0,tab),16), rule=line.slice(tab+1);
      if(!Number.isInteger(mask)||mask<=0||mask>=(1<<status.profiles.length))throw Error("The index contains an invalid profile mask.");
      lines++;
      const plain=literal.exec(rule);
      if(plain){
        for(const h of suffixes.get(plain[1])||[]) results.get(h).push({mask,rule,allow:rule.startsWith("@@"),important:false,bad:false});
        return;
      }
      const parsed=parse(rule);
      if (!parsed) {unsupported++;return;}
      if(parsed.irrelevant) return;
      for(const h of hosts) if(parsed.matches(h)) results.get(h).push({mask,rule,...parsed});
    };
    try {
      for (;;) {
        const {value,done}=await reader.read();
        if(done) break;
        rest+=value;
        const chunks=rest.split("\n");rest=chunks.pop();
        for(const line of chunks)process(line);
      }
      if(rest)process(rest);
    } finally {reader.releaseLock();}
    if(lines!==intel.summary.unique) throw Error("The downloaded index is incomplete.");
    return {results,unsupported};
  }
  function decision(matches, mask) {
    const m=matches.filter(x=>x.mask&mask), blockedRules=new Set(m.filter(x=>x.bad).map(x=>x.target));
    const effective=m.filter(x=>!x.bad&&!blockedRules.has(x.rule));
    const block=effective.find(x=>!x.allow&&x.important)||effective.find(x=>!x.allow);
    const allow=effective.find(x=>x.allow&&x.important)||effective.find(x=>x.allow);
    if (allow&&(!block?.important||allow.important)) return {kind:"allow",hit:allow};
    if(block)return {kind:"block",hit:block};
    return {kind:"neutral"};
  }
  const verdict={block:"Block rule",allow:"Allow exception",neutral:"No supported match"};
  const sourceNames=ids=>status.sources.filter(s=>ids.includes(s.id)).map(s=>s.name).join(", ");
  const matchedProfiles = mask => status.profiles.filter((_,i)=>mask&(1<<i)).map(p=>p.name).join(", ");
  function showDecision(parent,d,caption) {
    add(parent,"div",caption+": "+verdict[d.kind],"intel-verdict intel-"+d.kind);
    if(d.hit) {
      const p=add(parent,"p","Matching rule: ");
      add(p,"code",d.hit.rule);add(parent,"p","Present in: "+matchedProfiles(d.hit.mask),"intel-hint");
    }
  }
  function limitations(node,n) {
    add(node,"p",fmt(n)+" unique raw regex, contextual or complex rules not evaluated. Results are an offline estimate for DNS A queries, not a live DNS verdict.","intel-hint");
  }
  function table(parent, headings, rows, numeric=[]) {
    const outer=add(parent,"div",undefined,"intel-table scroll");outer.tabIndex=0;outer.setAttribute("role","region");outer.setAttribute("aria-label",headings.join(", "));
    const t=add(outer,"table"), head=add(add(t,"thead"),"tr");
    headings.forEach((h,i)=>{const cell=add(head,"th",h,numeric.includes(i)?"n":"");cell.scope="col";});
    const body=add(t,"tbody");
    for(const row of rows){const tr=add(body,"tr");row.forEach((v,i)=>add(tr,"td",v,numeric.includes(i)?"n":""));}
  }
  async function perform(output, task) {
    if(busy)return;
    busy=true;$("lookup-button").disabled=$("coverage-button").disabled=true;
    output.replaceChildren(make("p","Loading and checking the verified rule index…"));
    try{await task();}catch(e){output.replaceChildren(make("p",e.message||"Unable to check the snapshot.","intel-error"));}
    finally{busy=false;$("lookup-button").disabled=$("coverage-button").disabled=false;}
  }
  $("lookup-form").addEventListener("submit",e=>{
    e.preventDefault();if(!intel||busy)return;
    const out=$("lookup-result");
    let host;try{host=domain($("lookup-domain").value);}catch(err){out.replaceChildren(make("p",err.message,"intel-error"));return;}
    const ids=selection();
    perform(out,async()=>{
      const {results,unsupported}=await scan([host]), hits=results.get(host);
      out.replaceChildren(make("h4",host));
      add(out,"p",selectedNames(ids)||"No filters selected","intel-hint");
      showDecision(out,decision(hits,selectedMask(ids)),"Selected setup");
      const details=add(out,"details",undefined,"intel-details");details.open=true;add(details,"summary","All filter profiles");
      for(let i=0;i<status.profiles.length;i++){
        const profile=status.profiles[i], d=decision(hits,1<<i), item=add(details,"div",undefined,"intel-details");
        add(item,"strong",profile.name+" · "+verdict[d.kind]+" ("+profile.state+")","intel-"+d.kind);
        if(d.hit){add(item,"p",d.hit.rule);add(item,"p","Configured upstream sources: "+(sourceNames(profile.sources)||"Project rules"),"intel-hint");}
      }
      add(out,"p","Configured sources describe the profile, not the individual rule's origin.","intel-hint");limitations(out,unsupported);
    });
  });
  $("coverage-button").addEventListener("click",()=>{
    if(!intel||busy)return;
    const ids=selection(), mask=selectedMask(ids), out=$("coverage-result");
    if(!mask){out.replaceChildren(make("p","Select filters in the configurator first."));return;}
    perform(out,async()=>{
      const {results,unsupported}=await scan(sample.map(s=>s[1]));
      const checked=sample.map(([category,host,expected])=>({category,host,expected,d:decision(results.get(host),mask)}));
      const ads=checked.filter(t=>t.expected), essential=checked.filter(t=>!t.expected);
      const count=ads.filter(t=>t.d.kind==="block").length, notBlocked=essential.filter(t=>t.d.kind!=="block").length;
      out.replaceChildren(make("h4","Sample result"));
      add(out,"p",selectedNames(ids),"intel-hint");
      add(out,"div",fmt(count)+"/"+ads.length+" ad, tracking and telemetry samples matched a block rule","intel-verdict intel-block");
      for(const category of new Set(ads.map(t=>t.category))){
        const group=ads.filter(t=>t.category===category), hits=group.filter(t=>t.d.kind==="block").length;
        const line=add(out,"div",undefined,"intel-coverage-line");add(line,"span",category);add(line,"strong",hits+"/"+group.length);
        const meter=add(out,"meter");meter.max=group.length;meter.value=hits;meter.setAttribute("aria-label",category+" blocked samples");
      }
      add(out,"p",notBlocked+"/"+essential.length+" essential-service samples have no effective supported block rule.","intel-verdict");
      const details=add(out,"details",undefined,"intel-details");add(details,"summary","View all "+sample.length+" sample decisions");
      table(details,["Hostname","Expected","Estimate"],checked.map(t=>[t.host,t.expected?"Block":"Not block",verdict[t.d.kind]]));
      limitations(out,unsupported);
      add(out,"p","Not a benchmark of overall protection; a small fixed sample cannot measure all ads or service compatibility.","intel-hint");
    });
  });
  $("copy-dns").addEventListener("click",async()=>{
    try{await navigator.clipboard.writeText($("dns-commands").textContent);$("dns-copy-status").textContent="Commands copied.";}
    catch{$("dns-copy-status").textContent="Select and copy the commands above.";}
  });
  function dashboard() {
    const summary=intel.summary, box=$("intel-metrics");
    for(const [n,label] of [[summary.unique,"Unique exact rule strings"],[summary.memberships,"Total rule memberships"],[summary.repeated,"Repeated memberships"],[summary.held,"Held filter profiles"]]){
      const item=add(box,"div",undefined,"intel-metric");add(item,"strong",fmt(n));add(item,"span",label);
    }
    const cmp=$("intel-comparison");add(cmp,"h4","Changes since previous validated build");
    table(cmp,["Profile","Rules","Added","Removed","State"],intel.profiles.map(p=>{
      const profile=status.profiles.find(x=>x.id===p.id);
      return [profile.name,fmt(p.rules),p.added===null?"—":"+"+fmt(p.added),p.removed===null?"—":"−"+fmt(p.removed),profile.state];
    }),[1,2,3]);
    add(cmp,"p","Counts compare exact rule text, not covered domains. A dash means no earlier verified snapshot is available.","intel-hint");
    const history=$("intel-history");add(history,"h4","Validated build history");
    table(history,["Date (UTC)","Unique rules","Repeated memberships","Held"],[...intel.history].reverse().map(h=>[h.checked.slice(0,10),fmt(h.unique),fmt(h.repeated),fmt(h.held)]),[1,2,3]);
    add(history,"p","Up to 30 UTC days, recorded after validation gates. This is candidate history, not independent proof of a Pages deployment.","intel-hint");
  }
  fetch("status.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw Error();return r.json();}).then(s=>{
    status=s;
    if(!s.live||s.preview||s.intelligence?.schema!==1){notice.textContent="Intelligence data is available with the live published lists.";return;}
    intel=s.intelligence;dashboard();
    notice.textContent="Snapshot "+s.checked.slice(0,16).replace("T"," ")+" UTC · "+(intel.index.bytes/1048576).toFixed(1)+" MiB on-demand download · no external test requests";
    $("lookup-button").disabled=$("coverage-button").disabled=false;
  }).catch(()=>{notice.textContent="Intelligence snapshot unavailable. The existing filter configurator remains available.";});
})();
