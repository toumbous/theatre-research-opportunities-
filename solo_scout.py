"""Independent-project discovery; never infer eligibility from a keyword alone."""
import datetime as dt
import re
import time
import urllib.parse
import urllib.robotparser
from discover import get, AGENT, CatalogueLinks, ArticleText, allowed

SOURCES = [
    ("NLnet Restack", "https://nlnet.nl/restack/", "open_source"),
    ("NLnet CodeSupply", "https://nlnet.nl/codesupply/", "open_source"),
    ("NLnet funding", "https://nlnet.nl/funding/", "open_source"),
    ("Open Technology Fund", "https://www.opentech.fund/funds/internet-freedom-fund/", "security"),
    ("Epic MegaGrants", "https://www.unrealengine.com/megagrants", "creative"),
    ("S+T+ARTS", "https://starts.eu/calls/", "creative"),
    ("Archives Portal Europe · Grants", "https://www.archivesportaleurope.net/tools/ape-grants/", "creative"),
    ("NGI · Open calls", "https://ngi.eu/opencalls", "open_source"),
    ("Ars Electronica · Open calls", "https://ars.electronica.art/en/opencalls/", "creative"),
    ("Prix Ars Electronica", "https://ars.electronica.art/prix/en/opencall/", "creative"),
    ("EMAP · Residencies", "https://call.emare.eu/", "creative"),
]
NLNET = {
    "NLnet Restack": ("NLNET-RESTACK-2027", "Ανοικτές υποδομές διαδικτύου, DevOps και αναπαραγωγιμότητα· όχι γενικές εφαρμογές GenAI.", "https://nlnet.nl/restack/faq/"),
    "NLnet CodeSupply": ("NLNET-CODESUPPLY", "Ανοικτό λογισμικό, μεταδεδομένα πακέτων, SBOM και ασφάλεια software supply chain.", "https://nlnet.nl/codesupply/"),
}
MONTHS = {m.lower(): i for i,m in enumerate(("January","February","March","April","May","June","July","August","September","October","November","December"),1)}

def nlnet_deadline(text):
    # Only explicit deadline statements; reject ambiguous dates and missing years.
    dates=set()
    for m in re.finditer(r"deadline(?: for submission)?(?: of| is|:)?\s*(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})\s*(?:st|nd|rd|th)?\s*,?\s*(20\d{2})",text,re.I):
        try: dates.add(dt.date(int(m[3]),MONTHS[m[1].lower()],int(m[2])))
        except ValueError: pass
    return next(iter(dates)) if len(dates)==1 else None

def plain_text(raw):
    parser=ArticleText()
    parser.feed(raw.decode("utf-8",errors="replace"))
    return " ".join(" ".join(parser.parts).split())

def read_source(url):
    p=urllib.parse.urlsplit(url)
    hosts={p.hostname}
    if p.hostname.startswith("www."): hosts.add(p.hostname[4:])
    else: hosts.add("www."+p.hostname)
    robots=urllib.robotparser.RobotFileParser()
    try:
        raw=get(p.scheme+"://"+p.netloc+"/robots.txt",hosts,200_000)
        robots.parse(raw.decode("utf-8",errors="replace").splitlines())
    except __import__("urllib.error",fromlist=["HTTPError"]).HTTPError as exc:
        if exc.code not in (404,410): raise
        robots.parse([])
    if not robots.can_fetch(AGENT,url): raise ValueError("robots denied")
    delay=robots.crawl_delay(AGENT) or robots.crawl_delay("*") or 2
    if delay>15: raise ValueError("long crawl delay")
    time.sleep(max(2,delay))
    return get(url,hosts),hosts

def discover_solo(today, reader=read_source):
    sources=[]; items=[]; leads=[]
    for name,url,topic in SOURCES:
        state={"name":name,"url":url,"topic":topic,"status":"unavailable"}
        try:
            raw,hosts=reader(url)
            state["status"]="review"
            if name in NLNET:
                deadline=nlnet_deadline(plain_text(raw))
                if deadline and deadline>today:
                    id,note,evidence=NLNET[name]
                    items.append({"id":id,"title":name,"url":url,"deadline":deadline.isoformat(),
                                  "application":"individual","execution":"solo_possible","kind":"grant",
                                  "amount":"5.000–50.000 €","topic":topic,"note":note,
                                  "evidence":evidence,"checked_on":today.isoformat()})
                    state["status"]="dated"
                elif deadline and deadline<today: state["status"]="past"
            else:
                parser=CatalogueLinks()
                parser.feed(raw.decode("utf-8",errors="replace"))
                seen=set()
                for href,title in parser.links:
                    link=urllib.parse.urldefrag(urllib.parse.urljoin(url,href))[0]
                    if link==url or link in seen or not allowed(link,hosts): continue
                    if not re.search(r"\b(open call|call for|apply for|funding|grants?|residenc(?:y|ies))\b",title,re.I): continue
                    seen.add(link)
                    leads.append({"title":title[:200],"url":link,"source":name,"topic":topic,"status":"review"})
                    if len(seen)>=5: break
        except Exception as exc:
            print("Solo source",name,type(exc).__name__)
        sources.append(state)
    return {"updated_on":today.isoformat(),"items":items,"leads":leads,"sources":sources}
