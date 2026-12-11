"""Collect open EU grant topics. Run from this directory. Python standard library only."""
import datetime as dt
import json
import re
import urllib.request
import urllib.parse
from pathlib import Path
from zoneinfo import ZoneInfo
import uuid
import html

ROOT = Path(__file__).resolve().parent
API = "https://api.tech.ec.europa.eu/search-api/prod/rest/search"
PORTAL = "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/topic-details/"
THEMES = {
    "Θέατρο & παραστατικές τέχνες": r"\b(theatre|theater|performing arts|dramaturgy|scenography|dance|performance studies)\b",
    "Πολιτισμός & κληρονομιά": r"\b(cultural heritage|cultural and creative|creative industries|cultural diversity|culture|museums?|archives?)\b",
    "Ανθρωπιστικές επιστήμες": r"\b(humanities|arts and humanities|social sciences|historical research|philosophy)\b",
    "Ψηφιακές ανθρωπιστικές επιστήμες": r"\b(digital humanities|digital heritage|digital cultural|virtual museums?|immersive cultural|digitisation|digitization)\b",
    "Εκπαίδευση & τέχνες": r"\b(arts education|cultural education|creative education|theatre education|theater education)\b",
}
QUERIES = ["theatre", "performing arts", "cultural heritage", "cultural and creative", "humanities", "digital heritage", "arts education", "creative europe", "culture", "digital humanities", "Marie Sklodowska Curie", "HORIZON-CL2", "HORIZON-ERC", "ERC", "HORIZON-MSCA", "HORIZON-INFRA", "HORIZON-WIDERA", "HORIZON-CL4 virtual worlds"]
STRONG = r"\b(theatre|theater|performing arts|dramaturgy|scenography|digital humanities|cultural heritage|cultural and creative|creative industries|digital heritage|arts education|cultural education|cultural participation|creative europe|museums?|heritage institutions)\b"
def values(m, key):
    v = m.get(key, [])
    return v if isinstance(v, list) else [v]
def first(m, key):
    return next((str(v) for v in values(m, key) if v is not None and str(v).strip()), "")
def programme_of(identifier):
    key = identifier.upper()
    if key.startswith(("HORIZON-", "ERC-")): return "Horizon Europe"
    if key.startswith("CREA-"): return "Creative Europe"
    return "Λοιπά ευρωπαϊκά προγράμματα"

def normalise(row, today):
    m = row.get("metadata", {})
    if not isinstance(m, dict): return None
    if "31094502" not in [str(v) for v in values(m, "status")]: return None
    if "1" not in [str(v) for v in values(m, "type")]: return None
    title = first(m, "title")
    identifier = first(m, "identifier") or first(m, "topicAbbreviation")
    if not title or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{3,159}", identifier): return None
    programme = programme_of(identifier)
    key = identifier.upper()
    tags = [label for label, pattern in THEMES.items() if re.search(pattern, title, re.I)]
    description = " ".join(first(m, k) for k in ("descriptionByte", "description", "summary", "keywords"))
    description = html.unescape(re.sub(r"<[^>]*>", " ", description))
    evidence = re.search(STRONG, description, re.I)
    if not tags and not evidence:
        if not (key.startswith(("HORIZON-CL2-", "HORIZON-ERC-", "ERC-", "HORIZON-MSCA-", "HORIZON-WIDERA-")) or re.search(r"\b(CREA-|MSCA|Marie Sklodowska|Marie Skłodowska|European Research Council)"," ".join([identifier,title]),re.I)):
            return None
        tags = ["Cluster 2 · Πολιτισμός & κοινωνία"] if key.startswith("HORIZON-CL2-") else ["Οριζόντιες ερευνητικές ευκαιρίες"]
        match_type = "general"
    elif tags:
        match_type = "title"
    else:
        tags = [label for label, pattern in THEMES.items() if re.search(pattern, description, re.I)] or ["Πολιτισμός & κληρονομιά"]
        match_type = "description"
    if key.startswith("HORIZON-CL2-") and "Cluster 2 · Πολιτισμός & κοινωνία" not in tags:
        tags.append("Cluster 2 · Πολιτισμός & κοινωνία")
    dates = []
    for value in values(m, "deadlineDate"):
        try: dates.append(dt.date.fromisoformat(str(value)[:10]))
        except ValueError: pass
    future = sorted(set(d for d in dates if d >= today))
    if not future: return None
    return {"id":identifier, "title":title, "url":PORTAL+urllib.parse.quote(identifier, safe=""), "deadline":future[0].isoformat(), "deadlines":[d.isoformat() for d in future], "source":"EU Funding & Tenders", "category":"Χρηματοδότηση", "programme":programme, "themes":tags, "status":"automatic", "match_type":match_type, "checked_on":today.isoformat()}

def search(term, page):
    query = {"bool":{"must":[{"terms":{"type":["1"]}},{"terms":{"status":["31094502"]}}]}}
    boundary = uuid.uuid4().hex
    fields = {"query":query, "languages":["en"]}
    body = "".join("--"+boundary+"\r\nContent-Disposition: form-data; name=\""+key+"\"\r\nContent-Type: application/json\r\n\r\n"+json.dumps(value)+"\r\n" for key,value in fields.items())+"--"+boundary+"\r\nContent-Disposition: form-data; name=\"displayLanguage\"\r\nContent-Type: text/plain\r\n\r\nen\r\n"+"--"+boundary+"--\r\n"
    url = API+"?"+urllib.parse.urlencode({"apiKey":"SEDIA","text":term,"pageSize":50,"pageNumber":page,"sortBy":"deadlineDate","orderBy":"DESC"})
    req = urllib.request.Request(url, data=body.encode(), headers={"Content-Type":"multipart/form-data; boundary="+boundary,"Accept":"application/json","User-Agent":"ResearchOpportunitiesPilot/0.1"})
    with urllib.request.urlopen(req,timeout=25) as response:
        obj=json.load(response)
    if not isinstance(obj.get("results"),list): raise ValueError("Unexpected API response schema")
    return obj["results"], obj.get("totalResults")

def main():
    today=dt.datetime.now(ZoneInfo("Europe/Athens")).date()
    records={}; failures=[]; successful=0; truncated=[]
    for term in QUERIES:
        try:
            for page in range(1,4):
                rows,total=search(term,page)
                for row in rows:
                    item=normalise(row,today)
                    if item: records[item["id"]]=item
                if len(rows)<50 or (isinstance(total,int) and page*50>=total): break
                if page==3: truncated.append(term)
            successful+=1
        except Exception as exc:
            failures.append(term)
            print(f"{term}: {type(exc).__name__}: {exc}")
    if not successful: raise SystemExit("All API queries failed; do not deploy an empty replacement.")
    output={"updated_on":today.isoformat(),"partial":bool(failures or truncated),"failed_queries":failures,"capped_queries":truncated,"items":sorted(records.values(),key=lambda x:(x["deadline"],x["title"]))}
    (ROOT/"opportunities.json").write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"{len(records)} candidate grants; successful queries: {successful}/{len(QUERIES)}")
if __name__=="__main__": main()
