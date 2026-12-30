"""Compare direct configuration coverage on the same offline snapshot and cohort."""
import json
from pathlib import Path
import re
import sys
from field_health import records


def key(s):
    return re.sub(r"[-_\s]", "", re.sub(r"(\d)_(?=\d)",r"\1.",s.lower()))


def audit(data):
    plans = records()["plans"]
    cohort = {key(p["model"]):p["model"] for p in plans}
    hardware = ("A2","A3","950DT","950PR")
    before = set()
    for doc in data["knowledge"]["library"]["docs"]:
        name = cohort.get(key(doc["name"]))
        if not name:
            continue
        for ex in doc.get("examples", []):
            for device in hardware:
                if re.search(r"\b"+device+r"\b",ex.get("tab",""),re.I) and ex.get("line"):
                    before.add((name,device,"vLLM Ascend"))
    for row in data["knowledge"]["motor"]["rows"]:
        name=cohort.get(key(row["name"]))
        if name and row["device"] in hardware and row.get("url"):
            before.add((name,row["device"],"MindIE Motor"))
    # Round six fixed baseline includes the 22 reviewed plans, plus direct templates.
    before |= {(p["model"],p["device"],p["engine"]) for p in plans if not p["id"].startswith("cook-")}
    after=before | {(p["model"],p["device"],p["engine"]) for p in plans}
    print("model | before | after | total")
    for name in cohort.values():
        print(name,sum(r[0]==name for r in before),sum(r[0]==name for r in after),12)
    print("all",len(before),len(after),len(cohort)*len(hardware)*3)
    return before,after


if __name__=="__main__":
    html=Path(sys.argv[1]).read_text(encoding="utf8")
    data=json.JSONDecoder().raw_decode(html.split("window.NEWS_DATA = ",1)[1])[0]
    audit(data)
