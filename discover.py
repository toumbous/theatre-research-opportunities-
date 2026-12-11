"""Optional public syndication feeds; never scrape article pages."""
import datetime as dt
from zoneinfo import ZoneInfo
import email.utils
import html
import json
import re
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
import time
from pathlib import Path

AGENT="ResearchOpportunitiesPilot"
SOURCES=[
    ("ΙΚΥ","https://www.iky.gr/feed/",{"iky.gr","www.iky.gr"}),
    ("Interreg Ελλάδας","https://interreg.gr/feed/",{"interreg.gr","www.interreg.gr"}),
    ("Φεστιβάλ Αθηνών Επιδαύρου","https://aefestival.gr/feed/",{"aefestival.gr","www.aefestival.gr"}),
    ("Σύγχρονος Πολιτισμός ΥΠΠΟ","https://contemporary.culture.gov.gr/feed/",{"contemporary.culture.gov.gr"}),
    ("Υπουργείο Πολιτισμού","https://portal.culture.gov.gr/feed/",{"portal.culture.gov.gr"}),
    ("ΓΓΕΚ","https://gsri.gov.gr/feed/",{"gsri.gov.gr","www.gsri.gov.gr"}),
    ("IFTR","https://iftr.org/feed/",{"iftr.org","www.iftr.org"}),
    ("EADH","https://eadh.org/rss.xml",{"eadh.org","www.eadh.org"}),
    ("ΕΛΙΔΕΚ","https://www.elidek.gr/feed/",{"elidek.gr","www.elidek.gr"}),
]
CALL=r"(?i)\b(call for (papers|abstracts|proposals|chapters|applications|participants)|fellowships?|research grants?|funding call|open call|residenc(y|ies))\b|προκήρυξη|προκηρύξεις|πρόσκληση υποβολής|υποτροφί"
MAX_BYTES=2_000_000

def allowed(url, hosts):
    p=urllib.parse.urlsplit(url)
    return p.scheme=="https" and p.hostname in hosts and not p.username and not p.password and p.port in (None,443)

class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self,hosts): self.hosts=hosts
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not allowed(newurl,self.hosts): raise ValueError("Unapproved redirect")
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def get(url,hosts,limit=MAX_BYTES):
    if not allowed(url,hosts): raise ValueError("Unapproved URL")
    opener=urllib.request.build_opener(SafeRedirect(hosts))
    with opener.open(urllib.request.Request(url,headers={"User-Agent":AGENT,"Accept":"application/rss+xml, application/atom+xml, application/xml, text/xml, text/html, text/plain"}),timeout=15) as response:
        data=response.read(limit+1)
    if len(data)>limit: raise ValueError("Response too large")
    return data

def date_of(value):
    try:
        result=email.utils.parsedate_to_datetime(value)
    except (ValueError,TypeError):
        try: result=dt.datetime.fromisoformat(value.replace("Z","+00:00"))
        except (ValueError,TypeError): return None
    if result is None: return None
    if result.tzinfo is None: result=result.replace(tzinfo=dt.timezone.utc)
    return result.astimezone(dt.timezone.utc).date()

def fold(text):
    return "".join(x for x in unicodedata.normalize("NFD",text.casefold()) if not unicodedata.combining(x))

