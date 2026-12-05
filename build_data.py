"""Export public listing fields from the tracker workbook to data/listings.json.
Personal columns (status, applied dates, contacts, notes) are never exported."""
import zipfile, re, csv, json, datetime, sys
import xml.etree.ElementTree as ET
SRC = "../internship-tracker/Internship_Tracker_v6.xlsx"
CHK = "../internship-tracker/link_check_2026-11-25.csv"
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
def iso(v):
    try: return (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(v)))).isoformat()
    except (TypeError, ValueError): return None
import os
if not os.path.exists(SRC):
    out = json.load(open("data/curated.json"))
    z = None
else:
    z = zipfile.ZipFile(SRC)
if z is not None:
    root = ET.fromstring(z.read("xl/worksheets/sheet2.xml"))
    rows = []
    for row in root.iter(M + "row"):
        d = {}
        for c in row.findall(M + "c"):
            col = re.match("[A-Z]+", c.get("r")).group()
            v = c.find(M + "v")
            t = "".join(x.text or "" for x in c.iter(M + "t")) or (v.text if v is not None else "")
            d[col] = t
        rows.append(d)
    rows = rows[1:]
    status = {}
    with open(CHK, newline="") as f:
        for r in csv.DictReader(f):
            status[(r["Company"], r["Programme"])] = (r["HTTP"], r["Result"])
    out = []
    for d in rows:
        if not d.get("C") or not d.get("T", "").startswith("http"): continue
        http, res = status.get((d["C"], d.get("D", "")), ("", ""))
        if http == "404": continue  # dead link: not published
        out.append({
            "type": d.get("A", ""), "category": d.get("B", "") or ("Spring Week" if d.get("A","")=="Spring Week" else ""), "company": d["C"],
            "programme": d.get("D", ""), "eligibility": d.get("E", "").replace("Year Restricted", "Penultimate/Final Year Required"),
            "opens": iso(d.get("F")), "closes": iso(d.get("G")),
            "visa": d.get("I", ""), "url": d["T"],
            "linkCheck": "possibly closed" if res.startswith("CLOSED") else ("ok" if res.startswith("LIVE") else "unchecked"),
        })
    json.dump(out, open("data/curated.json", "w"), indent=1)
# Merge live feed (discover.py). A company with live postings replaces its generic tracker rows.
NAMES = {"janestreet": "Jane Street", "point72": "Point72", "virtu": "Virtu Financial", "graphcore": "Graphcore",
         "databricks": "Databricks", "deliveroo": "Deliveroo", "stripe": "Stripe", "figma": "Figma", "palantir": "Palantir",
         "axontalentcommunity": "Axon", "capstoneinvestmentadvisors": "Capstone", "grahamcapitalmanagement": "Graham Capital Management"}
try:
    disc = json.load(open("data/discovered.json"))["listings"]
except FileNotFoundError:
    disc = []
for d in disc:
    slug = d["source"].split(":")[1]
    d["company"] = NAMES.get(slug, slug.title())
    d.pop("source")
live = {d["company"].lower() for d in disc}
out = [x for x in out if x["company"].lower() not in live] + disc
# Hand-verified entries (official pages), kept in data/manual.json
manual = json.load(open("data/manual.json"))
have = {(x["company"].lower(), x["url"]) for x in out}
out += [m for m in manual if (m["company"].lower(), m["url"]) not in have]
import re as _re
def start_of(x):
    t = (x["programme"] + " " + x["type"]).lower()
    if "2028" in t: return "2028"
    if _re.search(r"summer|autumn|fall|winter|placement|industrial|year in industry", t) and not _re.search(r"spring|insight", t): return "later"
    if x["type"] == "Spring Week" or _re.search(r"spring|insight|\b(jan|feb|mar|apr)[a-z]*\b", t): return "early"
    if _re.search(r"summer|\b(jun|jul|aug|sep)[a-z]*\b|autumn|fall|winter|\boct|\bnov|\bdec|placement|industrial|year in industry|2027", t) or x["type"] == "Summer Internship": return "later"
    return "unknown"
for x in out:
    x["start"] = start_of(x)
    _t = x["programme"] + " " + x.get("location", "")
    x["region"] = "Ireland" if (_re.search(r"\b(dublin|cork|galway)\b", _t, _re.I) or (_re.search(r"\bireland\b", _t, _re.I) and not _re.search(r"\b(uk|northern ireland|belfast)\b", _t, _re.I))) else "UK"
out.sort(key=lambda x: (x["closes"] is None, x["closes"] or "", x["company"]))
json.dump({"updated": datetime.date.today().isoformat(), "listings": out}, open("data/listings.json", "w"), indent=1)
print(len(out), "listings (", len(disc), "live-feed );", sum(1 for x in out if x["closes"]), "with closing date")
