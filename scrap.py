#!/usr/bin/env python3
"""
Startup + founder data pipeline (robots.txt-aware, cached, polite).

  python pipeline.py seed    --sources wikidata hn portfolios [--only accel ...] [--append]
  python pipeline.py inspect <portfolio-url>     # why does a VC page give few links?
  python pipeline.py resolve --limit 100         # find domains for rows that only have a name
  python pipeline.py curate  --top 150           # clean + score with rubric -> data/shortlist.csv
  python pipeline.py enrich  --limit 150         # runs on the shortlist

seed   -> data/companies.csv   (company, domain, source, source_url, founder_hint, email_hint)
enrich -> data/founders.csv, data/emails.csv, data/patterns.csv
always -> data/robots_audit.csv (every URL checked + allowed/blocked) -> evidence for your doc

Install: pip install requests selectolax
IMPORTANT: add `data/` to .gitignore. emails.csv holds real people's emails; never commit it.
"""
import argparse, csv, hashlib, json, re, time
import urllib.parse as up
import urllib.robotparser as rb
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import requests
try:                                    # newer selectolax removed the old Modest backend
    from selectolax.lexbor import LexborHTMLParser as HTMLParser
except ImportError:                     # older selectolax
    from selectolax.parser import HTMLParser

CONTACT = "your-email@example.com"  # CHANGE: site owners should be able to reach you
UA = f"ProofrAssignmentBot/0.1 (student project; {CONTACT})"
OUT = Path("data"); OUT.mkdir(exist_ok=True)
CACHE = OUT / "cache"; CACHE.mkdir(exist_ok=True)
DELAY = 3.0  # seconds between requests to the same host

