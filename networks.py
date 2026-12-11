"""Bounded noncommercial discovery of COST Actions, subject to robots.txt."""
import datetime as dt
import json
import re
import time
import urllib.parse
import urllib.request
import urllib.error
import urllib.robotparser
from html.parser import HTMLParser
from pathlib import Path
from discover import SafeRedirect, allowed, AGENT

HOSTS={"cost.eu","www.cost.eu"}
BASE="https://www.cost.eu"
CATALOG=BASE+"/cost-actions-event/browse-actions/"
TERMS=BASE+"/legal/legal-notice/"
KEYWORDS={
    "Θέατρο & τέχνες":r"\b(theatre|theater|performing arts|dramaturgy|dance|music|arts?|artistic|literary|literature|dramatic)\b",
    "Πολιτισμός & κληρονομιά":r"\b(cultur(?:e|al)|heritage|museums?|memory|archives?|archaeology)\b",
    "Ψηφιακές ανθρωπιστικές επιστήμες":r"\b(digital humanities|virtual worlds|virtual reality|extended reality|immersive|digital heritage|digital cultural|generative ai in education|genai in education)\b",
    "Ανθρωπιστικές επιστήμες":r"\b(humanities|philosophy|multilingualism|history|historical)\b",
}
AUDIT={
"CA25169":("direct","Έρευνα μέσω της τέχνης, μνήμη και μετανάστευση"),
"CA24137":("direct","Το δίκτυο περιλαμβάνει ρητά θεατρικές σπουδές και εκπαιδευτικούς"),
"CA25117":("related","Εικονικοί κόσμοι, δημιουργικές τέχνες και εκπαίδευση"),
"CA25177":("related","GenAI στην εκπαίδευση γενικά · όχι ειδικά για θέατρο"),
"CA24129":("related","Διατήρηση έργων media art και born-digital τέχνης"),
"CA25156":("review","Συντήρηση σύγχρονης τέχνης · περιφερειακή συνάφεια"),
"CA24125":("review","Νομικά πλαίσια πολιτιστικής κληρονομιάς · περιφερειακή συνάφεια"),
"CA24119":("review","Προστασία πολιτιστικών αγαθών · περιφερειακή συνάφεια"),
}
PATTERN=re.compile(r"\b(CA\d{5})\s+(\d{2}/\d{2}/\d{4})\s*[-–—]\s*(\d{2}/\d{2}/\d{4})\s+(.+)",re.I)

class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.href=None; self.parts=[]; self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=="a":
            self.href=dict(attrs).get("href",""); self.parts=[]
        elif self.href is not None:
            self.parts.append(" ")
    def handle_data(self,data):
        if self.href is not None: self.parts.append(data)
    def handle_endtag(self,tag):
        if tag=="a" and self.href is not None:
            self.links.append((self.href," ".join("".join(self.parts).split())))
            self.href=None
        elif self.href is not None: self.parts.append(" ")

def parse_page(document,today):
    parser=Links(); parser.feed(document)
    records={}; seen=0
    for href,text in parser.links:
        url=urllib.parse.urljoin(BASE,href)
        if not allowed(url,HOSTS): continue
        path=urllib.parse.urlsplit(url).path
        if not re.fullmatch(r"/actions/CA\d{5}/?",path,re.I): continue
        m=PATTERN.search(text)
        if not m: continue
        code,start,end,title=m.groups()
        if path.strip("/").split("/")[-1].upper()!=code.upper(): continue
        try:
            a=dt.datetime.strptime(start,"%d/%m/%Y").date()
            b=dt.datetime.strptime(end,"%d/%m/%Y").date()
        except ValueError: continue
        seen+=1
        if not a<=today<=b: continue
        tags=[k for k,p in KEYWORDS.items() if re.search(p,title,re.I)]
        if re.search(r"(?i)neuro\w*rehab|radiocarbon|ARCHETime|rehabilitation|clinical|medical|biomedical|oncology",title): continue
        if not tags and code.upper()!="CA24137": continue
        if not tags: tags=["Θέατρο & τέχνες"]
        code=code.upper()
        relevance,reason=AUDIT.get(code,("review","Αυτόματη επιλογή από τίτλο · ελέγξτε το αντικείμενο"))
        if code in ("CA25117","CA25177"): tags.append("Ψηφιακή θεατρική εκπαίδευση · δυνητική εφαρμογή")
        records[code]={"id":code,"title":title[:300],"url":BASE+"/actions/"+code+"/","start":a.isoformat(),"end":b.isoformat(),"themes":tags,"source":"COST Association","relevance":relevance,"reason":reason}
    return records,seen

def get(url,limit=2_000_000):
    if not allowed(url,HOSTS): raise ValueError("Unapproved URL")
    opener=urllib.request.build_opener(SafeRedirect(HOSTS))
    req=urllib.request.Request(url,headers={"User-Agent":AGENT,"Accept":"text/html,text/plain"})
    with opener.open(req,timeout=20) as response:
        raw=response.read(limit+1)
    if len(raw)>limit: raise ValueError("Response too large")
    return raw.decode("utf-8",errors="replace")

def main():
    today=dt.datetime.now(dt.timezone.utc).date()
    records={}; pages=0; status="ok"
    try:
        robot=urllib.robotparser.RobotFileParser()
        # Fail closed if policy cannot be retrieved.
        robot.parse(get(BASE+"/robots.txt",200_000).splitlines())
        for page in range(1,4):
            path=CATALOG if page==1 else CATALOG+"page/"+str(page)+"/"
            url=path+"?country=all&limit=50&sort=DESC&sortby=cso_approval_date&status=all"
            if not robot.can_fetch(AGENT,url): raise ValueError("robots.txt disallows catalogue")
            delay=robot.crawl_delay(AGENT) or robot.crawl_delay("*") or 2
            if delay>15: raise ValueError("Crawl delay exceeds pilot budget")
            time.sleep(max(2,delay))
            found,seen=parse_page(get(url),today)
            if not seen: raise ValueError("No recognizable action records; layout may have changed")
            records.update(found); pages+=1
    except Exception as e:
        status="partial" if pages else "unavailable"
        print("COST:",type(e).__name__,str(e))
    data={"updated_on":today.isoformat(),"status":status,"pages":pages,"coverage":"bounded recent catalogue pages; not exhaustive","source":CATALOG,"items":sorted(records.values(),key=lambda x:(x["start"],x["id"]),reverse=True)}
    Path("networks.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    print("COST network results:",status,pages,len(records))
if __name__=="__main__": main()
