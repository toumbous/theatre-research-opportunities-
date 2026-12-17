"""Public institutional opportunity leads and bounded network discovery.

New domains are review-only. No personal profiling, arbitrary crawling, or
automatic claims of eligibility. No API credentials required.
"""
import datetime as dt
import re
import urllib.parse
from discover import CatalogueLinks, fold, title_deadline
from solo_scout import read_source

# name, official page, role: opportunities or network directory
SEEDS = [
    ("European Wergeland Centre", "https://wergelandcentre.org/", "opportunities"),
    ("European Wergeland Centre · Vacancies", "https://wergelandcentre.org/vacancies/", "opportunities"),
    ("Learn INN ΕΚΠΑ", "https://learninn.cce.uoa.gr/poioi-eimaste/", "opportunities"),
    ("ASSITEJ International", "https://assitej-international.org/category/current-open-calls/", "opportunities"),
    ("ASSITEJ · ITYARN and professional networks", "https://assitej-international.org/members/networks/", "network"),
    ("Small Size Network", "https://www.smallsizenetwork.org/members", "network"),
    ("Artika", "https://artika.co/", "opportunities"),
    ("La Baracca", "https://www.testoniragazzi.it/en/festival-visioni/", "opportunities"),
    ("The Right Time · HELIOS Theater", "https://www.helios-theater.de/en/theatre-for-the-very-young/the-right-time", "network"),
    ("Λεόντειος Σχολή Αθηνών", "https://leonteios.edu.gr/athina", "opportunities"),
    ("Τμήμα Θεολογίας ΕΚΠΑ", "https://www.theol.uoa.gr/anakoinoseis_kai_ekdiloseis/anakoinoseis/page/1", "opportunities"),
]
CALL = re.compile(r"\b(?:open calls?|call for|apply (?:for|now)|applications|research partnerships?|vacancies|grants?|fellowships?|residencies|join our team|expression of interest)\b|προσκλησ|προκηρυξ|εκδηλωση ενδιαφεροντοσ|συνεργαστειτε|γινεισ μελοσ")
EXCLUDE = re.compile(r"results|closed call|privacy|cookies|newsletter|registration for students|αποτελεσμα|καταταξ|σιτιση|ορκωμο|προφορικη υποστηριξη|φοιτητ|κατακυρω|προμηθει")
TOPICS = {
    "AI / digital": r"\b(ai|genai|digital|software|interactive|webxr|virtual reality|xr|animation|3d|games?|technology)\b|τεχνητη νοημοσυνη|ψηφιακ|διαδραστικ|λογισμικ|παιχνιδ",
    "Education": r"\b(education|educational|learning|pedagog\w*|teachers?|civic|school|children|young audiences)\b|εκπαιδευ|παιδαγωγ|μαθηση",
    "Arts / humanities": r"\b(theatre|theater|arts?|culture|creative|performance|humanities|heritage|dramaturgy)\b|θεατρ|πολιτισ|τεχν|ανθρωπιστικ",
    "Research / funding": r"\b(research|funding|grants?|fellowships?|partnerships?|experts?|residencies)\b|ερευν|χρηματοδοτ|επιστημονικ|εμπειρογνωμον",
}
BLOCKED = {"facebook.com","instagram.com","youtube.com","youtu.be","linkedin.com","twitter.com","x.com","tiktok.com","vimeo.com","google.com","google.gr","wix.com","wixsite.com","wordpress.com","sharethis.com","mailto.com"}
GENERIC = re.compile(r"^(?:read more|learn more|click here|website|visit website|home|contact|more|here|link|join us|περισσοτερα|εδω|επικοινωνια)$")

def domain(host):
    return host.lower().removeprefix("www.")

def url_of(base, href):
    try:
        url=urllib.parse.urldefrag(urllib.parse.urljoin(base,href))[0]
        p=urllib.parse.urlsplit(url)
        if p.scheme!="https" or not p.hostname or p.username or p.password or p.port not in (None,443): return None
        if p.path.lower().endswith((".pdf",".jpg",".png",".zip",".docx")): return None
        return url
    except ValueError:
        return None

def parse_page(raw, name, base, role, today):
    parser=CatalogueLinks()
    parser.feed(raw.decode("utf-8",errors="replace"))
    home=domain(urllib.parse.urlsplit(base).hostname)
    known={domain(urllib.parse.urlsplit(x[1]).hostname) for x in SEEDS}
    leads={}; candidates={}
    for href,title in parser.links:
        if not href or not title or len(title)<4: continue
        url=url_of(base,href)
        if not url or url.rstrip("/")==base.rstrip("/"): continue
        host=domain(urllib.parse.urlsplit(url).hostname)
        plain=fold(title).replace("ς","σ")
        if host==home and len(title)>=10 and CALL.search(plain) and not EXCLUDE.search(plain):
            tags=[k for k,p in TOPICS.items() if re.search(p,plain)]
            deadline=title_deadline(title)
            if deadline and deadline<today: continue
            leads[url]={"title":title[:240],"url":url,"source":name,"evidence":base,
                        "themes":tags,"deadline_hint":deadline.isoformat() if deadline else None,
                        "status":"review","score":len(tags)}
        elif role=="network" and host!=home and host not in known and not any(host==x or host.endswith("."+x) for x in BLOCKED):
            if GENERIC.fullmatch(plain.strip()) or len(title)>160: continue
            if re.search(r"\b(?:privacy|cookie|share|social media|terms|copyright)\b",plain): continue
            candidates.setdefault(host,{"domain":host,"label":title[:160],"url":url,"source":name,
                                       "evidence":base,"status":"candidate_review"})
    return sorted(leads.values(),key=lambda x:-x["score"])[:8],list(candidates.values())[:20]

def discover_graph(today, reader=read_source):
    sources=[]; leads={}; candidates={}
    for name,url,role in SEEDS:
        state={"name":name,"url":url,"role":role,"status":"unavailable"}
        try:
            raw,_=reader(url)
            calls,partners=parse_page(raw,name,url,role,today)
            for x in calls: leads.setdefault(x["url"],x)
            for x in partners: candidates.setdefault(x["domain"],x)
            state.update(status="ok",leads=len(calls),candidates=len(partners))
        except Exception as exc:
            print("Research graph",name,type(exc).__name__)
        sources.append(state)
    from research_graph_ai import ai_ranks
    ordered=sorted(leads.values(),key=lambda x:-x["score"])
    ranks,ai_status=ai_ranks(ordered)
    for i,score in ranks.items(): ordered[i]["ai_score"]=score
    ordered.sort(key=lambda x:(-x.get("ai_score",-1),-x["score"]))
    return {"updated_on":today.isoformat(),"method":"keyword matching; optional AI relevance only","ai_status":ai_status,
            "sources":sources,"leads":ordered,
            "candidates":list(candidates.values()),"coverage":"approved seed pages only; candidate domains not crawled"}
