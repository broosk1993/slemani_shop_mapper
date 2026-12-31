#!/usr/bin/env python3
"""May this new claim start without waiting for Rawaz? Prints "ok=yes" or "ok=no" for prepare_section.yml; the reason goes to the log.
Yes only if: the person is on the list TRUSTED (GitHub user numbers, because names can change hands), the section is blue ("ready") and free,
and the person has no other section still being prepared. Everything else waits for the label "approved", as before."""
import json, os, re, subprocess, sys

def decide(no, user, number, sections, issues, trusted):
    if str(user) not in trusted: return "not on the list"
    s = next((s for s in sections if s["id"] == no), None)
    if not s: return "no such section"
    if s.get("state") or s.get("e") != "ready": return "not a free blue section"
    for i in issues:
        if i["number"] == number or i.get("pull_request"): continue
        m = re.match(r"Section (\d{3})\b", i["title"] or ""); labels = {l["name"] for l in i["labels"]}
        if not m: continue
        if m[1] == no and (i["state"] == "open" or i.get("state_reason") == "completed"): return f"already claimed in #{i['number']}"
        if i["state"] == "open" and "prepared" not in labels and i["user"]["id"] == int(user): return f"#{i['number']} of the same person isn't handed in yet"
    return ""

if __name__ == "__main__":
    E = os.environ; m = re.match(r"Section (\d{3})\b", E["TITLE"])
    if not m: why = "no section number"
    else:
        out = subprocess.run(["gh", "api", "--paginate", f"repos/{E['GITHUB_REPOSITORY']}/issues?state=all&labels=claim&per_page=100", "--jq", ".[]"], check=True, capture_output=True, text=True).stdout
        why = decide(m[1], E["USER_ID"], int(E["ISSUE"]), json.load(open("sections.json"))["sections"], [json.loads(l) for l in out.splitlines()], E["TRUSTED"].split())
    print("ok=" + ("no" if why else "yes")); print("Waits for Rawaz: " + why if why else "Approved automatically", file=sys.stderr)