# Paste the exact portfolio URLs you verified (robots.txt AND terms). These are guesses.
PORTFOLIOS = {
    "accel": "https://www.accel.com/companies",
    "blume": "https://blume.vc/startups",
    "nexus": "https://nexusvp.com/portfolio/",
    "together": "https://www.together.fund/portfolio",
    "piventures": "https://www.piventures.com/portfolio",   # robots.txt disallows -> skipped, keep as audit evidence
    "3one4": "https://www.3one4capital.com/portfolio",
    "lightspeed": "https://lsvp.com/portfolio/",
}
# file hosts, forms, job boards, link shorteners: never a company's own site
BAD_DOMAINS = {"docsend.com", "typeform.com", "ashbyhq.com", "lever.co", "greenhouse.io", "workable.com",
               "notion.site", "notion.so", "calendly.com", "forms.gle", "bit.ly", "airtable.com", "substack.com",
               "wellfound.com", "angel.co", "naukri.com", "indeed.com", "smartrecruiters.com", "bamboohr.com",
               "docs.google.com", "drive.google.com", "dropbox.com", "canva.com", "webflow.io", "framer.website",
               "gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "proton.me", "protonmail.com"}
SLD = {"co.in", "org.in", "net.in", "gov.in", "ac.in", "co.uk", "com.au", "co.nz", "com.sg", "co.za", "com.br"}
DETAIL_RE = re.compile(r"/(portfolio|portfolio-companies|companies|company|startups)/[^/?#]+/?$", re.I)
NAV_LABEL = re.compile(r"^(jobs?|legal|privacy.*|terms.*|pitch|download.*|portfolio jobs|careers|contact.*|about.*|"
                       r"login|sign.?in|news|blog|team|press|read more|view.*|learn more|home|menu|"
                       r"(website|site|designed|built|powered) by.*)$", re.I)
SKIP_DOMAINS = {"linkedin.com", "twitter.com", "x.com", "facebook.com", "instagram.com", "youtube.com",
                "medium.com", "github.com", "google.com", "apple.com", "play.google.com", "crunchbase.com",
                "techcrunch.com", "yourstory.com", "inc42.com", "economictimes.com", "ycombinator.com"}
PATHS = ["/", "/about", "/about-us", "/team", "/contact", "/contact-us", "/careers",
         "/privacy", "/privacy-policy", "/terms", "/.well-known/security.txt"]
FOUNDER_PATHS = {"/", "/about", "/about-us", "/team"}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
ROLE_LOCALS = {"info", "hello", "hi", "contact", "support", "help", "sales", "careers", "jobs", "hr", "team",
               "press", "media", "admin", "legal", "privacy", "security", "billing", "office", "founders", "hey"}
ROLE_RE = re.compile(r"\b(co-?founder|founder|ceo|chief executive)\b", re.I)
NAME_RE = re.compile(r"^[A-Z][a-z]+(?: [A-Z][a-z.]+){1,3}$")
INLINE_RE = re.compile(r"^(?P<n>[A-Z][a-z]+(?: [A-Z][a-z.]+){1,3})\s*[,\u2013\u2014|-]\s*(?P<r>.*(?:[Ff]ounder|CEO).*)$")
INDIA = re.compile(r"india|bangalore|bengaluru|mumbai|delhi|gurgaon|gurugram|noida|hyderabad|pune|chennai", re.I)
FIELDS = ["name", "domain", "website", "source", "source_url", "founder_hint", "email_hint", "city", "domain_status", "india_hint", "note"]


def now(): return datetime.now(timezone.utc).isoformat()
def domain_of(url):
    d = up.urlparse(url if "//" in url else "https://" + url).netloc.lower()
    return d[4:] if d.startswith("www.") else d


def registrable(d):
    """app.emergent.sh -> emergent.sh ; jobs.accel.com -> accel.com ; x.co.in stays x.co.in"""
    p = d.split(".")
    if len(p) >= 3 and ".".join(p[-2:]) in SLD: return ".".join(p[-3:])
    return ".".join(p[-2:]) if len(p) >= 2 else d


def norm_domain(url): return registrable(domain_of(url))
def blocked(d): return d in SKIP_DOMAINS or d in BAD_DOMAINS


class Fetcher:
    """robots.txt-respecting, cached, rate-limited fetcher for company/portfolio pages."""
    def __init__(self):
        self.s = requests.Session(); self.s.headers["User-Agent"] = UA
        self.robots, self.last, self.audit = {}, {}, []

    def _rp(self, base, timeout=10):
        if base in self.robots: return self.robots[base]
        rp = rb.RobotFileParser()
        try:
            r = self.s.get(base + "/robots.txt", timeout=timeout)
            if r.status_code == 200: rp.parse(r.text.splitlines())
            elif r.status_code in (401, 403): rp.disallow_all = True   # be conservative
            else: rp.allow_all = True                                   # no robots.txt
        except requests.RequestException:
            rp.disallow_all = True                                      # unreachable -> don't crawl
        self.robots[base] = rp
        return rp

    def get(self, url, timeout=20):
        p = up.urlparse(url); base = f"{p.scheme}://{p.netloc}"
        rp = self._rp(base, min(timeout, 10))
        ok = rp.can_fetch(UA, url)
        self.audit.append({"url": url, "allowed": ok, "checked_at": now()})
        if not ok: return None
        key = CACHE / (hashlib.sha1(url.encode()).hexdigest() + ".txt")
        if key.exists(): return key.read_text(encoding="utf-8")
        wait = max(DELAY, rp.crawl_delay(UA) or 0) - (time.time() - self.last.get(p.netloc, 0))
        if wait > 0: time.sleep(wait)
        try: r = self.s.get(url, timeout=timeout)
        except requests.RequestException: return None
        self.last[p.netloc] = time.time()
        if r.status_code != 200: return None
        key.write_text(r.text, encoding="utf-8")
        return r.text

    def save_audit(self):
        write_csv(OUT / "robots_audit.csv", self.audit, ["url", "allowed", "checked_at"])


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore"); w.writeheader(); w.writerows(rows)


def deobfuscate(t):
    t = re.sub(r"\s*[\[\(]\s*at\s*[\]\)]\s*", "@", t, flags=re.I)
    return re.sub(r"\s*[\[\(]\s*dot\s*[\]\)]\s*", ".", t, flags=re.I)


def find_emails(text):
    out = set()
    for e in EMAIL_RE.findall(deobfuscate(text)):
        e = e.lower().strip(".")
        if not e.endswith((".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")): out.add(e)
    return out


# ---------------------------------------------------------------- SEED
def seed_wikidata():
    # Verify QIDs/properties at query.wikidata.org. Q4830453=business, Q668=India, P576=dissolved.
    # Dissolved companies are filtered in Python: FILTER NOT EXISTS made the query time out.
    q = """SELECT ?co ?coLabel ?site ?hqLabel ?founderLabel ?dissolved WHERE {
      ?co wdt:P31/wdt:P279* wd:Q4830453; wdt:P17 wd:Q668; wdt:P856 ?site; wdt:P571 ?inc; wdt:P112 ?founder.
      FILTER(YEAR(?inc) >= 2010)
      OPTIONAL { ?co wdt:P576 ?dissolved. }
      OPTIONAL { ?co wdt:P159 ?hq. }
      SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } } LIMIT 600"""
    cache = CACHE / "wikidata.json"
    if cache.exists():
        data = json.loads(cache.read_text(encoding="utf-8"))
    else:
        data = None
        for attempt in range(1, 4):
            try:
                r = requests.get("https://query.wikidata.org/sparql", params={"query": q, "format": "json"},
                                 headers={"User-Agent": UA}, timeout=150)
                r.raise_for_status(); data = r.json(); break
            except requests.RequestException as e:
                print(f"[wikidata] attempt {attempt}/3 failed: {type(e).__name__}"); time.sleep(10 * attempt)
        if data is None:
            print("[wikidata] giving up for now; run again later (other sources continue)"); return []
        cache.write_text(json.dumps(data), encoding="utf-8")
    rows = {}
    for b in data["results"]["bindings"]:
        if "dissolved" in b: continue
        site = b["site"]["value"]; d = norm_domain(site)
        row = rows.setdefault(d, {"name": b["coLabel"]["value"], "domain": d, "website": site, "source": "wikidata",
                                  "source_url": b["co"]["value"], "founder_hint": "", "email_hint": "",
                                  "city": b.get("hqLabel", {}).get("value", ""), "domain_status": "ok"})
        fh = b["founderLabel"]["value"]
        if fh not in row["founder_hint"]: row["founder_hint"] = (row["founder_hint"] + ";" + fh).strip(";")
    return list(rows.values())


def seed_yc():
    """Y Combinator companies via the open yc-oss JSON mirror (static file, refreshed daily); keep India ones."""
    cache = CACHE / "yc_all.json"
    if cache.exists():
        data = json.loads(cache.read_text(encoding="utf-8"))
    else:
        data = None
        for attempt in range(1, 4):
            try:
                r = requests.get("https://yc-oss.github.io/api/companies/all.json", headers={"User-Agent": UA}, timeout=90)
                r.raise_for_status(); data = r.json(); break
            except requests.RequestException as e:
                print(f"[yc] attempt {attempt}/3 failed: {type(e).__name__}"); time.sleep(5 * attempt)
        if data is None:
            print("[yc] failed, skipping"); return []
        cache.write_text(json.dumps(data), encoding="utf-8")
    rows = []
    for c in data:
        where = " ".join([str(c.get("all_locations") or ""), " ".join(map(str, c.get("regions") or []))])
        if not INDIA.search(where) or not c.get("website") or c.get("status") == "Inactive": continue
        site = c["website"]
        rows.append({"name": c.get("name", ""), "domain": norm_domain(site), "website": site, "source": "yc",
                     "source_url": c.get("url") or "https://www.ycombinator.com/companies", "founder_hint": "",
                     "email_hint": "", "city": (c.get("all_locations") or "")[:60], "domain_status": "ok", "india_hint": "yes",
                     "note": f"batch={c.get('batch','')}; hiring={'yes' if c.get('isHiring') else 'no'}; team={c.get('team_size','')}; {c.get('one_liner','')}"[:200]})
    print(f"[yc] {len(rows)} India-linked companies of {len(data)}")
    return rows


def seed_hn(threads=2):
    h = {"User-Agent": UA}
    hits = requests.get("https://hn.algolia.com/api/v1/search_by_date", headers=h, timeout=30,
                        params={"query": "Ask HN: Who is hiring?", "tags": "story,author_whoishiring",
                                "hitsPerPage": 8}).json()["hits"]
    stories = [x for x in hits if "who is hiring" in x["title"].lower()][:threads]
    rows = []
    for s in stories:
        item = requests.get(f"https://hn.algolia.com/api/v1/items/{s['objectID']}", headers=h, timeout=60).json()
        for c in item.get("children", []):
            html = c.get("text") or ""
            tree = HTMLParser(html); plain = tree.text(separator="\n")
            if not INDIA.search(plain[:300]): continue       # India must be in the header line, not "remote worldwide"
            name = plain.split("\n")[0].split("|")[0].strip()[:80]
            links = [a.attributes.get("href") for a in tree.css("a") if a.attributes.get("href")]
            emails = sorted(find_emails(plain))
            site = next((l for l in links if l.startswith("http") and not blocked(norm_domain(l))
                         and "ycombinator" not in l), "")
            if not site and emails and not blocked(registrable(emails[0].split("@")[1])):
                site = "https://" + registrable(emails[0].split("@")[1])
            if not site: continue
            rows.append({"name": name, "domain": norm_domain(site), "website": site, "source": "hn_hiring",
                         "source_url": f"https://news.ycombinator.com/item?id={c['id']}", "founder_hint": "",
                         "email_hint": ";".join(emails), "city": "", "domain_status": "ok"})
        time.sleep(1)
    return rows


def page_name(tree, slug):
    t = ""
    for sel in ('meta[property="og:title"]', 'meta[name="twitter:title"]'):
        m = tree.css_first(sel)
        if m and m.attributes.get("content"): t = m.attributes["content"]; break
    if not t:
        h = tree.css_first("h1") or tree.css_first("title")
        t = h.text(strip=True) if h else ""
    t = re.split(r"\s[|\u2013\u2014-]\s", t)[0].strip()
    return t or slug.replace("-", " ").title()


def company_link(tree, base, vc_dom):
    """first outbound link that looks like the company's own site (prefers 'Website'/'Visit' anchors)"""
    best = None
    for a in tree.css("a[href]"):
        h = up.urljoin(base, a.attributes["href"])
        if not h.startswith("http"): continue
        d = norm_domain(h)
        if d == vc_dom or blocked(d): continue
        if re.search(r"website|visit|www|\.(com|in|ai|io|co)\b", a.text(strip=True), re.I): return h
        best = best or h
    return best


def sitemap_details(f, url, vc_dom):
    """JS-rendered listing? Company detail URLs are often still in sitemap.xml."""
    p = up.urlparse(url); base = f"{p.scheme}://{p.netloc}"
    txt = f.get(base + "/robots.txt") or ""
    todo = [l.split(":", 1)[1].strip() for l in txt.splitlines() if l.lower().startswith("sitemap:")] or [base + "/sitemap.xml"]
    seen, locs = set(), []
    while todo and len(seen) < 8:
        sm = todo.pop(0)
        if sm in seen: continue
        seen.add(sm); xml = f.get(sm)
        if not xml: continue
        for loc in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", xml):
            if loc.endswith(".xml") or "sitemap" in loc: todo.append(loc)
            elif DETAIL_RE.search(up.urlparse(loc).path) and loc.rstrip("/") != url.rstrip("/"): locs.append(loc)
    return list(dict.fromkeys(locs))


def seed_portfolios(f, only=None, cap=200):
    rows = []
    for vc, url in PORTFOLIOS.items():
        if only and vc not in only: continue
        html = f.get(url)
        if not html:
            print(f"[skip] {vc}: blocked by robots.txt or unreachable"); continue
        vc_dom = norm_domain(url); tree = HTMLParser(html)
        direct, details = [], []
        for a in tree.css("a[href]"):
            href = up.urljoin(url, a.attributes["href"]).split("#")[0]
            if not href.startswith("http"): continue
            label = (a.text(strip=True) or (a.css_first("img").attributes.get("alt", "") if a.css_first("img") else "")).strip()
            d = norm_domain(href)
            if d == vc_dom:
                if DETAIL_RE.search(up.urlparse(href).path) and href.rstrip("/") != url.rstrip("/") and href not in details:
                    details.append(href)
            elif not blocked(d) and not NAV_LABEL.match(label):
                direct.append((label, href))
        if len(details) + len(direct) < 5:
            sm = sitemap_details(f, url, vc_dom)
            print(f"[{vc}] listing static HTML has {len(details)+len(direct)} links -> sitemap gave {len(sm)}")
            details += [x for x in sm if x not in details]
        if details:                                  # detail pages carry the real name (+ website link if any)
            print(f"[{vc}] following {min(len(details), cap)} of {len(details)} detail pages (~{min(len(details), cap) * 3 // 60} min)")
            for h in details[:cap]:
                page = f.get(h)
                if not page: continue
                t = HTMLParser(page); slug = h.rstrip("/").rsplit("/", 1)[-1]
                site = company_link(t, h, vc_dom); nm = page_name(t, slug)
                t.strip_tags(["script", "style"])                       # ignore embedded JSON when checking for India
                hint = "yes" if INDIA.search(t.text(separator=" ")) else ""
                rows.append({"name": nm, "domain": norm_domain(site) if site else "", "india_hint": hint,
                             "website": site or "", "source": f"vc:{vc}", "source_url": h, "founder_hint": "",
                             "email_hint": "", "city": "", "domain_status": "ok" if site else "needs_domain"})
        else:
            for label, href in direct:
                rows.append({"name": label[:80] or norm_domain(href), "domain": norm_domain(href), "website": href,
                             "source": f"vc:{vc}", "source_url": url, "founder_hint": "", "email_hint": "",
                             "city": "", "domain_status": "ok"})
        print(f"[{vc}] {sum(1 for r in rows if r['source'] == 'vc:' + vc)} companies")
    return rows


def merge(rows):
    merged = {}
    for r in rows:
        key = r["domain"] or "name:" + re.sub(r"\W+", "", r["name"].lower())
        m = merged.get(key)
        if m is None:
            r["_src"] = set(r["source"].split("|")); merged[key] = r; continue
        m["_src"].update(r["source"].split("|"))
        for k in ("founder_hint", "email_hint"):
            if r[k] and r[k] not in m[k]: m[k] = (m[k] + ";" + r[k]).strip(";")
    for m in merged.values(): m["source"] = "|".join(sorted(m.pop("_src")))
    return list(merged.values())


def cmd_seed(args):
    f = Fetcher(); rows = []
    if "wikidata" in args.sources: rows += seed_wikidata()
    if "yc" in args.sources: rows += seed_yc()
    if "hn" in args.sources: rows += seed_hn()
    if "portfolios" in args.sources: rows += seed_portfolios(f, args.only, args.max_per_vc)
    cur = OUT / "companies.csv"
    if cur.exists():                                           # always keep a backup before touching it
        import shutil; shutil.copy(cur, OUT / "companies.bak.csv")
    if args.append and cur.exists():                           # keep earlier results, add new ones
        old = [r for r in csv.DictReader(open(cur, encoding="utf-8"))
               if not (blocked(r["domain"]) or NAV_LABEL.match(r["name"].strip()))]   # drop nav/junk rows from old runs
        for r in old: r.setdefault("domain_status", "ok")
        print(f"[append] kept {len(old)} old rows")
        rows = old + rows
    out = merge(rows)
    write_csv(OUT / "companies.csv", out, FIELDS)
    f.save_audit()
    print(f"{len(out)} unique rows ({sum(1 for r in out if not r['domain'])} still need a domain) -> data/companies.csv")


def cmd_inspect(args):
    """Why did a VC page give few links? Prints what the static HTML contains."""
    f = Fetcher(); html = f.get(args.url)
    if not html: print("blocked by robots.txt or fetch failed"); return
    t = HTMLParser(html); host = norm_domain(args.url)
    hrefs = [up.urljoin(args.url, a.attributes["href"]) for a in t.css("a[href]")]
    ext = [h for h in hrefs if h.startswith("http") and norm_domain(h) != host and not blocked(norm_domain(h))]
    det = [h for h in hrefs if DETAIL_RE.search(up.urlparse(h).path)]
    print(f"bytes={len(html)} anchors={len(hrefs)} external_non_social={len(ext)} detail_like={len(det)} imgs={len(t.css('img'))}")
    print("__NEXT_DATA__:", "__NEXT_DATA__" in html, "| ld+json blocks:", len(t.css('script[type="application/ld+json"]')),
          "| webflow:", "webflow" in html.lower(), "| nuxt:", "__NUXT__" in html)
    print("script srcs:", [s.attributes.get("src") for s in t.css("script[src]")][:8])
    print("api-looking strings:", list(dict.fromkeys(re.findall(r"""["'](https?://[^"'\s]+(?:api|graphql|\.json)[^"'\s]*|/api/[^"'\s]+)["']""", html)))[:10])
    sm = sitemap_details(f, args.url, host)
    print(f"sitemap detail urls: {len(sm)}", sm[:5])
    f.save_audit()


NAME_STOP = re.compile(r"\b(pvt|private|ltd|limited|technologies|technology|labs|inc|ai|co)\b\.?", re.I)
def cand_slugs(name):
    words = re.findall(r"[a-z0-9]+", NAME_STOP.sub("", re.sub(r"\(.*?\)", "", name)).lower())
    return list(dict.fromkeys(filter(None, ["".join(words), "-".join(words) if len(words) > 1 else ""])))


def cmd_resolve(args):
    """Rows with no domain (e.g. 3one4 detail pages w/o website link): guess <name>.<tld>, accept only on name match."""
    f = Fetcher(); rows = list(csv.DictReader(open(OUT / "companies.csv", encoding="utf-8")))
    todo = [r for r in rows if not r["domain"]][:args.limit]
    for i, r in enumerate(todo, 1):
        key = re.sub(r"[^a-z0-9]", "", NAME_STOP.sub("", r["name"].lower()))
        hit = None
        for sl in cand_slugs(r["name"]):
            for tld in ("com", "in", "ai", "io", "co", "co.in", "app"):
                cand = f"{sl}.{tld}"; html = f.get(f"https://{cand}/", timeout=6)
                if not html: continue
                t = HTMLParser(html)
                head = " ".join(x.text(strip=True) for x in (t.css_first("title"), t.css_first("h1")) if x)
                og = t.css_first('meta[property="og:site_name"]')
                head += " " + (og.attributes.get("content", "") if og else "")
                if key and key in re.sub(r"[^a-z0-9]", "", head.lower()): hit = cand; break
            if hit: break
        if hit: r.update(domain=hit, website=f"https://{hit}", domain_status="guessed_verify")
        print(f"[{i}/{len(todo)}] {r['name']} -> {hit or 'not found'}")
    out = merge(rows)
    write_csv(OUT / "companies.csv", out, FIELDS); f.save_audit()


# ---------------------------------------------------------------- CURATE (selection rubric)
BAD_NAME = re.compile(r"university|college|vidyalaya|mahavidyalaya|institute|school of|hospital|ministry|"
                      r"^location:|division is hiring", re.I)


def clean_name(name, domain):
    name = re.split(r"\s+(is hiring|are hiring|\|)", name)[0].strip()
    stem = domain.split(".")[0] if domain else ""
    if "." in name and " " not in name and stem and name.lower().replace("www.", "").startswith(stem):
        return stem.replace("-", " ").title(), True       # name was just a domain -> readable guess
    return name, False


def score_company(r):
    """Transparent 0-100 rubric. Every point is traceable in the 'why' column (goes into the methodology doc)."""
    src = set(r["source"].split("|")); note = r.get("note", ""); why = []; pts = 0
    first_loc = (r["city"] or "").split(";")[0]
    if "wikidata" in src: ip = 15; tag = "India (Wikidata; startup-ness unverified)"
    elif "yc" in src and INDIA.search(first_loc): ip = 25; tag = "India HQ (YC)"
    elif "yc" in src: ip = 10; tag = "India office (YC)"
    elif "hn_hiring" in src: ip = 20; tag = "India in HN header"
    elif r.get("india_hint") == "yes": ip = 15; tag = "India mentioned on VC page"
    else: ip = 5; tag = "India unverified"
    pts += ip; why.append(f"{tag}+{ip}")
    vcs = [x for x in src if x.startswith("vc:")]
    if vcs: pts += min(30, 15 * len(vcs)); why.append(f"VC-backed({','.join(v[3:] for v in vcs)})+{min(30, 15*len(vcs))}")
    if "yc" in src: pts += 14; why.append("YC+14")
    hiring = "hiring=yes" in note or "hn_hiring" in src
    if hiring: pts += 15; why.append("hiring+15")
    m = re.search(r"team=(\d+)", note); team = int(m.group(1)) if m else None
    if team is not None:
        t = 10 if 5 <= team <= 200 else 5 if 200 < team <= 1000 else 0
        if t: pts += t; why.append(f"team{team}+{t}")
    m = re.search(r"batch=\D*(\d{4})", note)
    if m:
        y = int(m.group(1)); b = 10 if y >= 2021 else 6 if y >= 2017 else 0
        if b: pts += b; why.append(f"batch{y}+{b}")
    if r["founder_hint"]: pts += 5; why.append("founder known+5")
    if r["email_hint"]: pts += 5; why.append("public email+5")
    if r["domain"]: pts += 3
    return min(pts, 100), "; ".join(why), hiring, team


def cmd_curate(args):
    rows = list(csv.DictReader(open(args.input, encoding="utf-8")))
    keep, rej = [], []
    for r in rows:
        name, guessed = clean_name(r["name"], r["domain"])
        reason = None
        if not r["domain"]: reason = "no domain yet (run resolve)"
        elif blocked(r["domain"]) or r["domain"].startswith(("jobs.", "privacy.")): reason = "not a company site"
        elif NAV_LABEL.match(r["name"].strip()): reason = "navigation link, not a company"
        elif BAD_NAME.search(r["name"]): reason = "not a startup (institution / job post text)"
        if reason: rej.append(dict(r, reject_reason=reason)); continue
        r = dict(r, name=name, name_guessed="yes" if guessed else "")
        r["source"] = "|".join(dict.fromkeys(r["source"].split("|")))
        r["score"], r["why"], hiring, team = score_company(r)
        r["hiring"] = "yes" if hiring else ""; r["team"] = team if team is not None else ""
        keep.append(r)
    keep.sort(key=lambda x: (-x["score"], x["hiring"] != "yes", x["name"].lower()))
    seen, dedup = set(), []
    for r in keep:                                        # same company listed under several domains/sources
        k = re.sub(r"\W+", "", r["name"].lower())
        if k in seen: rej.append(dict(r, reject_reason="duplicate name")); continue
        seen.add(k); dedup.append(r)
    keep = dedup
    cap = max(1, int(args.top * args.max_share)); used = defaultdict(int); out = []
    for r in keep:                                        # diversity: no single source floods the shortlist
        prim = "yc" if "yc" in r["source"] else r["source"].split("|")[0]
        if len(out) < args.top and used[prim] < cap: used[prim] += 1; out.append(r)
        else: rej.append(dict(r, reject_reason="below cut / source cap"))
    for i, r in enumerate(out, 1): r["rank"] = i
    cols = ["rank", "score", "name", "domain", "website", "city", "source", "hiring", "team", "founder_hint",
            "email_hint", "note", "why", "name_guessed", "source_url", "india_hint"]
    write_csv(OUT / "shortlist.csv", out, cols)
    write_csv(OUT / "rejected.csv", rej, list(rows[0].keys()) + ["reject_reason"])
    print(f"{len(rows)} in -> {len(out)} shortlisted, {len(rej)} rejected (see data/rejected.csv)")
    print("by primary source:", dict(used))


# ---------------------------------------------------------------- ENRICH
def founders_from_html(tree, text):
    found = {}
    for sc in tree.css('script[type="application/ld+json"]'):   # structured data first
        try: data = json.loads(sc.text())
        except ValueError: continue
        stack = [data]
        while stack:
            x = stack.pop()
            if isinstance(x, list): stack += x
            elif isinstance(x, dict):
                for k in ("founder", "founders"):
                    for p in ([x[k]] if isinstance(x.get(k), dict) else x.get(k, []) if isinstance(x.get(k), list) else []):
                        if isinstance(p, dict) and p.get("name"): found[p["name"]] = "Founder (JSON-LD)"
                stack += [v for v in x.values() if isinstance(v, (dict, list))]
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    for i, l in enumerate(lines):                                  # heuristic: card layouts
        m = INLINE_RE.match(l)
        if m: found[m["n"]] = m["r"][:60]; continue
        if len(l) < 60 and ROLE_RE.search(l):
            for cand in (lines[i - 1] if i else "", lines[i + 1] if i + 1 < len(lines) else ""):
                if NAME_RE.match(cand): found[cand] = l; break
    return found


def pattern_of(local, first, last):
    f, l = first.lower(), last.lower()
    c = {"first": f, "first.last": f"{f}.{l}", "firstlast": f + l, "f.last": f"{f[0]}.{l}", "flast": f[0] + l,
         "first.l": f"{f}.{l[0]}", "firstl": f + l[0], "last": l, "first_last": f"{f}_{l}"}
    return next((k for k, v in c.items() if local.lower() == v), None)


def cmd_enrich(args):
    f = Fetcher()
    companies = [c for c in csv.DictReader(open(args.input, encoding="utf-8")) if c["domain"]][:args.limit]
    founders_out, emails_out, patterns_out, signals_out = [], [], [], []
    for co in companies:
        dom, base = co["domain"], f"https://{co['domain']}"
        fnd, mails, alltext, pages = {}, {}, "", 0
        for n in filter(None, co["founder_hint"].split(";")): fnd[n] = ("Founder (wikidata)", co["source_url"])
        for e in filter(None, co["email_hint"].split(";")): mails[e] = co["source_url"]
        for path in PATHS:
            url = base + path; html = f.get(url)
            if not html: continue
            if path.endswith("security.txt"):
                for e in find_emails(html): mails.setdefault(e, url)
                continue
            tree = HTMLParser(html); text = tree.text(separator="\n"); alltext += "\n" + text; pages += 1
            for e in find_emails(text): mails.setdefault(e, url)
            for a in tree.css('a[href^="mailto:"]'):
                for e in find_emails(a.attributes["href"][7:].split("?")[0]): mails.setdefault(e, url)
            if path in FOUNDER_PATHS:
                for n, r in founders_from_html(tree, text).items(): fnd.setdefault(n, (r, url))
        for n, (r, u) in fnd.items():
            founders_out.append({"company": co["name"], "domain": dom, "founder": n, "role": r,
                                 "source_url": u, "needs_review": "yes"})
        for e, u in mails.items():
            local, edom = e.split("@")
            kind = "role" if local in ROLE_LOCALS else "personal"
            emails_out.append({"company": co["name"], "domain": dom, "email": e, "type": kind,
                               "same_domain": edom.endswith(dom), "source_url": u, "found_at": now()})
            if kind == "personal" and edom.endswith(dom):          # learn the domain's email format
                for n in fnd:
                    parts = n.split()
                    if len(parts) >= 2 and (p := pattern_of(local, parts[0], parts[-1])):
                        patterns_out.append({"domain": dom, "pattern": p, "evidence_url": u, "founder": n})
        hits = len(INDIA.findall(alltext))
        signals_out.append({"domain": dom, "pages_fetched": pages, "india_mentions": hits,
                            "has_plus91": "+91" in alltext, "has_pvt_ltd": bool(re.search(r"pvt\.? ?ltd|private limited", alltext, re.I)),
                            "india_likely": hits >= 2 or "+91" in alltext or bool(re.search(r"pvt\.? ?ltd|private limited", alltext, re.I))})
        print(f"{dom}: {len(fnd)} founders, {len(mails)} emails, india_mentions={hits}")
    write_csv(OUT / "founders.csv", founders_out, ["company", "domain", "founder", "role", "source_url", "needs_review"])
    write_csv(OUT / "emails.csv", emails_out, ["company", "domain", "email", "type", "same_domain", "source_url", "found_at"])
    write_csv(OUT / "patterns.csv", patterns_out, ["domain", "pattern", "evidence_url", "founder"])
    write_csv(OUT / "company_signals.csv", signals_out, ["domain", "pages_fetched", "india_mentions", "has_plus91", "has_pvt_ltd", "india_likely"])
    f.save_audit()


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    sd = sub.add_parser("seed")
    sd.add_argument("--sources", nargs="+", default=["yc", "hn", "portfolios"], help="wikidata is optional now")
    sd.add_argument("--only", nargs="+", help="only these VC keys, e.g. --only accel blume")
    sd.add_argument("--max-per-vc", type=int, default=200, help="max detail pages to follow per VC")
    sd.add_argument("--append", action="store_true", help="merge into existing data/companies.csv")
    sd.add_argument("--follow", action="store_true", help=argparse.SUPPRESS)   # kept for old command lines
    ins = sub.add_parser("inspect"); ins.add_argument("url")
    rs = sub.add_parser("resolve"); rs.add_argument("--limit", type=int, default=100)
    en = sub.add_parser("enrich"); en.add_argument("--limit", type=int, default=150)
    en.add_argument("--input", default="data/shortlist.csv", help="CSV with a domain column (default: the curated shortlist)")
    cu = sub.add_parser("curate"); cu.add_argument("--input", default="data/companies.csv")
    cu.add_argument("--top", type=int, default=150); cu.add_argument("--max-share", type=float, default=0.4)
    a = ap.parse_args()
    {"seed": cmd_seed, "inspect": cmd_inspect, "resolve": cmd_resolve, "curate": cmd_curate, "enrich": cmd_enrich}[a.cmd](a)


if __name__ == "__main__":
    main()