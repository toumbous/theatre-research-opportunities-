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
    ("GUnet", "https://www.gunet.gr/el/blog/", "opportunities"),
    ("Ανοικτό Πανεπιστήμιο Κύπρου · Research", "https://www.ouc.ac.cy/index.php/el/the-university-4/oucvacancies/employment-positions-research", "opportunities"),
    ("Ανοικτό Πανεπιστήμιο Κύπρου · Academic", "https://www.ouc.ac.cy/index.php/el/the-university-4/oucvacancies/academic", "opportunities"),
    ("University of Nicosia", "https://careers.unic.ac.cy/jobs", "opportunities"),
    ("Πανεπιστήμιο Θεσσαλίας · ΕΛΚΕ", "https://ee.uth.gr/el/recruitment-announcements", "opportunities"),
    ("Leeds Beckett University", "https://www.leedsbeckett.ac.uk/jobs", "opportunities"),
    ("IDEA International", "https://ideadrama.org/", "opportunities"),
    ("Πανελλήνιο Δίκτυο για το Θέατρο στην Εκπαίδευση", "https://theatroedu.gr/", "opportunities"),
    ("Bando à Parte", "https://www.bandoaparte.net/", "opportunities"),
    ("Sons Galiza", "https://www.sonsgaliza.gal/es/", "opportunities"),
    ("Atlantia Entertainment · Musicadegalicia", "https://musicadegalicia.com/", "opportunities"),
    ("STEP UP-DC · AGORA and consortium", "https://www.stepup-dc.eu/partners/", "network"),
    ("DigiArts · consortium", "https://www.happinessacademy.eu/projects/digital-arts-dialogue", "network"),
    ("Consultoría de Innovación Social", "https://www.cis-es.org/", "opportunities"),
    ("BUPNET", "https://www.bupnet.eu/", "opportunities"),
    ("Happiness Academy", "https://www.happinessacademy.eu/", "opportunities"),
    ("Liberitutti", "https://www.coopliberitutti.it/", "opportunities"),
    ("Pistes Solidaires", "https://www.pistes-solidaires.fr/", "opportunities"),
    ("Gender Drama ID · CEDEUM", "https://www.cedeum.org/en/projekti/rodna-drama-id/", "network"),
    ("FEVADIS", "https://fevadis.org/", "opportunities"),
    ("Fundación INTRAS", "https://intras.es/", "opportunities"),
    ("European Platform for Rehabilitation", "https://www.epr.eu/ongoing-projects/", "network"),
    ("Smashing Times · DUB-IN", "https://smashingtimes.ie/projects/dub-in/", "network"),
    ("ACTitude · consortium", "https://actitude-project.eu/about/", "network"),
    ("World Alliance for Arts Education", "https://www.waae.online/about.html", "network"),
    ("Παιδικό Πανεπιστήμιο Αττικής", "https://kidsuniversity.innovationattica.gr/", "opportunities"),
    ("Creative Europe Greece · cooperation projects", "https://creative-europe.culture.gr/creative-europe/ypo-programma-politismos/diasynoriaki-synergasia/", "network"),
    ("ΤΘΣ · Αρχείο ερευνητικών προγραμμάτων", "https://www.theatre.uoa.gr/ereyna/ereynitika_programmata/archeio_ereynitikon_programmaton", "network"),
    ("AGORA Social Production", "https://agora.as/", "opportunities"),
    ("InSEA · World Alliance", "https://www.insea.org/waae-world-alliance-for-arts-education/", "network"),
    ("Arts in Society · Conference", "https://artsinsociety.com/2027-conference", "opportunities"),
    ("Arts in Society · Publications", "https://artsinsociety.com/journals/call-for-papers", "opportunities"),
    ("Περιφέρεια Αττικής · Προσκλήσεις", "https://www.pepattikis.gr/", "opportunities"),
    ("ΕΚΠΑ · Μουσικές Σπουδές · LabMAT projects", "https://www.music.uoa.gr/ereyna/ereynitika_programmata_1", "network"),
    ("DUB-IN · consortium", "https://www.epr.eu/project/dub-in-the-transformative-power-of-my-voice/", "network"),
    ("Gender Drama-ID · project", "https://genderdramaid.eu/", "network"),
    ("Υπουργείο Πολιτισμού · Ψηφιακός Πολιτισμός", "https://portal.culture.gov.gr/epichorigiseis/psifiakos-politismos/", "opportunities"),
    ("Υπουργείο Πολιτισμού · Επιχορηγήσεις", "https://portal.culture.gov.gr/epichorigiseis/", "opportunities"),
    ("Υπουργείο Πολιτισμού · Ανακοινώσεις", "https://portal.culture.gov.gr/anakoinoseis/", "opportunities"),
    ("ΕΛΚΕ Πανεπιστημίου Πελοποννήσου", "https://elke.uop.gr/category/%CE%B8%CE%AD%CF%83%CE%B5%CE%B9%CF%82-%CE%B5%CF%81%CE%B3%CE%B1%CF%83%CE%AF%CE%B1%CF%82/", "opportunities"),
    ("Θυμέλη · Ερευνητική κοινοπραξία", "https://thymele-project.uop.gr/", "network"),
    ("ΕΛΙΔΕΚ", "https://www.elidek.gr/", "opportunities"),
    ("ΑΠΟΛΛΩΝΙΣ · Ομάδα", "https://apollonis-infrastructure.gr/the-infrastructure/the-team/", "network"),
    ("ΔΥΑΣ", "https://dyas-net.gr/", "network"),
    ("CLARIN:EL", "https://www.clarin.gr/el", "opportunities"),
    ("CLARIN ERIC · Funding", "https://www.clarin.eu/funding", "opportunities"),
    ("DARIAH ERIC · Funding", "https://www.dariah.eu/get-involved/funding-calls", "opportunities"),
    ("DARIAH ERIC · Opportunities", "https://www.dariah.eu/get-involved/opportunities", "opportunities"),
    ("DARIAH ERIC · Projects", "https://www.dariah.eu/projects", "network"),
    ("ΕΚ Αθηνά · Προσκλήσεις", "https://www.athenarc.gr/el/new_positions", "opportunities"),
    ("ΙΕΛ · Προσκλήσεις", "https://www.athenarc.gr/el/ilsp/new_positions", "opportunities"),
    ("Erasmus+ · Jean Monnet", "https://erasmus-plus.ec.europa.eu/programme-guide/part-b/jean-monnet-actions/higher-education-projects", "opportunities"),
    ("Erasmus+ · Project Results", "https://erasmus-plus.ec.europa.eu/projects/search", "network"),
    ("Erasmus+ · Project dataset downloads", "https://erasmus-plus.ec.europa.eu/projects/projects-lists", "network"),
    ("Πανεπιστήμιο Πελοποννήσου · Cultural Heritage Technologies", "https://mantech.uop.gr/", "network"),
    ("University of Florida · CAME · Partnerships", "https://arts.ufl.edu/programs-schools/center-for-arts-migration-entrepreneurship/get-involved/", "opportunities"),
    ("University of Florida · CAME · Maker in Residence", "https://arts.ufl.edu/programs-schools/center-for-arts-migration-entrepreneurship/maker-in-residence-program/", "opportunities"),
    ("University of Florida · CAME · Research", "https://arts.ufl.edu/programs-schools/center-for-arts-migration-entrepreneurship/research/", "opportunities"),
    ("University of Florida · CAME · Partners", "https://arts.ufl.edu/programs-schools/center-for-arts-migration-entrepreneurship/our-people/our-partners/", "network"),
    ("University of Florida · Digital Worlds Institute", "https://digitalworlds.ufl.edu/research/", "network"),
    ("Hellenic American Project", "https://www.hapsoc.org/category/projects/", "network"),
    ("ΙΤΕ · Ινστιτούτο Μεσογειακών Σπουδών", "https://ims.forth.gr/el/news-item/career-opportunities", "opportunities"),
    ("ΙΤΕ · Ινστιτούτο Πληροφορικής", "https://www.ics.forth.gr/jobs", "opportunities"),
    ("ΕΛΙΑΜΕΠ · Ευκαιρίες", "https://www.eliamep.gr/opportunities/", "opportunities"),
    ("CNRS · Research jobs", "https://emploi.cnrs.fr/Offres/Recherche.aspx?lang=EN", "opportunities"),
    ("ΙΚΥ · Ανακοινώσεις υποτροφιών", "https://www.iky.gr/category/anakoinoseis-ypotrofies/", "opportunities"),
    ("Europeana · Funding", "https://pro.europeana.eu/categories/funding", "opportunities"),
    ("Europeana Network Association", "https://www.europeana.eu/en/network", "network"),
    ("EuropeanaTech · Cultural Heritage Data Space", "https://www.dataspace-culturalheritage.eu/en/data-space?tags=europeanatech", "network"),
    ("Archives Portal Europe · Grants", "https://www.archivesportaleurope.net/tools/ape-grants/", "opportunities"),
    ("Time Machine · Funding", "https://www.timemachine.eu/category/funding/", "opportunities"),
    ("Time Machine · Synergy programme", "https://www.timemachine.eu/tmo-synergy-programme/", "opportunities"),
    ("Time Machine · Project partnerships", "https://www.timemachine.eu/project-participations/", "network"),
    ("Time Machine · ECHOES sister projects", "https://www.timemachine.eu/funding-opts/echoes-sister-projects-grants/", "network"),
    ("ECHOES · Cascading grants", "https://www.echoes-eccch.eu/cascading-grants/", "opportunities"),
    ("ECHOES · News and calls", "https://www.echoes-eccch.eu/news-events/", "opportunities"),
    ("EIT Culture & Creativity · Funding", "https://eit-culture-creativity.eu/your-opportunities/calls-funding?page=0", "opportunities"),
    ("EIT Culture & Creativity · Expert calls", "https://eit-culture-creativity.eu/your-opportunities/expression-interest", "opportunities"),
    ("IFTR · Digital Humanities", "https://iftr.org/digital-humanities-in-theatre-research/", "opportunities"),
    ("Εθνικό Θέατρο · Προσκλήσεις", "https://www.n-t.gr/el/news/announcements", "opportunities"),
    ("NLnet · Funding", "https://nlnet.nl/funding/", "opportunities"),
    ("NGI · Open calls", "https://ngi.eu/opencalls", "opportunities"),
    ("S+T+ARTS · Open calls", "https://starts.eu/calls/", "opportunities"),
    ("Ars Electronica · Open calls", "https://ars.electronica.art/en/opencalls/", "opportunities"),
    ("Prix Ars Electronica", "https://ars.electronica.art/prix/en/opencall/", "opportunities"),
    ("EMAP · Residencies", "https://call.emare.eu/", "opportunities"),
    ("Epic MegaGrants", "https://www.unrealengine.com/megagrants", "opportunities"),
    ("EuroHPC JU", "https://www.eurohpc-ju.europa.eu/index_en", "opportunities"),
    ("EuroHPC · Access and support", "https://eurohpcsupport.eu/eurohpc/access-mechanisms/", "opportunities"),
    ("EGI · News and opportunities", "https://www.egi.eu/news-and-events", "opportunities"),
    ("EGI · Computing access", "https://www.egi.eu/egi-access-call", "opportunities"),
    ("EGI · Careers", "https://www.egi.eu/careers", "opportunities"),
    ("EOSC · Calls and grants", "https://eosc.eu/eosc-about/calls-grants", "opportunities"),
    ("GÉANT · Innovation programme", "https://community.geant.org/innovationprogramme/", "opportunities"),
    ("CERN · Research and technical careers", "https://careers.cern/jobs/", "opportunities"),
    ("Fraunhofer · Research careers", "https://jobs.fraunhofer.de/?locale=en_US", "opportunities"),
    ("Δημόκριτος · Συμβάσεις", "https://www.demokritos.gr/work-with-us/", "opportunities"),
    ("EU · Digital funding", "https://interoperable-europe.ec.europa.eu/eu-digital-funding-opportunities", "opportunities"),
    ("Horizon Europe · Digital technology", "https://digital-strategy.ec.europa.eu/en/activities/horizon-europe-funding-digital", "opportunities"),
    ("EU · Funding and Tenders", "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/calls-for-proposals", "opportunities"),
    ("EU · Culture and Creativity calls", "https://culture.ec.europa.eu/funding/calls", "opportunities"),
    ("Erasmus+ · 2027 calls", "https://erasmus-plus.ec.europa.eu/resources-and-tools/documents-and-guidelines/call-for-proposals-2027-erasmus-programme", "opportunities"),
    ("EU · AI Factories", "https://digital-strategy.ec.europa.eu/en/policies/ai-factories", "network"),
]
CALL = re.compile(r"\b(?:open calls?|call for|apply (?:for|now)|applications|research partnerships?|vacancies|grants?|fellowships?|residenc(?:y|ies)|funding|join our team|expression of interest)\b|προσκλησ|προκηρυξ|εκδηλωση ενδιαφεροντοσ|συνεργαστειτε|γινεισ μελοσ")
EXCLUDE = re.compile(r"results|closed call|expired|\[ληξη\]|κλειστη προκηρυξη|privacy|cookies|newsletter|registration for students|αποτελεσμα|καταταξ|σιτιση|ορκωμο|προφορικη υποστηριξη|φοιτητ|κατακυρω|προμηθει")
TOPICS = {
    "AI / digital": r"\b(ai|genai|digital|software|interactive|webxr|virtual reality|xr|animation|3d|games?|technology)\b|τεχνητη νοημοσυνη|ψηφιακ|διαδραστικ|λογισμικ|παιχνιδ",
    "Education": r"\b(education|educational|learning|pedagog\w*|teachers?|civic|school|children|young audiences)\b|εκπαιδευ|παιδαγωγ|μαθηση",
    "Arts / humanities": r"\b(theatre|theater|arts?|culture|creative|performance|humanities|heritage|dramaturgy)\b|θεατρ|πολιτισ|τεχν|ανθρωπιστικ",
    "Research infrastructure": r"\b(?:hpc|high.performance computing|cloud|devops|supercomput\w*|distributed systems?|research infrastructures?|scientific computing|data spaces?|cybersecurity|kubernetes)\b|υπολογιστικ.{0,20}υποδομ|υπερυπολογιστ|κυβερνοασφαλ",
    "Open source / open science": r"\b(?:open.source|open science|open data|open hardware|research software|reproducib\w*|software supply chain)\b|ανοικτ.{0,20}(λογισμικ|δεδομεν|επιστημ)",
    "Creative computing / XR": r"\b(?:creative technolog\w*|creative computing|mixed reality|extended reality|augmented reality|motion capture|serious games?|game development|digital twins?|3d|webxr|immersive)\b|τρισδιαστατ|επαυξημεν|εικονικ.{0,20}πραγματικ",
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
