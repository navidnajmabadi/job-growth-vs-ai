"""Human <-> Machine work score per job, from O*NET 29.1 Work Activities (US Dept of Labor, CC BY 4.0).
machine = max(Working with Computers, Controlling Machines and Processes)
human   = mean(Assisting and Caring for Others, Establishing and Maintaining Interpersonal Relationships,
               Performing for or Working Directly with the Public)
score   = machine - human, scaled 0-100 across all O*NET occupations (0 = most human, 100 = most machine)."""
import csv, json, re, pathlib
root = pathlib.Path(__file__).parent
v = {}
for r in csv.DictReader(open(root / "onet_work_activities_subset.csv")):
    v.setdefault(r["onet_soc"][:7], {}).setdefault(r["element"], []).append(float(r["importance_1_to_5"]))
v = {k: {e: sum(x) / len(x) for e, x in d.items()} for k, d in v.items() if len(d) == 5}
def raw(d):
    return max(d["working_with_computers"], d["controlling_machines"]) - (d["caring_for_others"] + d["interpersonal_relationships"] + d["working_with_public"]) / 3
LO, HI = min(map(raw, v.values())), max(map(raw, v.values()))
score = lambda soc: 100 * (raw(v[soc]) - LO) / (HI - LO)
# occupations with no ratings in O*NET 29.1 -> nearest rated stand-in
STAND_IN = {"13-2054": ["13-2099"], "13-1082": ["13-1199"], "29-2042": ["33-2011"], "29-2043": ["33-2011"],
            "15-1252": ["15-1253", "15-1254"], "53-3053": ["53-3052"], "53-3054": ["53-3052"], "51-2090": ["51-2092"], "13-2051": ["13-2099"]}
def job_score(socs):
    codes = [s for s in socs if s in v]  # skip unrated codes when the job has rated ones
    if not codes:
        for s in socs:
            codes += STAND_IN[s]
    return round(sum(score(c) for c in codes) / len(codes))
