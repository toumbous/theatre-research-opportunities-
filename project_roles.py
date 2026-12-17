"""Discover individual project-role notices, not grants or procurement awards."""
import re
import urllib.parse
from discover import CatalogueLinks, fold, title_deadline
from solo_scout import read_source

# Official pages; archives and dynamic directories may require manual review.
SOURCES = [
    ("ΙΕΠ · Ανακοινώσεις","https://www.iep.edu.gr/nea-anakoinoseis/","catalogue"),
    ("ΙΕΠ · Προκηρύξεις","https://www.iep.edu.gr/tag/diagonismoi-prokiryxeis/","catalogue"),
    ("ΙΕΠ · Μητρώα (αρχείο)","https://www2.iep.edu.gr/el/erga/prokyrikseis/proskliseis/proskliseis-gia-mitroa","archive"),
    ("ΙΤΥΕ Διόφαντος","https://www.cti.gr/job_vacancies/","catalogue"),
    ("ΙΤΥΕ · Ενεργές προσκλήσεις","https://aitisi.cti.gr/","catalogue"),
    ("ΕΔΥΤΕ · Συνεργάτες","https://grnet.gr/prosklhseis/","catalogue"),
    ("ΕΚΤ · Μητρώο","https://registry.ekt.gr/tenders/invitation/invlist","directory"),
    ("ΕΛΚΕ ΕΚΠΑ · Απασχόληση","https://www.elke.uoa.gr/Prokirikseis_Apasxolisis","catalogue"),
    ("COSMOTE TELEKOM · Careers","https://www.cosmote.gr/static/otegroup/el/page/careers-home","career"),
    ("GUnet", "https://www.gunet.gr/el/blog/", "catalogue"),
    ("Ανοικτό Πανεπιστήμιο Κύπρου · Research", "https://www.ouc.ac.cy/index.php/el/the-university-4/oucvacancies/employment-positions-research", "catalogue"),
    ("Ανοικτό Πανεπιστήμιο Κύπρου · Academic", "https://www.ouc.ac.cy/index.php/el/the-university-4/oucvacancies/academic", "catalogue"),
    ("University of Nicosia", "https://careers.unic.ac.cy/jobs", "career"),
    ("Πανεπιστήμιο Θεσσαλίας · ΕΛΚΕ", "https://ee.uth.gr/el/recruitment-announcements", "catalogue"),
    ("Leeds Beckett University", "https://www.leedsbeckett.ac.uk/jobs", "career"),
    ("ΕΛΚΕ Πανεπιστημίου Πελοποννήσου", "https://elke.uop.gr/category/%CE%B8%CE%AD%CF%83%CE%B5%CE%B9%CF%82-%CE%B5%CF%81%CE%B3%CE%B1%CF%83%CE%AF%CE%B1%CF%82/", "catalogue"),
    ("ΕΚ Αθηνά · Προσκλήσεις", "https://www.athenarc.gr/el/new_positions", "catalogue"),
    ("ΙΕΛ · Προσκλήσεις", "https://www.athenarc.gr/el/ilsp/new_positions", "catalogue"),
    ("ΙΤΕ · Ινστιτούτο Μεσογειακών Σπουδών", "https://ims.forth.gr/el/news-item/career-opportunities", "catalogue"),
    ("ΙΤΕ · Ινστιτούτο Πληροφορικής", "https://www.ics.forth.gr/jobs", "directory"),
    ("ΕΛΙΑΜΕΠ · Ευκαιρίες", "https://www.eliamep.gr/opportunities/", "catalogue"),
    ("CNRS · Research jobs", "https://emploi.cnrs.fr/Offres/Recherche.aspx?lang=EN", "directory"),
    ("ΙΚΥ · Ανακοινώσεις υποτροφιών", "https://www.iky.gr/category/anakoinoseis-ypotrofies/", "catalogue"),
    ("EIT Culture & Creativity · Expert calls", "https://eit-culture-creativity.eu/your-opportunities/expression-interest", "catalogue"),
    ("Εθνικό Θέατρο · Προσκλήσεις", "https://www.n-t.gr/el/news/announcements", "catalogue"),
    ("EGI · Careers", "https://www.egi.eu/careers", "catalogue"),
    ("CERN · Research and technical careers", "https://careers.cern/jobs/", "directory"),
    ("Fraunhofer · Research careers", "https://jobs.fraunhofer.de/?locale=en_US", "directory"),
    ("Δημόκριτος · Συμβάσεις", "https://www.demokritos.gr/work-with-us/", "catalogue"),
    ("Εθνικό Θέατρο · Υποβολή αιτήσεων", "https://applications.n-t.gr/index.php", "directory"),
]
CALL = re.compile(r"προσκλησ|προκηρυξ|εκδηλωση ενδιαφεροντοσ|ενεργοποιησ|call for|expression of interest|applications|vacanc|κενη θεση|κενεσ θεσεισ")
ROLE = re.compile(r"μητρω|εμπειρογνωμον|αξιολογητ|ειδικ.{0,20}επιστημον|ερευνητικ.{0,25}(συνεργατ|προσωπικ)|συνεργαζομεν.{0,30}εκπαιδευτικ|επιστημονικ.{0,25}συνεργατ|τεχνικ.{0,25}συμβουλ|συμβασ.{0,45}(μισθωσ|εργου)|στελεχωσ|εξωτερικ.{0,20}συνεργατ|θεσ.{0,25}εργασ|expert|research (?:engineer|software|assistant)|consultant|contractor")
REJECT = re.compile(r"αποτελεσμα|πρακτικ.{0,30}αξιολογ|καταταξ|κατακυρω|αναθεση|εγκριση.{0,25}πρακτικ|ενστασ|ανακλησ|ματαίωσ|ματαιωσ|προμηθει|expired|closed call|\[ληξη\]|κλειστη προκηρυξη|award results|selection results|tender award|procurement")
TECH = {
    "AI":r"τεχνητη νοημοσυνη|\b(?:ai|genai|machine learning)\b",
    "Software / IT":r"πληροφορικ|λογισμικ|πληροφοριακ.{0,15}συστημα|ηλεκτρονικ.{0,15}υπηρεσι|δικτυ|προγραμματισ|ψηφιακ|software|developer|devops|cloud|hpc",
    "Education":r"εκπαιδευ|μαθησιακ|παιδαγωγ|school|education|learning",
    "Creative tech":r"πολιτισ|θεατρ|πολυμεσ|διαδραστικ|animation|webxr|virtual reality|game development|πολυμεσ",
    "Research":r"ερευν|επιστημονικ|research",
}

