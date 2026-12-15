"""Add a real-world AI usage score per job from Microsoft's "Working with AI" data (CC BY 4.0).
Score = job's mean AI applicability score, scaled so 100 = the highest of all 785 US occupations
(Interpreters and Translators). MEDIAN = the median US occupation on the same scale."""
import csv, json, re, bisect
root = __import__("pathlib").Path(__file__).parent
rows = list(csv.DictReader(open(root / "ms_ai_applicability_scores.csv")))
by_title = {r["title"]: float(r["ai_applicability_score"]) for r in rows}
by_soc = {r["SOC Code"]: float(r["ai_applicability_score"]) for r in rows}
# O*NET sub-occupations -> their 2018 SOC detailed parent
PARENT = {
 "Automotive Engineers": "17-2141", "Baristas": "35-3023", "Biologists": "19-1029", "Blockchain Engineers": "15-1299",
 "Business Intelligence Analysts": "15-2051", "Chief Sustainability Officers": "11-1011", "Computer Systems Engineers/Architects": "15-1299",
 "Data Warehousing Specialists": "15-1243", "Energy Engineers, Except Wind and Solar": "17-2199", "Financial Quantitative Analysts": "13-2099",
 "Home Health Aides": "31-1120", "Personal Care Aides": "31-1120", "Information Technology Project Managers": "15-1299",
 "Medical and Clinical Laboratory Technicians": "29-2010", "Mental Health Counselors": "21-1018", "Online Merchants": "13-1199",
 "Purchasing Agents, Except Wholesale, Retail, and Farm Products": "13-1020", "Robotics Engineers": "17-2199",
 "Search Marketing Strategists": "13-1161", "Security Managers": "11-3013", "Solar Energy Systems Engineers": "17-2199",
 "Sustainability Specialists": "13-1199", "Team Assemblers": "51-2090", "Wind Energy Engineers": "17-2199",
}
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
nt = {norm(k): v for k, v in by_title.items()}
allv = sorted(by_soc.values())
TOP = allv[-1]
MEDIAN = round(100 * allv[len(allv) // 2] / TOP)
def pct(v): return round(100 * v / TOP)
D = json.load(open(root / "data.json"))
import orientation
nsoc = {norm(r["title"]): r["SOC Code"] for r in rows}
SOC_OVERRIDE = {"Team Assemblers": "51-2092"}  # O*NET has the exact code
out = []
for n, g, ai, occ in D:
    vals = [by_soc[PARENT[o]] if o in PARENT else nt[norm(o)] for o in occ]
    raw = sum(vals) / len(vals)
    socs = [SOC_OVERRIDE.get(o) or PARENT.get(o) or nsoc[norm(o)] for o in occ]
    out.append([n, g, ai, occ, pct(raw), orientation.job_score(socs), round(raw, 3)])
json.dump(out, open(root / "data2.json", "w"), ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    for r in sorted(out, key=lambda r: -r[5]): print(f"{r[5]:3d}  {r[0]}")