def relevant(title,name):
    plain=fold(title)
    excluded=r"θεσ[ηεω][ςν]?.{0,30}ερευνητ|επιλογη.{0,15}εμπειρογνωμον|συχνων ερωτησεων|οδηγιες ορθης υποβολης|τροποποιησ.{0,50}(καταλογ|πινακ)|φυσικ.{0,10}χημ|ινστιτουτ.{0,15}παστερ|βιοιατρ|βιοχημ|νευροεπιστ|καταταξ|διορισμ|πληρωση.{0,30}θεσ|συναψη.{0,30}συμβασ|προμηθει|αναδοχ|κατακυρω|αποτελεσμα|πινακ[αε]|διαγωνισμ|προσληψ|procurement|tender|vacanc|award results"
    if re.search(excluded,plain): return False
    call=r"προσκλ|προκηρυ|παραταση|υποβολ|open call|call for|applications"
    if name in ("Υπουργείο Πολιτισμού","ΓΓΕΚ","ΙΚΥ","Interreg Ελλάδας","Φεστιβάλ Αθηνών Επιδαύρου","Σύγχρονος Πολιτισμός ΥΠΠΟ"):
        topic=r"επιχορηγ|χρηματοδοτ|υποτροφ|ερευν|πολιτισ|καλλιτεχν|θεατρ|χορηγι|προτασ|κινητικοτ|fellowship|research|artis|culture|theatre|theater|performing|residenc"
        return bool(re.search(call,plain) and re.search(topic,plain))
    return bool(re.search(CALL,title))

def title_deadline(title):
    plain=fold(html.unescape(re.sub(r"<[^>]*>"," ",title))).replace("\u00a0"," ")
    prefix=r"(?:εωσ(?: και)?|μεχρι(?: και)?|προθεσμια(?: υποβολησ(?: αιτησεων| προτασεων)?)?|καταληκτικη ημερομηνια|ληξη υποβολων|ληξη υποβολησ(?: αιτησεων| προτασεων)?|ολοκληρωνεται(?: την)?|deadline(?: for (?:applications|submissions))?|closing date|apply by)\s*[:–-]?\s*(?:τισ\s+|την\s+|τη\s+)?(?:δευτερα|τριτη|τεταρτη|πεμπτη|παρασκευη|σαββατο|κυριακη)?\s*"
    dates=set()
    for m in re.finditer(prefix+r"(\d{1,2})\s*[./-]\s*(\d{1,2})\s*[./-]\s*(20\d{2}|\d{2})\b",plain):
        day,month,year=map(int,m.groups())
        if year<100: year+=2000
        try: dates.add(dt.date(year,month,day))
        except ValueError: pass
    months={"ιανουαριου":1,"φεβρουαριου":2,"μαρτιου":3,"απριλιου":4,"μαιου":5,"ιουνιου":6,"ιουλιου":7,"αυγουστου":8,"σεπτεμβριου":9,"οκτωβριου":10,"νοεμβριου":11,"δεκεμβριου":12,"january":1,"february":2,"march":3,"april":4,"may":5,"june":6,"july":7,"august":8,"september":9,"october":10,"november":11,"december":12}
    names="|".join(months)
    for m in re.finditer(prefix+r"(\d{1,2})\s+("+names+r")\s+(20\d{2})\b",plain):
        try: dates.add(dt.date(int(m[3]),months[m[2]],int(m[1])))
        except ValueError: pass
    # Multiple conflicting dates are ambiguous, not a licence to assume the latest.
    return next(iter(dates)) if len(dates)==1 else None

def dedup_key(title):
    plain=re.sub(r"[^\w]+"," ",fold(title)).strip()
    if "υποτροφ" in plain and "διδακτορ" in plain and re.search(r"\b(?:ελιδεκ|ελ ιδ ε κ)\b",plain) and "μεταδιδακτορ" not in plain:
        return "elidek-doctoral"
    return plain

def local(tag): return tag.rsplit("}",1)[-1]

class ArticleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts=[]; self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ("script","style","nav","footer","header"): self.skip+=1
    def handle_endtag(self,tag):
        if tag in ("script","style","nav","footer","header") and self.skip: self.skip-=1
    def handle_data(self,data):
        if not self.skip: self.parts.append(data)
def article_deadline(raw):
    parser=ArticleText()
    parser.feed(raw.decode("utf-8",errors="replace"))
    return title_deadline(" ".join(" ".join(parser.parts).split()))