def classify(title):
    plain=fold(title).replace("ς","σ")
    if REJECT.search(plain) or not CALL.search(plain) or not ROLE.search(plain):
        return None
    if re.search(r"μητρω|εμπειρογνωμον|expert",plain):
        kind="expert_registry"
    elif re.search(r"συμβασ|contract",plain):
        kind="project_contract"
    else:
        kind="collaborator"
    return kind,[k for k,p in TECH.items() if re.search(p,plain)]

def parse_roles(raw,name,base,hosts,today):
    parser=CatalogueLinks()
    parser.feed(raw.decode("utf-8",errors="replace"))
    from discover import allowed
    items={}
    for href,title in parser.links:
        if not href or not title: continue
        result=classify(title)
        if result is None: continue
        try:
            url=urllib.parse.urldefrag(urllib.parse.urljoin(base,href))[0]
            if not allowed(url,hosts) or url.rstrip("/")==base.rstrip("/"): continue
        except ValueError:
            continue
        deadline=title_deadline(title)
        if deadline and deadline<today: continue
        kind,tags=result
        # Do not infer open status from listing membership, or pay from contract title.
        items.setdefault(url,{"source":name,"title":title[:300],"url":url,"evidence":base,
                             "kind":kind,"themes":tags,"deadline_hint":deadline.isoformat() if deadline else None,
                             "status":"review","pay":"unverified","eligibility":"unverified"})
    return sorted(items.values(),key=lambda x:-len(x["themes"]))[:12]

def discover_roles(today,reader=read_source):
    sources=[]; items={}
    for name,url,mode in SOURCES:
        state={"name":name,"url":url,"mode":mode,"status":"manual_review"}
        # Historic lists, non-link directories and corporate careers are useful
        # source links, not automatically verifiable open project contracts.
        if mode=="catalogue":
            try:
                raw,hosts=reader(url)
                found=parse_roles(raw,name,url,hosts,today)
                for x in found: items.setdefault(x["url"],x)
                state.update(status="ok",count=len(found))
            except Exception as exc:
                state["status"]="unavailable"
                print("Project roles",name,type(exc).__name__)
        sources.append(state)
    return {"updated_on":today.isoformat(),"sources":sources,
            "items":sorted(items.values(),key=lambda x:-len(x["themes"])),
            "coverage":"bounded catalogues; no verified deadlines, pay or eligibility"}
