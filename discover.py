"""Pull UK internship / placement / spring-week postings from public Greenhouse and Lever feeds.
No keys, no scraping of HTML. Usage: python3 discover.py [--probe]  (probe = report which slugs exist)"""
import json, re, subprocess, sys, datetime
GH = "https://boards-api.greenhouse.io/v1/boards/%s/jobs"
LV = "https://api.lever.co/v0/postings/%s?mode=json"
AB = "https://api.ashbyhq.com/posting-api/job-board/%s"
UA = {"User-Agent": "early-careers-board/0.1"}
ROLE = re.compile(r"\b(intern(ship)?s?|placement|spring (week|insight)|insight (week|day|programme)|industrial year|year in industry|sandwich)\b", re.I)
NOT_ROLE = re.compile(r"\b(internal|international|internet)\b", re.I)
UK = re.compile(r"\b(uk|united kingdom|england|scotland|wales|london|manchester|edinburgh|cambridge|oxford|bristol|leeds|birmingham|glasgow|belfast|cardiff|reading|remote.*(uk|europe|emea))\b", re.I)
def get(url):
    r = subprocess.run(["curl", "-sS", "-m", "40", "--retry", "2", "-A", UA["User-Agent"], "-w", "\n%{http_code}", url], capture_output=True, text=True, errors="replace")
    body, _, code = r.stdout.rpartition("\n")
    if code != "200": return None
    try: return json.loads(body)
    except ValueError: return None
def keep(title, loc):
    return bool(ROLE.search(title)) and not (NOT_ROLE.search(title) and not re.search(r"\bintern(ship)?s?\b", title, re.I)) and bool(UK.search(loc or ""))
def kind(title):
    return "Spring Week" if re.search(r"spring|insight", title, re.I) else "Summer Internship"
def category(title):
    t = title.lower()
    if re.search(r"machine learning|\bml\b|\bai\b|data scien|research", t): return "AI and Machine Learning"
    if re.search(r"quant", t): return "Quant Developer"
    if re.search(r"software|engineer|developer|backend|frontend|full.?stack|devops|security|platform", t): return "Software Engineering"
    return "Other"
def run(companies, probe=False):
    try: prev = json.load(open("data/discovered.json"))["listings"]
    except (OSError, ValueError): prev = []
    found, ok = [], []
    for c in companies:
        src = c["ats"] + ":" + c["slug"]
        url = {"gh": GH, "lv": LV, "ab": AB}[c["ats"]] % c["slug"]
        data = get(url)
        if data is None:
            found += [p for p in prev if p.get("source") == src]  # fetch failed: keep last known postings
            continue
        ok.append(c["slug"])
        jobs = data.get("jobs", []) if c["ats"] in ("gh", "ab") else data
        for j in jobs:
            if c["ats"] == "gh": title, loc, link = j["title"], (j.get("location") or {}).get("name", ""), j["absolute_url"]
            elif c["ats"] == "ab":
                if not j.get("isListed", True): continue
                title, link = j["title"], j["jobUrl"]
                loc = "; ".join([j.get("location") or ""] + [(x.get("location") if isinstance(x, dict) else str(x)) or "" for x in j.get("secondaryLocations") or []])
            else: title, loc, link = j["text"], (j.get("categories") or {}).get("location", ""), j["hostedUrl"]
            if keep(title, loc):
                found.append({"type": kind(title), "category": category(title), "company": c["name"], "programme": title,
                              "eligibility": "", "opens": None, "closes": None, "visa": "", "url": link, "linkCheck": "ok",
                              "location": loc, "source": src})
    return found, ok
if __name__ == "__main__":
    cos = json.load(open("data/companies.json"))
    found, ok = run(cos)
    print(len(ok), "of", len(cos), "boards reachable;", len(found), "UK intern/placement/spring postings")
    if "--probe" in sys.argv: print("missing:", [c["slug"] for c in cos if c["slug"] not in ok])
    json.dump({"fetched": datetime.date.today().isoformat(), "listings": found}, open("data/discovered.json", "w"), indent=1)