def parse(data,name,hosts,today,resolve=None):
    if re.search(br"<!\s*(DOCTYPE|ENTITY)",data,re.I): raise ValueError("Unsafe XML")
    root=ET.fromstring(data)
    if local(root.tag) not in ("rss","feed","RDF"): raise ValueError("Not a syndication feed")
    records={}
    for node in root.iter():
        if local(node.tag) not in ("item","entry"): continue
        def child(*names):
            return next(("".join(n.itertext()).strip() for n in node if local(n.tag) in names),"")
        title=html.unescape(child("title"))
        links=[n.get("href") or (n.text or "").strip() for n in node if local(n.tag)=="link" and n.get("rel","alternate")=="alternate"]
        url=next((x for x in links if x and allowed(x,hosts)),"")
        published=date_of(child("pubDate","published","date"))
        if not published or not today-dt.timedelta(days=45)<=published<=today: continue
        if not title or not url or not relevant(title,name): continue
        deadline=title_deadline(title+" "+child("description","summary","content"))
        if deadline and deadline<today: continue
        if resolve is not None:
            page_deadline=resolve(url)
            if page_deadline is None or (deadline and page_deadline!=deadline): continue
            deadline=page_deadline
        if deadline is None or deadline<today: continue
        # A news publication date is NOT an application deadline.
        records[url]={"title":title[:300],"url":url,"source":name,"published":published.isoformat(),"status":"unverified","deadline_hint":deadline.isoformat(),"deadline_source":"article" if resolve is not None else "feed"}
    return sorted(records.values(),key=lambda x:x["published"],reverse=True)[:30]

def main():
    today=dt.datetime.now(ZoneInfo("Europe/Athens")).date()
    report=[]; items=[]
    for name,url,hosts in SOURCES:
        try:
            p=urllib.parse.urlsplit(url)
            robots=urllib.robotparser.RobotFileParser()
            try:
                raw=get(p.scheme+"://"+p.netloc+"/robots.txt",hosts,200_000)
                robots.parse(raw.decode("utf-8",errors="replace").splitlines())
            except urllib.error.HTTPError as e:
                if e.code not in (404,410): raise
                robots.parse([])
            if not robots.can_fetch(AGENT,url): raise ValueError("robots.txt disallows feed")
            # Only inspect same-host public articles permitted by robots.txt.
            # No article text is republished. Bound network work per source.
            attempts=0
            def resolve(link):
                nonlocal attempts
                if attempts>=4 or urllib.parse.urlsplit(link).netloc!=p.netloc or not robots.can_fetch(AGENT,link): return None
                attempts+=1
                delay=robots.crawl_delay(AGENT) or robots.crawl_delay("*") or 2
                if delay>15: return None
                try:
                    time.sleep(max(2,delay))
                    return article_deadline(get(link,hosts))
                except Exception as exc:
                    print(name,"article unavailable",type(exc).__name__)
                    return None
            found=parse(get(url,hosts),name,hosts,today,resolve)
            report.append({"source":name,"status":"ok","count":len(found)})
            items.extend(found)
        except Exception as e:
            report.append({"source":name,"status":"unavailable","count":0})
            print(name,type(e).__name__,str(e))
    # Individually checked official notice, including explicit expiration.
    if today<=dt.date(2027,1,29):
        items.append({"title":"6η Προκήρυξη Υποτροφιών ΕΛ.ΙΔ.Ε.Κ. για Υποψήφιους/ες Διδάκτορες","url":"https://gsri.gov.gr/6i-prokiryxi-ypotrofion-el-id-e-k-gia-ypopsifious-es-didaktores/","source":"ΓΓΕΚ · ΕΛΙΔΕΚ","published":"2026-11-25","status":"editorial","deadline_hint":"2027-01-29","deadline_source":"official notice","checked_on":"2026-12-12"})
    unique={}
    for item in sorted(items,key=lambda x:x["source"]!="ΕΛΙΔΕΚ",reverse=True):
        key=dedup_key(item["title"])
        unique[key]=item
    output={"updated_on":today.isoformat(),"sources":report,"items":sorted(unique.values(),key=lambda x:x["published"],reverse=True)}
    Path("discovery.json").write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Syndication feed results:",report)
if __name__=="__main__": main()
