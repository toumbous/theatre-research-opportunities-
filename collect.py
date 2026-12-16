"""Collect open and forthcoming EU grant topics. Run from this directory. Python standard library only."""
import datetime as dt
import json
import re
import urllib.request
import urllib.error
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from email.utils import parsedate_to_datetime
import urllib.parse
from pathlib import Path
from zoneinfo import ZoneInfo
import uuid
import html

ROOT = Path(__file__).resolve().parent
API = "https://api.tech.ec.europa.eu/search-api/prod/rest/search"
PORTAL = "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/topic-details/"
SOCIAL_THEMES = {
    "Θέατρο της διασποράς & μετανάστευση": r"\b(diaspora theatre|diaspora theater|migrant theatre|migration theatre|diaspora studies|migration history|historical memory of migration)\b",
    "Εφαρμοσμένο & κοινοτικό θέατρο": r"\b(applied theatre|applied theater|community theatre|community theater|participatory theatre|social theatre|theatre for development)\b",
    "Κοινωνιολογία του θεάτρου": r"\b(sociology of (theatre|theater|art)|theatre and society|theatre audiences|audience studies)\b",
    "Καλλιτεχνική έρευνα": r"\b(arts-based research|artistic research|practice-based arts research)\b",
    "Νεοελληνικές σπουδές": r"\b(modern greek studies|modern greek theatre|modern greek theater|hellenic studies|greek diaspora)\b",
}
PERFORMANCE_THEMES = {
    "Υποκριτική & σκηνοθεσία": r"\b(actor training|acting methods|acting pedagogy|theatre directing|theater directing|stage directing|stanislavski|stanislavsky)\b",
    "Performance Studies & αρχαίο δράμα": r"\b(performance studies|ancient drama|greek tragedy|ancient greek theatre|classical drama|contemporary performance)\b",
    "Καλλιτεχνική πρακτική ως έρευνα": r"\b(practice[- ]as[- ]research|practice[- ]based (artistic|arts|performance) research|performance research|artistic residenc(?:y|ies))\b",
    "Θέατρο & κοινωνική συμπερίληψη": r"\b(?:theatre|theater|drama|performing arts|performance|arts)[ -](?:and |for |in )?(?:social inclusion|disability inclusion|accessibility|mental health|wellbeing|well-being)\b|\b(?:socially engaged performance|inclusive theatre|inclusive theater|accessible theatre|accessible theater)\b",
}
CLASSICS_THEMES = {
    "Αρχαίο δράμα & κλασική πρόσληψη": r"\b(ancient (?:greek )?(?:drama|theatre|theater|comedy)|greek tragedy|greek comedy|aristophanes|classical reception|reception of (?:greek|classical) (?:drama|antiquity)|classical antiquity)\b",
    "Θεατρική μετάφραση & δραματουργία": r"\b(dramaturg\w*|drama translation|theatrical translation|theatre translation|theater translation|literary translation|literary works|theatre semiotics|dramatic literature)\b",
    "Θεατρική ιστορία & κριτική": r"\b(theatre history|theater history|history of theatre|history of theater|theatre criticism|theater criticism|theatrical criticism|performance history)\b",
    "Ψηφιακά αρχεία & τεκμηρίωση": r"\b(digital archives?|digital preservation|digital heritage|digital cultural heritage|digital collections?|digitisation|digitization|cultural heritage data|archival digitisation|archival digitization)\b",
}
DRAMA_EDU_THEMES = {
    "Θεατρική & δημιουργική γραφή": r"\b(playwriting|playwright\w*|dramatic writing|creative writing|screenwriting|scriptwriting|writing for (?:theatre|theater|stage))\b",
    "Θέατρο & γλωσσική εκπαίδευση": r"\b(drama-based language learning|drama in language (?:education|teaching|learning)|(?:theatre|theater|drama) (?:and|for|in) (?:language learning|language teaching|language education|literacy)|(?:language learning|language teaching) through (?:drama|theatre|theater))\b",
    "Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών": r"\b(drama (?:education|pedagogy|in education)|(?:theatre|theater) (?:education|pedagogy|in education)|arts-based (?:pedagogy|education|curriculum|teaching)|curriculum through the arts|teaching through (?:drama|theatre|theater|the arts))\b",
    "Θέατρο για παιδιά & νέους": r"\b(theatre for young audiences|theater for young audiences|children.s theatre|children.s theater|youth theatre|youth theater|theatre for (?:children|adolescents)|theater for (?:children|adolescents)|performing arts for children|theatre for children and young people)\b",
}
VISUAL_THEMES = {
    "Σκηνογραφία & ενδυματολογία": r"\b(scenograph\w*|stage design|theatre design|theater design|performance design|theatrical costume\w*|costume design|costume studies|school scenography)\b",
    "Θεατρική αρχιτεκτονική & χώρος": r"\b(theatre architecture|theater architecture|theatrical architecture|performance space|theatrical space|stage architecture)\b",
    "Θέατρο & εικαστικές τέχνες": r"\b(visual arts of the theatre|visual arts of theater|theatre and visual arts|theater and visual arts|theatrical visual culture|performance and visual arts|theatrical painting|stage painting)\b",
    "Θέατρο, πολιτική & θέαμα": r"\b(political theatre|political theater|theatre and politics|theater and politics|politics of the stage|political spectacle|performance of conflict|theatrical representations of conflict)\b",
    "Μουσειολογία & επιμέλεια εκθέσεων": r"\b(museology|museum studies|museum education|museum curat\w*|exhibition curat\w*|theatre museum|theater museum|performing arts collections)\b",
}
PHILOSOPHY_THEMES = {
    "Φιλοσοφία & θεωρία του θεάτρου": r"\b(performance philosophy|theatre philosophy|theater philosophy|philosophy of (?:theatre|theater|drama|performance)|theatre theory|theater theory|dramatic theory|theatrical aesthetics|aesthetics of performance)\b",
    "Σύγχρονη φιλοσοφία & αισθητική": r"\b(deleuze|guattari|badiou|continental philosophy|french philosophy|philosophy of art|philosophical aesthetics)\b",
    "Σύγχρονη δραματουργία & τραγικό": r"\b(contemporary dramaturgy|contemporary drama|modern drama|tragic character|tragic subject|tragic and comic|french drama|french theatre|french theater)\b",
    "Οικοφιλοσοφία & οικοκριτική των τεχνών": r"\b(ecotheatre|ecodrama|ecosophy|ecoscenography|eco[- ]?dramaturgy|theatre ecology|theater ecology|ecocritical performance|environmental humanities|ecocriticism)\b",
    "Μεταανθρωπισμός, ζωικότητα & ετερότητα": r"\b(posthumanism|posthuman|post-human|critical animal studies|more-than-human|multispecies|new materialisms|biopolitics|philosophy of alterity)\b",
}
HISTORY_THEMES = {
    "Ιστορία βιβλίου & εκδόσεων": r"\b(book history|history of (?:the book|publishing|reading|printing)|publishing history|print culture|book trade|history of authorship|historical bibliography|rare books)\b",
    "Ιστορία ιδεών & διανόησης": r"\b(intellectual history|history of ideas|history of knowledge|circulation of ideas|transnational intellectual|history of intellectual life)\b",
    "Νεότερη ευρωπαϊκή & ελληνική ιστορία": r"\b(modern european history|modern greek history|modern history of (?:greece|europe)|transnational history|european cultural history|nineteenth-century european history|twentieth-century european history)\b",
    "Αποικιοκρατία & μεταποικιακή ιστορία": r"\b(history of colonialism|colonial history|postcolonial history|history of empire|colonial archives|decolonising collections|decolonizing collections)\b",
    "Ιστορία πολιτικών ιδεολογιών": r"\b(history of political (?:thought|ideologies)|political intellectual history|history of (?:fascism|the far right|nationalism)|radical publishing|extreme right history)\b",
    "Ελληνική Επανάσταση & φιλελληνισμός": r"\b(greek revolution|greek war of independence|philhellenism|philhellenic|1821 in print)\b",
}
TEXT_THEMES = {
    "Υπολογιστική ανάλυση κειμένων & σωμάτων κειμένων": r"\b(corpus linguistics|corpus studies|corpus analysis|textual analysis|text mining|distant reading|stylometry|computational text analysis|text analytics)\b",
    "Γλωσσική τεχνολογία & NLP στις ανθρωπιστικές επιστήμες": r"\b(language technolog\w*|natural language processing|NLP|computational linguistics|language resources|historical language processing)\b",
    "Ψηφιακές λογοτεχνικές σπουδές": r"\b(computational literary studies|digital literary studies|literary computing|computational literature|digital literature|literary corpora)\b",
    "Μεταφρασεολογία & τεχνολογία μετάφρασης": r"\b(translation studies|literary translation|translation history|history of translation|translation technolog\w*|machine translation|translation theory|corpus-based translation)\b",
    "Συγκριτική λογοτεχνία & σημειωτική": r"\b(comparative literature|literary semiotics|intermediality|literary criticism|literary studies|theatre semiotics|theater semiotics)\b",
    "Ψηφιακές ερευνητικές υποδομές ανθρωπιστικών επιστημών": r"\b(digital humanities infrastructure\w*|DARIAH|CLARIN|SSH research infrastructure\w*|humanities research infrastructure\w*|digital research infrastructure\w* for (?:the )?humanities)\b",
}
TECH_THEMES = {
    "Research Software Engineering": r"\b(research software engineering|scientific software|research software|reproducible research workflows)\b",
    "Cloud, HPC & ερευνητικές υποδομές": r"\b(high performance computing|high-performance computing|HPC|research cloud|scientific computing|research computing|research data infrastructure)\b",
    "DevOps & αυτοματοποίηση έρευνας": r"\b(devops|research workflow automation|scientific workflow\w*|CI/CD|infrastructure automation)\b",
    "AI agents & τεχνητή νοημοσύνη στην έρευνα": r"\b(agentic AI|AI agents?|artificial intelligence in research|AI-assisted research|generative AI|large language models|LLMs)\b",
    "VR/AR, WebXR & immersive πολιτισμός": r"\b(virtual reality|augmented reality|extended reality|mixed reality|WebXR|immersive media|virtual museums?|virtual worlds|immersive storytelling)\b",
    "Computer Graphics & animation": r"\b(computer graphics|computer animation|3D animation|2D animation|digital animation|motion capture|motion synthesis|virtual humans?)\b",
    "Διαδραστικά μέσα & ψηφιακά παιχνίδια": r"\b(interactive media|interactive storytelling|video games?|videogames?|serious games|game design|digital games)\b",
}
THEATRE_HISTORY_THEMES = {
    "Ιστορία υποκριτικής & βιογραφίες ηθοποιών": r"\b(history of acting|acting history|history of actor training|theatrical biographies|theatrical biography|actor biographies|actor biography|actors. biographies|biography of actors)\b",
    "Ιστορία θεατρικών θιάσων & ρεπερτορίου": r"\b(history of theatre companies|history of theater companies|theatre company history|theatrical troupes?|touring theatre|touring theater|travelling repertoires?|traveling repertoires?|theatrical repertoires?|theatre repertoires?|theater repertoires?)\b",
    "Συγκριτική θεατρική ιστορία & πολιτισμική μεταφορά": r"\b(comparative drama|comparative theatre|comparative theater|theatre historiography|theater historiography|transnational theatre|transnational theater|theatrical cultural transfer|theatrical reception|reception of moli[eè]re|theatre periodicals|theater periodicals)\b",
}
DANCE_THEMES = {
    "Ιστορία & θεωρία του χορού": r"\b(dance studies|dance history|history of dance|dance theory|theory of dance|critical dance studies|ethnochoreology|dance historiography)\b",
    "Σύγχρονος χορός & χορογραφία": r"\b(contemporary dance|modern dance|choreograph\w*|dance practice\w*|screendance)\b",
    "Χορευτικά αρχεία & μνήμη": r"\b(dance archives?|dance documentation|dance heritage|dance preservation|dance notation|choreographic archives?|dance and memory|memory and dance|labanotation)\b",
    "Χορός, σώμα & πολιτική": r"\b(dance and politics|dance and power|political dance|politics of dance|choreographic politics|dance and resistance|dance and embodiment|choreography and corporeality|embodied research)\b",
    "Παιδαγωγική του χορού": r"\b(dance education|dance pedagogy|dance teaching|dance training|dance instruction|choreographic pedagogy)\b",
    "Επιμέλεια χορού & φεστιβάλ": r"\b(dance curat\w*|curating dance|choreographic curat\w*|dance festivals?|dance programming|dance criticism)\b",
}
PRODUCTION_THEMES = {
    "Ιστορία σκηνοθεσίας & σκηνική πράξη": r"\b(history of (?:theatre |theater |stage )?directing|directing history|theatre directing|theater directing|stage directing|theatrical directing|directorial practice|directorial historiography)\b",
    "Θεατρική παραγωγή & οικονομία παραστατικών τεχνών": r"\b(theatrical production|theatre production|theater production|performing arts production|performance economies|economics of (?:theatre|theater|performing arts)|performing arts labour|performing arts labor|artistic labour|artistic labor|theatre management|theater management|performing arts management)\b",
    "Πολιτιστική πολιτική & θεατρικοί θεσμοί": r"\b(cultural polic(?:y|ies)|theatre institutions?|theater institutions?|performing arts institutions?|cultural governance|theatre festival management|performing arts governance|cultural management)\b",
}
from specialist_themes import SPECIALIST_THEMES, SPECIALIST_QUERIES, specialist_tags, enrich_specialist

REMAINING_THEMES = {
    "Μεσαιωνικό & αναγεννησιακό θέατρο": r"\b(medieval (theatre|theater|drama)|renaissance (theatre|theater|drama)|early modern (theatre|theater|drama|stage)|venetian crete)\b",
    "Σαιξπηρικές σπουδές & διασκευές": r"\b(shakespeare\w*|shakespearian)\b",
    "Φύλο, ετερότητα & αναπαράσταση στο θέατρο": r"\b(gender|sexuality|queer|feminist|alterity)\b.{0,65}\b(theatre|theater|drama|dramaturgy|performance|literature)\b|\b(theatre|theater|drama|dramaturgy|performance|literature)\b.{0,65}\b(gender|sexuality|queer|feminist|alterity)\b",
    "Παγκόσμια & ευρωπαϊκή δραματολογία": r"\b(world drama|world theatre|european drama|european dramaturgy|modern european theatre|postdramatic theatre|postdramatic theater|strindberg|pirandello|dramatic modernism)\b",
    "Θέατρο-ντοκουμέντο & μαρτυρία": r"\b(documentary theatre|documentary theater|verbatim theatre|verbatim theater|testimonial theatre|documentary performance|theatre of testimony)\b",
    "Θέατρο, κινηματογράφος & διαμεσικότητα": r"\b(theatre and (film|cinema)|theater and (film|cinema)|film and theatre|intermedial theatre|intermedial performance|theatre intermediality|theatrical remediation)\b",
    "Σκηνογραφία νέων μέσων & site-specific performance": r"\b(digital scenography|multimedia scenography|new media scenography|site-specific (theatre|theater|performance)|public space performance|immersive scenography|virtual scenography)\b",
    "Στρατηγική διοίκηση & καινοτομία πολιτισμού": r"\b(arts|cultur\w*|creative industries|museum\w*|performing arts)\b.{0,65}\b(management|organizational innovation|organisational innovation|strategy|entrepreneurship|business model\w*)\b|\b(management|strategy|innovation|entrepreneurship)\b.{0,65}\b(cultural organisations?|cultural organizations?|creative industries|performing arts)\b",
    "Αρχαία φιλοσοφία & ψυχολογία του δράματος": r"\b(ancient greek philosophy|ancient philosophy|sophistic movement|sophists|psychology of (ancient |greek )?(drama|tragedy|comedy))\b",
    "Νεοελληνική λογοτεχνία & διδακτική": r"\b(modern greek literature|modern greek poetry|postwar greek poetry|greek literary studies|literature pedagogy|literature teaching|teaching literature|literary education)\b",
    "Επιθεώρηση, κωμωδία & δημοφιλή θεάματα": r"\b(theatrical revue|musical revue|popular theatre|popular theater|popular entertainment|greek comedy|comic theatre|comic theater|comedy studies|comic performance)\b",
    "Μεσογειακές σπουδές & πολιτισμικές ανταλλαγές": r"\b(mediterranean studies|mediterranean cultural history|mediterranean theatre|mediterranean theater|mediterranean cultural exchange\w*|mediterranean heritage)\b",
}
THEMES = {**SOCIAL_THEMES,**PERFORMANCE_THEMES,**CLASSICS_THEMES,**DRAMA_EDU_THEMES,**VISUAL_THEMES,**PHILOSOPHY_THEMES,**HISTORY_THEMES,**TEXT_THEMES,**TECH_THEMES,**THEATRE_HISTORY_THEMES,**DANCE_THEMES,**PRODUCTION_THEMES,**REMAINING_THEMES,**SPECIALIST_THEMES,
    "Θέατρο & παραστατικές τέχνες": r"\b(theatre|theater|performing arts|dramaturgy|scenography|dance|performance studies)\b",
    "Πολιτισμός & κληρονομιά": r"\b(cultural heritage|cultural and creative|creative industries|cultural diversity|culture|museums?|archives?)\b",
    "Ανθρωπιστικές επιστήμες": r"\b(humanities|arts and humanities|social sciences|historical research|philosophy)\b",
    "Ψηφιακές ανθρωπιστικές επιστήμες": r"\b(digital humanities|digital heritage|digital cultural|virtual museums?|immersive cultural|digitisation|digitization)\b",
    "Εκπαίδευση & τέχνες": r"\b(arts education|cultural education|creative education|theatre education|theater education)\b",
}
QUERIES = ["theatre","performing arts","cultural heritage","cultural and creative","humanities","digital heritage","arts education","creative europe","culture","digital humanities","Marie Sklodowska Curie","HORIZON-CL2","HORIZON-ERC","ERC","HORIZON-MSCA","HORIZON-INFRA","HORIZON-WIDERA","HORIZON-CL4 virtual worlds","HORIZON-CL2-2027-01-HERITAGE","HORIZON-CL2-2027-02-HERITAGE","performing arts cultural and creative industries","theatre education digital","drama pedagogy","digital pedagogy arts education","immersive learning","ERASMUS-EDU digital education","applied theatre","community theatre","diaspora theatre","arts-based research","modern Greek studies","theatre sociology","CERV-2026-CITIZENS-REM-HISTMIGRATION","ERASMUS-JMO-HEI-TCH-RSCH-MODULE","actor training","Stanislavski","performance studies ancient drama","practice as research performing arts","theatre social inclusion","theatre mental health disability","artistic residencies","ancient Greek drama","classical reception","theatre translation","theatre criticism","theatre semiotics","digital cultural heritage archives","creative writing theatre pedagogy","drama language learning","arts based curriculum","theatre for young audiences","ERASMUS-EDU-2027-PEX-TEACH-ACA","scenography costume design","theatre architecture performance space","theatre visual arts","political theatre spectacle","performing arts collections museum education","performance philosophy","theatre theory contemporary dramaturgy","Deleuze theatre","ecodramaturgy environmental humanities","posthumanism performing arts","biopolitics theatre","book history publishing history","intellectual history circulation of ideas","modern European cultural history","colonial history archives","history of political ideologies","Greek Revolution philhellenism","computational literary studies","corpus linguistics humanities","translation studies","language technology cultural heritage","comparative literature semiotics","digital humanities research infrastructures","research software humanities","scientific computing research infrastructure humanities","research workflow automation","AI agents cultural heritage","virtual reality performing arts","computer animation cultural heritage","interactive storytelling serious games","history of acting theatre","theatre company history repertoire","comparative theatre historiography","dance studies dance history","contemporary dance choreography","dance archives memory","dance politics embodiment","dance pedagogy","dance curation festivals","history of theatre directing","theatrical production performance economies","cultural policy performing arts institutions","early modern renaissance theatre","Shakespeare studies","gender theatre performance","European world dramaturgy","documentary verbatim theatre","theatre cinema intermediality","digital scenography site-specific performance","cultural management arts innovation","ancient philosophy drama","modern Greek literature pedagogy","popular theatre revue comedy","Mediterranean cultural history","research software engineering","open source scientific software","European Open Science Cloud","EOSC Federation","HORIZON-INFRA EOSC","EuroHPC AI Factories software","HORIZON-JU-EUROHPC","scientific workflow orchestration","HORIZON-RAISE AI in science","open source cloud infrastructure","virtual worlds XR","HORIZON-CL4 AI agents"]
QUERIES.extend(SPECIALIST_QUERIES)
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
    if key.startswith("ERASMUS-"): return "Erasmus+"
    if key.startswith("CERV-"): return "CERV"
    return "Λοιπά ευρωπαϊκά προγράμματα"

DIRECT = r"\b(theatre|theater|theatrical|performing arts|dramaturg\w*|scenograph\w*|stage performance|dramatic literature|drama education|playwright\w*|dance)\b"
RELATED = r"\b(cultural heritage|cultural and creative|creative (industries|economy|sectors)|cultural (industries|participation|education|diversity|expression)|digital humanities|digital heritage|arts education|artistic research|arts-based research|literary works|virtual worlds|museums?|heritage institutions|cultural memory|social history of art)\b"
EXCLUDE = r"\b(journalism|media freedom|news media|film distribution|film sales|cinema networks|physical chemistry|battery|neurorehabilitation|neurorehab|radiocarbon|climate preparedness|china.s science and technology)\b"
GENERAL = r"\b(ERC (starting|consolidator|advanced|synergy|proof of concept)|postdoctoral fellowships|doctoral networks|cofund|choose europe for science|staff exchanges|widening participation|twinning|teaming)\b"
EDU_TAG = "Ψηφιακή θεατρική εκπαίδευση"
PEDAGOGY = r"\b(education|educational|pedagog\w*|teaching|learning|teacher training|didactic\w*)\b"
DIGITAL = r"\b(digital|virtual|immersive|multimedia|interactive|AI|artificial intelligence|technology|technologies|e-learning|XR|VR|AR)\b"
ART = r"\b(theatre|theater|drama|performing arts|arts education|artistic|cultural heritage|creative arts)\b"
def education_match(text):
    return bool(re.search(PEDAGOGY,text,re.I) and re.search(DIGITAL,text,re.I) and re.search(ART,text,re.I))

# Reviewed 2027 topics: official ERC pages and national Horizon contact points.
# Budgets for Cluster 2 are topic totals, NOT awards per project.
FUNDING_TOPICS = [
    ("HORIZON-CL2-2027-02-HERITAGE-09-TWO-STAGE","Impact-driven research on cultural heritage, arts and cultural and creative industries","2027-03-02","2027-05-04","research","20 εκατ. € συνολικός προϋπολογισμός θεματικής","RIA",["Θέατρο & παραστατικές τέχνες","Πολιτισμός & κληρονομιά","Αρχαίο δράμα & κλασική πρόσληψη","Θεατρική ιστορία & κριτική","Ιστορία υποκριτικής & βιογραφίες ηθοποιών","Ιστορία θεατρικών θιάσων & ρεπερτορίου","Συγκριτική θεατρική ιστορία & πολιτισμική μεταφορά","Ιστορία σκηνοθεσίας & σκηνική πράξη","Ιστορία & θεωρία του χορού","Νεοελληνικές σπουδές","Νεότερη ευρωπαϊκή & ελληνική ιστορία","Ψηφιακά αρχεία & τεκμηρίωση","Ψηφιακές ανθρωπιστικές επιστήμες","Ψηφιακές ερευνητικές υποδομές ανθρωπιστικών επιστημών","VR/AR, WebXR & immersive πολιτισμός","Ψηφιακή θεατρική εκπαίδευση","Εκπαίδευση & τέχνες","Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών","Θέατρο για παιδιά & νέους","Θέατρο & γλωσσική εκπαίδευση","Εφαρμοσμένο & κοινοτικό θέατρο","Θέατρο & κοινωνική συμπερίληψη","Κοινωνιολογία του θεάτρου","Θέατρο της διασποράς & μετανάστευση","Υποκριτική & σκηνοθεσία","Performance Studies & αρχαίο δράμα","Καλλιτεχνική έρευνα","Καλλιτεχνική πρακτική ως έρευνα","Σκηνογραφία & ενδυματολογία","Θεατρική αρχιτεκτονική & χώρος","Θέατρο & εικαστικές τέχνες","Φιλοσοφία & θεωρία του θεάτρου","Σύγχρονη φιλοσοφία & αισθητική","Σύγχρονη δραματουργία & τραγικό","Οικοφιλοσοφία & οικοκριτική των τεχνών","Μεταανθρωπισμός, ζωικότητα & ετερότητα","Ιστορία βιβλίου & εκδόσεων","Ιστορία ιδεών & διανόησης","Ελληνική Επανάσταση & φιλελληνισμός","Μεταφρασεολογία & τεχνολογία μετάφρασης","Υπολογιστική ανάλυση κειμένων & σωμάτων κειμένων","Ψηφιακές λογοτεχνικές σπουδές","Σύγχρονος χορός & χορογραφία","Θεατρική παραγωγή & οικονομία παραστατικών τεχνών","Πολιτιστική πολιτική & θεατρικοί θεσμοί","Χορευτικά αρχεία & μνήμη"],"Ανοικτή θεματική με ελευθερία επιλογής ερευνητικού αντικειμένου. Οι ετικέτες είναι δυνητικές εφαρμογές, όχι ρητές απαιτήσεις. Απαιτούνται πρωτότυπα ευρήματα, τεκμηριωμένος κοινωνικός/πολιτιστικός αντίκτυπος ή βιώσιμη καινοτομία και κατάλληλη σύμπραξη. Δεύτερο στάδιο 30/9/2027 μόνο για επιτυχόντες πρώτου σταδίου."),
    ("HORIZON-CL2-2027-01-HERITAGE-08","Safeguarding & transmission of intangible cultural heritage","2027-05-13","2027-09-23","research","12 εκατ. € συνολικά","RIA",["Θέατρο & παραστατικές τέχνες","Πολιτισμός & κληρονομιά","Αρχαίο δράμα & κλασική πρόσληψη","Θεατρική ιστορία & κριτική","Ιστορία υποκριτικής & βιογραφίες ηθοποιών","Ιστορία θεατρικών θιάσων & ρεπερτορίου","Συγκριτική θεατρική ιστορία & πολιτισμική μεταφορά","Ιστορία σκηνοθεσίας & σκηνική πράξη","Ιστορία & θεωρία του χορού","Νεοελληνικές σπουδές","Νεότερη ευρωπαϊκή & ελληνική ιστορία","Ψηφιακά αρχεία & τεκμηρίωση","Ψηφιακές ανθρωπιστικές επιστήμες","Ψηφιακές ερευνητικές υποδομές ανθρωπιστικών επιστημών","VR/AR, WebXR & immersive πολιτισμός","Υποκριτική & σκηνοθεσία","Χορευτικά αρχεία & μνήμη","Σύγχρονος χορός & χορογραφία","Παιδαγωγική του χορού","Σκηνογραφία & ενδυματολογία","Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών","Οικοφιλοσοφία & οικοκριτική των τεχνών"],"Διαφύλαξη και μετάδοση ζωντανής άυλης κληρονομιάς, ψηφιακές/οπτικοακουστικές μέθοδοι τεκμηρίωσης, διαγενεακή μετάδοση. Θεατρική ή χορευτική πρόταση πρέπει να αποδεικνύει σύνδεση με άυλη κληρονομιά, όχι απλή ψηφιοποίηση αρχείων."),
    ("HORIZON-CL2-2027-01-HERITAGE-04","Culture, heritage and creative industries for health and well-being","2027-05-13","2027-09-23","research","16 εκατ. € συνολικά","RIA",["Θέατρο & παραστατικές τέχνες","Πολιτισμός & κληρονομιά","Εφαρμοσμένο & κοινοτικό θέατρο","Θέατρο & κοινωνική συμπερίληψη","Κοινωνιολογία του θεάτρου","Θέατρο της διασποράς & μετανάστευση","Υποκριτική & σκηνοθεσία","Καλλιτεχνική πρακτική ως έρευνα","Σύγχρονος χορός & χορογραφία","Χορός, σώμα & πολιτική"],"Έρευνα για επιδράσεις πολιτιστικής εμπειρίας στην υγεία και ευημερία. Θεατρική/χορευτική παρέμβαση με αξιολόγηση αποτελεσμάτων και συνεργασία με κατάλληλους ειδικούς υγείας ή κοινωνικούς φορείς."),
    ("HORIZON-CL2-2027-01-HERITAGE-05","Re-imagining the creative economy: cultural and creative sectors and the social economy","2027-05-13","2027-09-23","research","10,5 εκατ. € συνολικά","RIA",["Θέατρο & παραστατικές τέχνες","Πολιτισμός & κληρονομιά","Θεατρική παραγωγή & οικονομία παραστατικών τεχνών","Πολιτιστική πολιτική & θεατρικοί θεσμοί","Κοινωνιολογία του θεάτρου","Εφαρμοσμένο & κοινοτικό θέατρο","Επιμέλεια χορού & φεστιβάλ","Ιστορία βιβλίου & εκδόσεων"],"Έρευνα και δοκιμή μοντέλων κοινωνικής οικονομίας στις πολιτιστικές και δημιουργικές βιομηχανίες. Όχι καθαρά ιστορική μελέτη."),
    ("HORIZON-CL2-2027-01-HERITAGE-07","Societal impact of cultural heritage","2027-05-13","2027-09-23","research","15 εκατ. € συνολικά","RIA",["Θέατρο & παραστατικές τέχνες","Πολιτισμός & κληρονομιά","Εφαρμοσμένο & κοινοτικό θέατρο","Θέατρο & κοινωνική συμπερίληψη","Κοινωνιολογία του θεάτρου","Θέατρο της διασποράς & μετανάστευση","Θέατρο για παιδιά & νέους","Θέατρο, πολιτική & θέαμα","Μουσειολογία & επιμέλεια εκθέσεων","Ιστορία ιδεών & διανόησης","Αποικιοκρατία & μεταποικιακή ιστορία"],"Ερευνητική πρόταση σε μία από τις προβλεπόμενες περιοχές: πρόσβαση νέων, φύλο/ταυτότητα ή κληρονομιά και κοινωνική συνοχή/ασφάλεια. Θεατρικά παραδείγματα μόνο με σαφή σύνδεση με τον επιλεγμένο άξονα."),
    ("HORIZON-CL2-2027-01-TRANSFO-05","The effective use of AI in learning environments in pre-primary and primary education","2027-05-13","2027-09-23","research","12 εκατ. € συνολικά","RIA",["Ψηφιακή θεατρική εκπαίδευση","Εκπαίδευση & τέχνες","Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών","Θέατρο για παιδιά & νέους","Θέατρο & γλωσσική εκπαίδευση","AI agents & τεχνητή νοημοσύνη στην έρευνα"],"Αξιολόγηση AI στη νηπιακή και πρωτοβάθμια εκπαίδευση. Δυνητική θεατρική παιδαγωγική μόνο για αυτές τις ηλικίες, με εμπειρική αξιολόγηση και δεοντολογία."),
    ("HORIZON-CL2-2027-01-HERITAGE-02","AI4Creatives Support Platform: embracing a fair AI revolution","2027-05-13","2027-09-23","project","5 εκατ. € συνολικά","CSA",["Θέατρο & παραστατικές τέχνες","Πολιτισμός & κληρονομιά","Research Software Engineering","Cloud, HPC & ερευνητικές υποδομές","DevOps & αυτοματοποίηση έρευνας","AI agents & τεχνητή νοημοσύνη στην έρευνα","Γλωσσική τεχνολογία & NLP στις ανθρωπιστικές επιστήμες","Μεταφρασεολογία & τεχνολογία μετάφρασης","Computer Graphics & animation","Διαδραστικά μέσα & ψηφιακά παιχνίδια"],"Δημιουργία ευρωπαϊκής πλατφόρμας υποστήριξης AI για δημιουργικούς κλάδους με δίκτυο φορέων και τεχνολογικών εταίρων. Δράση συντονισμού και υποστήριξης (CSA), όχι RIA."),
    ("ERC-2027-COG","ERC Consolidator Grant 2027","2026-09-24","2027-01-12","research","Έως 2 εκατ. € βασική επιχορήγηση / 5 έτη","ERC",["Οριζόντιες ερευνητικές ευκαιρίες"],"Έρευνα αιχμής σε οποιοδήποτε πεδίο. Συνήθως 5–15 έτη από υποστήριξη διδακτορικού, με προβλεπόμενες εξαιρέσεις. Ατομικός PI με επιλέξιμο φορέα υποδοχής."),
    ("ERC-2027-ADG","ERC Advanced Grant 2027","2027-05-27","2027-08-26","research","Έως 2,5 εκατ. € βασική επιχορήγηση / 5 έτη","ERC",["Οριζόντιες ερευνητικές ευκαιρίες"],"Έρευνα αιχμής σε οποιοδήποτε πεδίο. Για καταξιωμένους ενεργούς ερευνητές με σημαντικό ιστορικό επιτευγμάτων. Ατομικός PI με επιλέξιμο φορέα υποδοχής."),
    ("ERC-2027-SYG","ERC Synergy Grant 2027","2027-02-17","2027-05-11","research","Έως 10 εκατ. € βασική επιχορήγηση / 6 έτη","ERC",["Οριζόντιες ερευνητικές ευκαιρίες"],"Έρευνα αιχμής σε οποιοδήποτε πεδίο. 2–4 κύριοι ερευνητές με συμπληρωματική τεχνογνωσία και ερευνητικό πρόβλημα που απαιτεί κοινή προσπάθεια."),
]
FUNDING_BY_ID = {x[0]:x for x in FUNDING_TOPICS}

def funding_enrich(item):
    key=item["id"].upper()
    topic=FUNDING_BY_ID.get(key)
    if topic:
        _,title,opening,deadline,kind,budget,action,tags,reason=topic
        item["themes"]=list(dict.fromkeys(item["themes"]+tags))
        item.update(funding_kind=kind, funding_amount=budget, action_type=action,
                    reason=reason, relevance="general" if action=="ERC" else "related",
                    match_type="general" if action=="ERC" else "curated_scope")
        if action=="RIA":
            item["applicant_note"]="Κατά κανόνα τουλάχιστον 3 ανεξάρτητοι φορείς από 3 διαφορετικές επιλέξιμες χώρες, τουλάχιστον ένας από κράτος μέλος ΕΕ. ΕΚΠΑ δυνητικά συντονιστής ή εταίρος· ελέγξτε ειδικούς όρους."
        if key.endswith("TWO-STAGE"):
            item["deadline"]=deadline
            item["deadlines"]=[deadline]
            item["second_stage"]="2027-09-30"
    elif item.get("category")=="Χρηματοδότηση":
        if key.startswith("KA220-"):
            item.update(funding_kind="project",funding_amount="120.000 / 250.000 / 400.000 € ανά έργο",applicant_note="Εκπαιδευτική σύμπραξη, κατά κανόνα τουλάχιστον 3 οργανισμοί από 3 επιλέξιμες χώρες. Δεν είναι αποκλειστικά επιστημονική έρευνα.")
            if key=="KA220-HED-2027":
                item["themes"]=list(dict.fromkeys(item["themes"]+["Ψηφιακή θεατρική εκπαίδευση","Εκπαίδευση & τέχνες","Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών","Θέατρο για παιδιά & νέους","Θέατρο & γλωσσική εκπαίδευση","Εφαρμοσμένο & κοινοτικό θέατρο","Θέατρο & κοινωνική συμπερίληψη","Κοινωνιολογία του θεάτρου","Θέατρο της διασποράς & μετανάστευση","Υποκριτική & σκηνοθεσία","Ψηφιακές ανθρωπιστικές επιστήμες","Παιδαγωγική του χορού","Καλλιτεχνική έρευνα"]))
        elif key.startswith(("CREA-","ERASMUS-","CERV-")) or item.get("programme")=="DARIAH-EU":
            item["funding_kind"]="project"
        else:
            item.setdefault("funding_kind","unclassified")
    return item

def reviewed_funding(today):
    for id,title,opening,deadline,kind,budget,action,tags,reason in FUNDING_TOPICS:
        if deadline<today.isoformat(): continue
        yield funding_enrich({"id":id,"title":title,"url":PORTAL+id,"deadline":deadline,
            "deadlines":[deadline],"programme":"Horizon Europe","source":"Επίσημο πρόγραμμα εργασίας / ERC",
            "category":"Χρηματοδότηση","themes":[],"status":"editorial","call_status":"forthcoming" if opening>today.isoformat() else "open",
            "opening_date":opening,"checked_on":"2026-12-12"})

def classify(key,title,description):
    if key in FUNDING_BY_ID:
        topic=FUNDING_BY_ID[key]
        return ("general" if topic[6]=="ERC" else "related",topic[8])

    if key=="ERASMUS-EDU-2027-PEX-TEACH-ACA":
        return "general","Επιμόρφωση νέων εκπαιδευτικών και σχολικών στελεχών· ψηφιακές και συμπεριληπτικές μέθοδοι. Δυνητική εφαρμογή θεατρικής παιδαγωγικής με επιλέξιμη σύμπραξη."

    if key=="CERV-2026-CITIZENS-REM-HISTMIGRATION":
        return "related","Ιστορική μνήμη και μετανάστευση · δυνατότητα κοινοτικού θεάτρου ως μεθόδου, όχι υποχρεωτικό αντικείμενο"
    if key=="ERASMUS-JMO-2027-HEI-TCH-RSCH-MODULE":
        return "general","Διδασκαλία και έρευνα για την ΕΕ · το θέατρο μπορεί να χρησιμοποιηθεί ως παιδαγωγική μέθοδος μόνο με σαφή σύνδεση με ευρωπαϊκές σπουδές"
    # Audited noise: generic technical infrastructure, unrelated sectors, 
    # and programmes with only incidental cultural words in their descriptions.
    if key.startswith(("HORIZON-NATURE-","HORIZON-BRIDGING-","HORIZON-NEB-","ERASMUS-JMO-")): return None
    if key in {"HORIZON-CL4-2027-04-HUMAN-01","HORIZON-CL4-2027-04-DATA-08","HORIZON-CL2-2027-01-TRANSFO-06","CERV-2026-CITIZENS-REM-GENCRIME-1"}: return None
    if key.startswith("ERASMUS-EDU-") and "CBHE" in key: return None
    if re.search(r"\b(hardware components|telco edge cloud|modular construction|biodiversity)\b",title,re.I): return None
    if education_match(title): return "related","Ψηφιακά μέσα και εκπαίδευση στις τέχνες"
    if key in {"HORIZON-CL2-2027-01-HERITAGE-03","HORIZON-CL2-2027-01-HERITAGE-06","HORIZON-CL4-2027-04-HUMAN-02"}:
        return "review","Πιθανή εφαρμογή στον πολιτισμό · απαιτείται ειδικός έλεγχος αντικειμένου"

    if re.search(EXCLUDE,title,re.I): return None
    if key.startswith(("CREA-MEDIA-","CREA-CROSS-")):
        if not re.search(r"\b(immersive content|creative innovation lab|virtual worlds)\b",title,re.I): return None
        return "related","Εφαρμοσμένη δημιουργική τεχνολογία · απαιτείται επιλέξιμος εταίρος"
    if any(re.search(p,title,re.I) for p in TECH_THEMES.values()) and re.search(r"\b(humanities|cultural heritage|digital culture|theatre|theater|performing arts|creative industries|digital arts|artistic research|museums?|literature|heritage collections)\b",title,re.I):
        return "related","Ερευνητική ή δημιουργική τεχνολογία με ρητή σύνδεση με τέχνες, πολιτισμό ή ανθρωπιστικές επιστήμες"
    if re.search(PHILOSOPHY_THEMES["Φιλοσοφία & θεωρία του θεάτρου"],title,re.I) or re.search(PHILOSOPHY_THEMES["Σύγχρονη δραματουργία & τραγικό"],title,re.I): return "related","Θεωρία, φιλοσοφία ή σύγχρονη δραματουργία"
    if any(re.search(p,title,re.I) for p in PHILOSOPHY_THEMES.values()) and re.search(r"\b(theatre|theater|drama|performance|arts|artistic|literature|humanities|aesthetics)\b",title,re.I): return "related","Διεπιστημονική φιλοσοφική ή οικοκριτική έρευνα στις τέχνες και τις ανθρωπιστικές επιστήμες"
    if any(re.search(TEXT_THEMES[t],title,re.I) for t in ("Ψηφιακές λογοτεχνικές σπουδές","Μεταφρασεολογία & τεχνολογία μετάφρασης","Συγκριτική λογοτεχνία & σημειωτική","Ψηφιακές ερευνητικές υποδομές ανθρωπιστικών επιστημών")): return "related","Συνάφεια με λογοτεχνία, μετάφραση ή ψηφιακές ερευνητικές υποδομές"
    if any(re.search(p,title,re.I) for p in TEXT_THEMES.values()) and re.search(r"\b(humanities|cultural heritage|literature|literary|theatre|theater|historical|archives?|translation|corpus linguistics)\b",title,re.I): return "related","Γλωσσική ή υπολογιστική έρευνα συναφής με τις ανθρωπιστικές επιστήμες"
    if any(re.search(p,title,re.I) for p in DANCE_THEMES.values()):
        return "related","Σπουδές χορού, χορογραφία, χορευτική μνήμη, επιμέλεια ή παιδαγωγική"
    if specialist_tags(title):
        return "related","Εξειδικευμένη θεματική συνάφεια από τον τίτλο· ελέγξτε τους όρους"
    if any(re.search(p,title,re.I) for p in REMAINING_THEMES.values()):
        return "related","Συνάφεια με ειδικό πεδίο θεατρολογίας, λογοτεχνίας, πολιτιστικής ιστορίας ή διοίκησης"
    if any(re.search(p,title,re.I) for p in PRODUCTION_THEMES.values()):
        return "related","Ιστορία σκηνοθεσίας, θεατρική παραγωγή ή πολιτιστική πολιτική και θεσμοί"
    if any(re.search(p,title,re.I) for p in THEATRE_HISTORY_THEMES.values()): return "related","Ιστορία υποκριτικής, θιάσων, θεατρικού ρεπερτορίου ή συγκριτική θεατρική ιστορία"
    if any(re.search(p,title,re.I) for p in HISTORY_THEMES.values()): return "related","Ιστορική έρευνα συναφής με την ιστορία βιβλίου, διανόησης, πολιτισμού ή νεότερης Ελλάδας"
    if any(re.search(p,title,re.I) for p in VISUAL_THEMES.values()): return "related","Συνάφεια με σκηνογραφία, θεατρικό χώρο, πολιτικό θέατρο ή μουσειακές σπουδές"
    if any(re.search(p,title,re.I) for p in DRAMA_EDU_THEMES.values()): return "related","Συνάφεια με θεατρική παιδαγωγική, γραφή ή θέατρο για νεανικά κοινά"
    if any(re.search(p,title,re.I) for p in CLASSICS_THEMES.values()): return "related","Συνάφεια με κλασικές σπουδές, θεατρική μετάφραση ή ψηφιακή τεκμηρίωση"
    if any(re.search(p,title,re.I) for p in PERFORMANCE_THEMES.values()): return "related","Συνάφεια με υποκριτική, παραστασιακή έρευνα ή κοινωνική συμπερίληψη μέσω τέχνης"
    if any(re.search(p,title,re.I) for p in SOCIAL_THEMES.values()): return "related","Συνάφεια με κοινωνικές ή νεοελληνικές σπουδές και τέχνες"
    if re.search(DIRECT,title,re.I): return "direct","Ρητή αναφορά σε θέατρο ή παραστατικές τέχνες στον τίτλο"
    if re.search(RELATED,title,re.I): return "related","Συναφές πολιτιστικό ή δημιουργικό αντικείμενο στον τίτλο"
    if key.startswith(("HORIZON-ERC-","ERC-","HORIZON-MSCA-","HORIZON-WIDERA-")) and re.search(GENERAL,title,re.I):
        return "general","Οριζόντιο πρόγραμμα · όχι ειδικά για θέατρο"
    if key.startswith("HORIZON-CL2-") and "-HERITAGE-" in key:
        return "related","Θεματική πολιτιστικής κληρονομιάς και δημιουργικότητας του Cluster 2"
    # Isolated words in long descriptions are insufficient. Retain explicit
    # arts/theatre or cultural-sector evidence only as a review candidate.
    match = re.search(DIRECT,description,re.I) or re.search(RELATED,description,re.I)
    if match:
        context = description[max(0,match.start()-100):match.end()+100]
        if re.search(r"\b(healthcare|clinical|medical|neuro\w*|patients?|surgery|chemical|bacteria|agriculture)\b",title,re.I): return None
        return "review","Πιθανή συνάφεια από περιγραφή: "+ " ".join(context.split())[:220]
    return None

def technical_match(key,title):
    if not key.startswith(("HORIZON-INFRA-","HORIZON-CL4-","HORIZON-JU-EUROHPC-","HORIZON-RAISE-","DIGITAL-")): return []
    if re.search(r"\b(healthcare|clinical|medical|patients?|agriculture|biodiversity|batteries|semiconductors?|photovoltaics?|defen[cs]e|weapons?|spacecraft|telco edge cloud)\b",title,re.I): return []
    return [label for label,pattern in TECH_THEMES.items() if re.search(pattern,title,re.I)] or (["Cloud, HPC & ερευνητικές υποδομές","Research Software Engineering"] if re.search(r"\b(EOSC|European Open Science Cloud|AI Factories|EuroHPC)\b",title,re.I) else [])

def normalise(row, today):
    m = row.get("metadata", {})
    if not isinstance(m, dict): return None
    statuses = {str(v) for v in values(m, "status")}
    if not statuses.intersection({"31094501", "31094502"}): return None
    call_status = "open" if "31094502" in statuses else "forthcoming"
    if "1" not in [str(v) for v in values(m, "type")]: return None
    title = first(m, "title")
    identifier = first(m, "identifier") or first(m, "topicAbbreviation")
    if not title or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{3,159}", identifier): return None
    programme = programme_of(identifier)
    key = identifier.upper()
    tags = [label for label, pattern in THEMES.items() if re.search(pattern, title, re.I)]
    description = " ".join(first(m, k) for k in ("descriptionByte", "description", "summary", "keywords"))
    description = html.unescape(re.sub(r"<[^>]*>", " ", description))
    classification = classify(key,title,description)
    technical_only=False
    if not classification or classification[0]=="review":
        tech=technical_match(key,title)
        if tech:
            tags=tech
            classification=("related","Τεχνολογική ερευνητική πρόσκληση· όχι ειδικά για θέατρο. Ελέγξτε αντικείμενο και επιλεξιμότητα.")
            technical_only=True
        elif not classification: return None
    relevance, reason = classification
    match_type = "general" if relevance == "general" else ("description" if relevance == "review" else "title")
    if not tags:
        tags = [label for label, pattern in THEMES.items() if re.search(pattern, description, re.I)] if relevance == "review" else []
    if key=="CREA-CULT-2027-LIT": reason="Μετάφραση, έκδοση και διανομή ευρωπαϊκής λογοτεχνίας, συμπεριλαμβανομένων θεατρικών έργων. Αφορά φορείς βιβλίου και εκδόσεων· τουλάχιστον πέντε επιλέξιμα έργα. Δεν είναι επιχορήγηση απλής ακαδημαϊκής έρευνας."
    if not tags: tags = ["Οριζόντιες ερευνητικές ευκαιρίες" if relevance == "general" else "Πολιτισμός & κληρονομιά"]
    if key=="CREA-CULT-2027-LIT": tags.extend(["Θεατρική μετάφραση & δραματουργία"])
    if key=="CERV-2026-CITIZENS-REM-HISTMIGRATION": tags.extend(["Θέατρο της διασποράς & μετανάστευση","Εφαρμοσμένο & κοινοτικό θέατρο"])
    if key=="ERASMUS-JMO-2027-HEI-TCH-RSCH-MODULE": tags.extend(["Εφαρμοσμένο & κοινοτικό θέατρο","Εκπαίδευση & τέχνες"])
    if key=="ERASMUS-EDU-2027-PEX-TEACH-ACA": tags.extend(["Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών",EDU_TAG,"Εκπαίδευση & τέχνες","Θέατρο & κοινωνική συμπερίληψη"])
    tags=list(dict.fromkeys(tags))
    if education_match(title) or (education_match(description) and relevance=="review"): tags.append(EDU_TAG)
    if key.startswith("HORIZON-CL2-"): tags.append("Cluster 2 · Πολιτισμός & κοινωνία")
    opening = ""
    for field in ("startDate","openingDate","callOpeningDate"):
        raw = first(m,field)
        try:
            opening = dt.date.fromisoformat(raw[:10]).isoformat()
            break
        except ValueError: pass
    dates = []
    for value in values(m, "deadlineDate"):
        try: dates.append(dt.date.fromisoformat(str(value)[:10]))
        except ValueError: pass
    future = sorted(set(d for d in dates if d >= today))
    if not future: return None
    item = {"id":identifier, "title":title, "url":PORTAL+urllib.parse.quote(identifier, safe=""), "deadline":future[0].isoformat(), "deadlines":[d.isoformat() for d in future], "source":"EU Funding & Tenders", "category":"Χρηματοδότηση", "programme":programme, "themes":tags, "status":"automatic", "match_type":match_type, "relevance":relevance, "reason":reason, "call_status":call_status, "opening_date":opening, "checked_on":today.isoformat()}
    # A second-stage deadline is not a new opportunity to enter a two-stage call.
    if key.endswith("TWO-STAGE") and key in FUNDING_BY_ID and FUNDING_BY_ID[key][3]<today.isoformat(): return None
    # Use explicit action type from the API only when it is readable, not numeric IDs.
    action=" ".join(first(m,k) for k in ("typeOfAction","typeOfActionLabel","actionType","actionTypeLabel"))
    if re.search(r"\b(HORIZON-RIA|Research and Innovation Actions?)\b",action,re.I):
        item["funding_kind"]="research"
    elif re.search(r"\b(HORIZON-(?:IA|CSA)|Innovation Actions?|Coordination and Support Actions?)\b",action,re.I):
        item["funding_kind"]="project"
    if technical_only: item["technical_only"]=True
    return funding_enrich(item)

# Six independent queries may be in flight, with one shared request-start
# budget. These conservative client limits are not official server quotas.
MAX_QUERY_WORKERS = 6
REQUEST_INTERVAL = 0.5
# A rate-limited response pauses subsequent requests or ends this run's collection
# if the server requests a longer delay. No aggressive automatic retries.
_request_lock = threading.Lock()
_next_request = 0.0
_rate_stop = False

def wait_for_request():
    global _next_request
    while True:
        with _request_lock:
            if _rate_stop: raise RuntimeError("API rate limit: remaining requests skipped")
            now = time.monotonic()
            delay = _next_request - now
            if delay <= 0:
                _next_request = now + REQUEST_INTERVAL
                return
        # Release the lock while waiting so a 429 received by another worker
        # can extend the shared cooldown before any new request starts.
        time.sleep(delay)

def rate_limit_pause(header):
    global _next_request, _rate_stop
    try:
        delay = float(header)
    except (ValueError, TypeError):
        try:
            delay = (parsedate_to_datetime(header)-dt.datetime.now(dt.timezone.utc)).total_seconds()
        except (ValueError, TypeError, OverflowError):
            delay = 60.0
    with _request_lock:
        if delay > 120:
            _rate_stop = True
        else:
            _next_request = max(_next_request, time.monotonic()+max(2.0,delay))

def search(term, page):
    query = {"bool":{"must":[{"terms":{"type":["1"]}},{"terms":{"status":["31094501","31094502"]}}]}}
    boundary = uuid.uuid4().hex
    fields = {"query":query, "languages":["en"]}
    body = "".join("--"+boundary+"\r\nContent-Disposition: form-data; name=\""+key+"\"\r\nContent-Type: application/json\r\n\r\n"+json.dumps(value)+"\r\n" for key,value in fields.items())+"--"+boundary+"\r\nContent-Disposition: form-data; name=\"displayLanguage\"\r\nContent-Type: text/plain\r\n\r\nen\r\n"+"--"+boundary+"--\r\n"
    url = API+"?"+urllib.parse.urlencode({"apiKey":"SEDIA","text":term,"pageSize":50,"pageNumber":page,"sortBy":"deadlineDate","orderBy":"DESC"})
    req = urllib.request.Request(url, data=body.encode(), headers={"Content-Type":"multipart/form-data; boundary="+boundary,"Accept":"application/json","User-Agent":"ResearchOpportunitiesPilot/0.1"})
    wait_for_request()
    try:
        with urllib.request.urlopen(req,timeout=25) as response:
            obj=json.load(response)
    except urllib.error.HTTPError as exc:
        if exc.code==429: rate_limit_pause(exc.headers.get("Retry-After") if exc.headers else None)
        raise
    if not isinstance(obj.get("results"),list): raise ValueError("Unexpected API response schema")
    return obj["results"], obj.get("totalResults")

def editorial_calls(today):
    entries=[
        ("ERASMUS-JMO-2027-HEI-TCH-RSCH-MODULE","Jean Monnet Modules 2027","https://erasmus-plus.ec.europa.eu/programme-guide/part-b/jean-monnet-actions/higher-education-projects","2027-02-03","Erasmus+","general",["Εφαρμοσμένο & κοινοτικό θέατρο","Εκπαίδευση & τέχνες"],"Αιτείται το ΑΕΙ. Τουλάχιστον 40 ώρες ετησίως σε ευρωπαϊκές σπουδές. Το θέατρο είναι δυνητική μέθοδος, όχι αυτοτελές αντικείμενο. Λήξη 17:00 Βρυξελλών.",""),
        ("CERV-2026-CITIZENS-REM-HISTMIGRATION","European Remembrance – Migration and multicultural European societies",PORTAL+"CERV-2026-CITIZENS-REM-HISTMIGRATION","2027-02-24","CERV","related",["Θέατρο της διασποράς & μετανάστευση","Εφαρμοσμένο & κοινοτικό θέατρο"],"Ιστορική μνήμη, μετανάστευση και πολυπολιτισμικότητα. Δυνητική χρήση κοινοτικού θεάτρου· ελέγξτε τους όρους δικαιούχων.","2026-10-21"),
        ("PRINCETON-SEEGER-2027","Stanley J. Seeger Visiting Research Fellowship","https://hellenic.princeton.edu/opportunities/stanley-j-seeger-visiting-research-fellowships","2027-01-05","Διεθνείς υποτροφίες","related",["Νεοελληνικές σπουδές","Θέατρο της διασποράς & μετανάστευση","Νεότερη ευρωπαϊκή & ελληνική ιστορία","Ελληνική Επανάσταση & φιλελληνισμός"],"Ερευνητική φιλοξενία για ανθρωπιστικές και κοινωνικές επιστήμες, κατάλληλη για έρευνα ελληνικού θεάτρου ή νεότερης ελληνικής ιστορίας και φιλελληνισμού. Λήξη 23:59 EST, 5 Ιανουαρίου.",""),
        ("HARVARD-BSA-MGS-2027","CHS–BSA Fellowship in Modern Greek Studies","https://greece.chs.harvard.edu/research-fellowships/modern-greek-studies","2027-01-31","Διεθνείς υποτροφίες","related",["Νεοελληνικές σπουδές","Θέατρο της διασποράς & μετανάστευση","Κοινωνιολογία του θεάτρου"],"12.000 USD. Για ερευνητές πρώιμου ή μεσαίου σταδίου με διδακτορικό πριν από 27/11/2026· απαιτείται διαμονή στην Ελλάδα 2,5–3 μήνες. Λήξη 23:59 ώρα Ελλάδας.","2026-11-27"),
    ]
    for id,title,url,deadline,programme,relevance,themes,reason,opening in entries:
        if deadline<today.isoformat(): continue
        yield {"id":id,"title":title,"url":url,"deadline":deadline,"deadlines":[deadline],"programme":programme,"source":programme,"category":"Υποτροφία" if programme=="Διεθνείς υποτροφίες" else "Χρηματοδότηση","themes":themes,"status":"editorial","match_type":"general" if relevance=="general" else "title","relevance":relevance,"reason":reason,"call_status":"forthcoming" if opening and opening>today.isoformat() else "open","opening_date":opening,"checked_on":"2026-12-12"}

def performance_calls(today):
    entries=[
        ("IRIS-2027","IRIS 2027 – Pratiche della relazione","https://www.casadegliartisti.org/open-call/iris-pratiche-della-relazione/",["2026-12-31"],"Casa degli Artisti","Καλλιτεχνική φιλοξενία","direct",["Καλλιτεχνική πρακτική ως έρευνα","Θέατρο & κοινωνική συμπερίληψη"],"Καλλιτεχνικές φιλοξενίες στο Μιλάνο με έμφαση στις σχέσεις, την απομόνωση και τη σύνδεση τέχνης και ευεξίας. Διεθνείς υποψήφιοι και ερευνητικά ιδρύματα· ελέγξτε τους ειδικούς όρους."),
        ("CME-MOBILITY-2026-27","Culture Moves Europe – Individual Mobility 2026–2027","https://culture.ec.europa.eu/culture-moves-europe/call-for-individual-mobility",["2027-01-31","2027-02-28","2027-03-31","2027-04-30"],"Creative Europe","Καλλιτεχνική κινητικότητα","direct",["Θέατρο & παραστατικές τέχνες","Καλλιτεχνική πρακτική ως έρευνα"],"Καλλιτέχνες και επαγγελματίες πολιτισμού, ατομικά ή ομάδες έως 5. 85 EUR ημερησίως και επίδομα ταξιδιού 400–800 EUR. Απαιτείται διεθνής συνεργάτης."),
        ("KA220-ADU-YOU-2027","Erasmus+ 2027 – Cooperation Partnerships: Adult Education / Youth","https://erasmus-plus.ec.europa.eu/programme-guide/part-b/key-action-2/cooperation-partnerships",["2027-03-09"],"Erasmus+","Χρηματοδότηση","general",["Θέατρο & κοινωνική συμπερίληψη","Εφαρμοσμένο & κοινοτικό θέατρο","Εκπαίδευση & τέχνες"],"Γενική εκπαιδευτική πρόσκληση για οργανισμούς, όχι αποκλειστικά θέατρο. Δυνατότητα συμπράξεων για συμπερίληψη μέσω θεάτρου και εκπαίδευση ενηλίκων. Επιλογή κατάλληλου τομέα ADU ή YOU. Λήξη 12:00 Βρυξελλών για εθνικούς φορείς."),
        ("ATR-CFP-2027","Applied Theatre Research – Socially Engaged Performance","https://www.intellectbooks.com/applied-theatre-research",["2027-01-25","2027-04-26"],"Intellect Books","Call for Papers","direct",["Εφαρμοσμένο & κοινοτικό θέατρο","Θέατρο & κοινωνική συμπερίληψη","Καλλιτεχνική πρακτική ως έρευνα"],"Επιστημονικές δημοσιεύσεις για κοινωνικά ενεργό θέατρο, παιδαγωγική και παραστασιακή πρακτική. Προθεσμίες τευχών 15.1 και 15.2. Δεν πρόκειται για επιχορήγηση."),
        ("EDTH-CFP-28","Εκπαίδευση & Θέατρο – Call for Papers, τεύχος 28 (2027)","https://ejournals.epublishing.ekt.gr/index.php/edth/announcement/view/522",["2027-02-20"],"ΕΚΤ · Education & Theatre","Call for Papers","direct",["Εκπαίδευση & τέχνες","Εφαρμοσμένο & κοινοτικό θέατρο","Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών"],"Προθεσμία από την ευρετηριασμένη επίσημη ανακοίνωση. Το πλήρες κείμενο δεν ήταν προσβάσιμο κατά τον έλεγχο· επιβεβαιώστε τις οδηγίες υποβολής."),
    ]
    for id,title,url,dates,programme,category,relevance,themes,reason in entries:
        future=[d for d in dates if d>=today.isoformat()]
        if not future: continue
        yield {"id":id,"title":title,"url":url,"deadline":future[0],"deadlines":future,"programme":programme,"source":programme,"category":category,"themes":themes,"status":"editorial","match_type":"general" if relevance=="general" else "title","relevance":relevance,"reason":reason,"call_status":"open","opening_date":"","checked_on":"2026-12-12","rolling":len(dates)>1}

def classics_calls(today):
    entries=[
        ("DARIAH-TRAINING-2027","DARIAH Digital Arts and Humanities Training and Summer School Small Grants 2027","https://www.dariah.eu/get-involved/funding-calls/dariah-digital-arts-and-humanities-training-and-summer-school-small-grants-call-2027","2027-01-11","DARIAH-EU","Χρηματοδότηση","related",["Ψηφιακές ανθρωπιστικές επιστήμες","Ψηφιακά αρχεία & τεκμηρίωση",EDU_TAG,"Εκπαίδευση & τέχνες","Ψηφιακές ερευνητικές υποδομές ανθρωπιστικών επιστημών","Υπολογιστική ανάλυση κειμένων & σωμάτων κειμένων","Ψηφιακές λογοτεχνικές σπουδές"],"2.000–5.000 EUR ενδεικτικά ανά δράση. Επιτόπια εντατική εκπαίδευση 3–10 ημερών. Ο επικεφαλής φορέας πρέπει να είναι μέλος εθνικής κοινοπραξίας DARIAH ή να έχει γραπτή συναίνεση του εθνικού συντονιστή. Λήξη 17:00 CET."),
        ("GREEKDRAMAFEST-2027","International Festival of Ancient Greek Drama – Cyprus 2027","https://www.greekdramafest.com/application-forms/","2027-01-15","International Theatre Institute · Cyprus","Καλλιτεχνική παραγωγή","direct",["Αρχαίο δράμα & κλασική πρόσληψη","Performance Studies & αρχαίο δράμα","Υποκριτική & σκηνοθεσία"],"Αιτήσεις για παραστάσεις αρχαίας τραγωδίας και κωμωδίας, από ομάδες και μεμονωμένους καλλιτέχνες. Καλλιτεχνική πρόσκληση, όχι ερευνητική χρηματοδότηση."),
        ("CLASSICS-DISCARD-CFP-2027","Binning the Classics? Discard Studies and Classical Antiquity","https://classicalassociation.org/events/call-for-papers-binning-the-classics-discard-studies-and-classical-antiquity-centre-for-the-reception-of-greece-and-rome/","2027-01-16","Classical Association · CRGR","Call for Papers","related",["Αρχαίο δράμα & κλασική πρόσληψη","Θεατρική ιστορία & κριτική"],"Συνέδριο για την πρόσληψη και την επανερμηνεία της αρχαιότητας, μεταξύ άλλων στην performance. Η προθεσμία επιβεβαιώνεται στην ευρετηριασμένη ανακοίνωση και στην ανακοίνωση της διοργανώτριας. Δεν είναι ειδικά για θέατρο."),
    ]
    for id,title,url,deadline,programme,category,relevance,themes,reason in entries:
        if deadline<today.isoformat(): continue
        yield {"id":id,"title":title,"url":url,"deadline":deadline,"deadlines":[deadline],"programme":programme,"source":programme,"category":category,"themes":themes,"status":"editorial","match_type":"title","relevance":relevance,"reason":reason,"call_status":"open","opening_date":"","checked_on":"2026-12-12"}

def drama_education_calls(today):
    entries=[
        ("DAMU-EMBODIED-2027","Embodied Encounters – Symposium on Applied Theatre","https://www.damu.cz/en/department/department-of-authorial-creativity-and-pedagogy/open-call-for-contributions-to-embodied-encounters-5668/","2026-12-30","DAMU · Academy of Performing Arts in Prague","Call for Papers","direct",["Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών","Εφαρμοσμένο & κοινοτικό θέατρο","Θέατρο & κοινωνική συμπερίληψη","Καλλιτεχνική πρακτική ως έρευνα","Θέατρο για παιδιά & νέους"],"Προτάσεις εργαστηρίων, θεωρητικών εισηγήσεων και παρουσιάσεων παιδαγωγικής πρακτικής. Πράγα, 25–29/10/2027. Περίληψη έως 300 λέξεις, βιογραφικό έως 160. Δεν είναι επιχορήγηση."),
        ("ASSITEJ-CHINA-2027","16th China Children’s Theatre Festival – International Programme","https://assitej-international.org/2026/12/09/open-call-16th-china-childrens-theatre-festival-international/","2027-01-05","ASSITEJ · CNTC","Καλλιτεχνική παραγωγή","direct",["Θέατρο για παιδιά & νέους","Θέατρο & παραστατικές τέχνες","Υποκριτική & σκηνοθεσία"],"Έτοιμες παραγωγές τουλάχιστον 60 λεπτών, κυρίως για παιδιά έως 12 ετών. Δεκτές πολυμεσικές παραστάσεις και εργαστήρια. Για επιλεγμένους θιάσους καλύπτονται τοπικά έξοδα και αμοιβή παράστασης βάσει σύμβασης· διεθνή ταξίδια και μεταφορά εξοπλισμού με δικά τους έξοδα."),
        ("ERASMUS-EDU-2027-PEX-TEACH-ACA","Erasmus+ Teacher Academies 2.0","https://erasmus-plus.ec.europa.eu/programme-guide/part-b/key-action-2/erasmus-teacher-academies-20","2027-02-23","Erasmus+","Χρηματοδότηση","general",["Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών",EDU_TAG,"Εκπαίδευση & τέχνες","Θέατρο & κοινωνική συμπερίληψη"],"Γενική χρηματοδότηση επιμόρφωσης εκπαιδευτικών. Απαιτούνται τουλάχιστον 9 οργανισμοί από 3 χώρες, με ΑΕΙ αρχικής εκπαίδευσης εκπαιδευτικών, σχολική αρχή και σχολείο σε κάθε χώρα. Δυνητική θεατρική μέθοδος, όχι ειδική πρόσκληση. Λήξη 17:00 Βρυξελλών."),
        ("ITYARN-ATINA-2027","International Forum – Theatre for Adolescents","https://assitej-international.org/2026/11/12/international-forum-researchers-critics-of-performing-arts-for-children-young-people/","2027-03-01","ASSITEJ · ITYARN · ATINA","Call for Papers","direct",["Θέατρο για παιδιά & νέους","Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών","Κοινωνιολογία του θεάτρου","Καλλιτεχνική έρευνα"],"Θεωρητική και εφαρμοσμένη έρευνα για εφηβικά κοινά. Περίληψη έως 300 λέξεις. Μπουένος Άιρες, 4–8/10/2027. Χωρίς τέλος παρουσίασης· ταξίδι και διαμονή με έξοδα συμμετέχοντος."),
        ("KA220-SCH-2027","Erasmus+ 2027 – Cooperation Partnerships: School Education (KA220-SCH)","https://erasmus-plus.ec.europa.eu/programme-guide/part-b/key-action-2/cooperation-partnerships","2027-03-09","Erasmus+","Χρηματοδότηση","general",["Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών","Θέατρο & γλωσσική εκπαίδευση","Θεατρική & δημιουργική γραφή","Θέατρο για παιδιά & νέους",EDU_TAG],"Γενική χρηματοδότηση σχολικής εκπαίδευσης. Δυνητική εφαρμογή θεατρικών μεθόδων στη γλώσσα, τη δημιουργικότητα και τη διδακτική. Αιτείται επιλέξιμος οργανισμός με εταίρους· λήξη 12:00 Βρυξελλών."),
    ]
    for id,title,url,deadline,programme,category,relevance,themes,reason in entries:
        if deadline<today.isoformat(): continue
        yield {"id":id,"title":title,"url":url,"deadline":deadline,"deadlines":[deadline],"programme":programme,"source":programme,"category":category,"themes":themes,"status":"editorial","match_type":"general" if relevance=="general" else "title","relevance":relevance,"reason":reason,"call_status":"open","opening_date":"","checked_on":"2026-12-12"}

def visual_calls(today):
    entries=[
        ("HOUGHTON-THEATRE-2027","Harvard Houghton Library – Visiting Fellowships (Theatre, Publishing History, Printing & Manuscripts)","https://library.harvard.edu/about/grants-fellowships/houghton-library-visiting-fellowships","2027-01-15","Διεθνείς υποτροφίες","Υποτροφία","direct",["Σκηνογραφία & ενδυματολογία","Θέατρο & εικαστικές τέχνες","Θεατρική ιστορία & κριτική","Ψηφιακά αρχεία & τεκμηρίωση","Μουσειολογία & επιμέλεια εκθέσεων","Ιστορία βιβλίου & εκδόσεων","Ιστορία ιδεών & διανόησης","Ιστορία υποκριτικής & βιογραφίες ηθοποιών","Ιστορία θεατρικών θιάσων & ρεπερτορίου","Συγκριτική θεατρική ιστορία & πολιτισμική μεταφορά"],"Διακριτές υποτροφίες της ίδιας προκήρυξης: Robert Gould Shaw για έρευνα στη θεατρική συλλογή, Bader για εικαστικές τέχνες του θεάτρου, Houghton Mifflin για ιστορία εκδόσεων, Garvey για τυπογραφία και Dennis για χειρόγραφα. 4.500 USD για τέσσερις εβδομάδες επιτόπιας έρευνας. Ανοικτό σε όλες τις εθνικότητες και στάδια σταδιοδρομίας. Απαιτείται συγκεκριμένη λίστα τεκμηρίων Houghton, πρόταση έως 500 λέξεις, CV και συστατική επιστολή. Ταξίδι, στέγαση και τυχόν έξοδα βίζας με ευθύνη του υποτρόφου."),
        ("EASTAP-LISBON-2027","EASTAP Lisbon 2027 – Civil Wars and the Performance of Conflict","https://eastap.com/2026/10/22/chamada-de-comunicacoes-call-for-papers-lisboa-2027/","2027-01-29","EASTAP","Call for Papers","direct",["Θέατρο, πολιτική & θέαμα","Θεατρική ιστορία & κριτική","Κοινωνιολογία του θεάτρου","Performance Studies & αρχαίο δράμα","Ιστορία σκηνοθεσίας & σκηνική πράξη","Θεατρική παραγωγή & οικονομία παραστατικών τεχνών"],"Επιστημονικό συνέδριο για τη σκηνική και κοινωνική αναπαράσταση συγκρούσεων. Λισαβόνα, 22–25/9/2027. Απαιτείται καταβολή ετήσιας συνδρομής EASTAP για τους αποδεκτούς συμμετέχοντες."),
        ("RIJKSMUSEUM-FELLOWSHIP-2027","Rijksmuseum Fellowship Programme 2027–2028","https://www.rijksmuseum.nl/en/education/university-education/fellowship","2027-02-04","Διεθνείς υποτροφίες","Υποτροφία","related",["Μουσειολογία & επιμέλεια εκθέσεων","Θέατρο & εικαστικές τέχνες","Πολιτισμός & κληρονομιά"],"Χρηματοδοτούμενη έρευνα ιστορίας της τέχνης και μουσειακών συλλογών. Δεν αφορά ειδικά το θέατρο: απαιτείται τεκμηριωμένη σύνδεση του έργου με τις συλλογές ή τη δραστηριότητα του Rijksmuseum και έλεγχος των ειδικών όρων κάθε υποτροφίας."),
        ("ISTR-LIMINAL-2027","Irish Society for Theatre Research – Liminal Stages","https://istr.ie/istr-conference-2027/","2027-02-07","ISTR","Call for Papers","direct",["Σκηνογραφία & ενδυματολογία","Θεατρική αρχιτεκτονική & χώρος","Θεατρική ιστορία & κριτική","Θέατρο, πολιτική & θέαμα"],"Συνέδριο με ρητή θεματική σκηνογραφίας, ιστορίας και πολιτικής της σκηνής. Προθεσμία από την ευρετηριασμένη ανακοίνωση του διοργανωτή και τη δημοσίευσή της στην IASIL· το πλήρες κείμενο προστατεύεται από έλεγχο πρόσβασης."),
    ]
    for id,title,url,deadline,programme,category,relevance,themes,reason in entries:
        if deadline<today.isoformat(): continue
        yield {"id":id,"title":title,"url":url,"deadline":deadline,"deadlines":[deadline],"programme":programme,"source":programme,"category":category,"themes":themes,"status":"editorial","match_type":"title","relevance":relevance,"reason":reason,"call_status":"open","opening_date":"","checked_on":"2026-12-12"}

def philosophy_calls(today):
    entries=[
        ("ARTS-THEATRE-VRAI-2027","Theatre Symptoms (Practices) – Between Avant-Garde and VR/AI","https://www.mdpi.com/journal/arts/special_issues/Z5EO3BY07V","2027-01-05","Arts · MDPI","direct",["Φιλοσοφία & θεωρία του θεάτρου","Σύγχρονη φιλοσοφία & αισθητική","Ψηφιακές ανθρωπιστικές επιστήμες","Θέατρο & παραστατικές τέχνες"],"Ειδικό τεύχος για θεατρική πρωτοπορία, Badiou, VR και GenAI. Προηγείται περίληψη 200–400 λέξεων για έλεγχο συνάφειας. Προσοχή: χρέωση δημοσίευσης 1.400 CHF για αποδεκτά άρθρα."),
        ("MPIEA-AESTHETICS-2027","Aesthetics in the Plural: Is There Common Ground?","https://indico.ae.mpg.de/event/48/abstracts/","2027-01-06","Max Planck Institute for Empirical Aesthetics","related",["Σύγχρονη φιλοσοφία & αισθητική","Φιλοσοφία & θεωρία του θεάτρου"],"Διεπιστημονικό συνέδριο αισθητικής, 24–26 Ιουνίου 2027. Δέχεται θεωρητικές και μεθοδολογικές προτάσεις, όχι ειδικά θεατρολογία. Περίληψη έως 300 λέξεις."),
        ("ZARAGOZA-POSTHUMAN-2027","The Posthuman Wound: Reimagining Trauma, Vulnerability and Agency","https://typh.unizar.es/call-for-papers/","2027-01-15","University of Zaragoza","related",["Μεταανθρωπισμός, ζωικότητα & ετερότητα","Οικοφιλοσοφία & οικοκριτική των τεχνών","Σύγχρονη δραματουργία & τραγικό"],"Συνέδριο 7–9 Ιουνίου 2027 για σύγχρονες αφηγήσεις, ζωικότητα, περιβαλλοντικές ανθρωπιστικές σπουδές και μεταανθρωπισμό. Έμφαση στις αγγλόφωνες αφηγήσεις και άλλα μέσα· η θεατρική πρόταση χρειάζεται σαφή σύνδεση με το αντικείμενο. Περίληψη έως 300 λέξεις."),
        ("DGS-VIENNA-2027","MULTI-PLI-CITY – 19th International Deleuze and Guattari Studies Conference","https://dgs2027.eventsairsite.com/call-for-papers","2027-01-31","University of Vienna · DGS","related",["Σύγχρονη φιλοσοφία & αισθητική","Φιλοσοφία & θεωρία του θεάτρου","Μεταανθρωπισμός, ζωικότητα & ετερότητα"],"Διεθνές συνέδριο Deleuze και Guattari. Δυνατότητα φιλοσοφικής ανάλυσης θεάτρου με βάση τη θεωρία τους. Η ημερομηνία επιβεβαιώνεται και από τη Deutsche Gesellschaft für Philosophie."),
        ("ADAPTATION-DIGITAL-BODIES-2027","Digital Bodies, Adapted: Presence and Intimacy in Techno-Transition","https://academic.oup.com/adaptation/pages/call-for-papers-digital-bodies","2027-02-28","Adaptation · Oxford University Press","related",["Φιλοσοφία & θεωρία του θεάτρου","Μεταανθρωπισμός, ζωικότητα & ετερότητα","Ψηφιακές ανθρωπιστικές επιστήμες","Καλλιτεχνική πρακτική ως έρευνα"],"Ειδικό τεύχος για ψηφιακή ενσώματη εμπειρία, παρουσία, επιτέλεση και τεχνολογικά διαμεσολαβημένες σχέσεις. Ελέγξτε τους όρους δημοσίευσης του περιοδικού."),
    ]
    for id,title,url,deadline,programme,relevance,themes,reason in entries:
        if deadline<today.isoformat(): continue
        yield {"id":id,"title":title,"url":url,"deadline":deadline,"deadlines":[deadline],"programme":programme,"source":programme,"category":"Call for Papers","themes":themes,"status":"editorial","match_type":"title","relevance":relevance,"reason":reason,"call_status":"open","opening_date":"","checked_on":"2026-12-12"}

def history_calls(today):
    entries=[
        ("UTRECHT-HOK-2027","Third International History of Knowledge Conference – Decentering the History of Knowledge","https://www.uu.nl/en/news/call-for-contributions-third-international-history-of-knowledge-conference","2026-12-15","Utrecht University","Call for Papers","related",["Ιστορία ιδεών & διανόησης","Αποικιοκρατία & μεταποικιακή ιστορία","Νεότερη ευρωπαϊκή & ελληνική ιστορία"],"Συνέδριο 25–27 Αυγούστου 2027, για ιστορία γνώσης, διεθνική κυκλοφορία και διασταυρώσεις ιδεών. Περίληψη έως 250 λέξεις. Δεν αποτελεί επιχορήγηση.",""),
        ("UCL-LIBERATING-2027","UCL – Liberating the Collections Fellowship","https://www.ucl.ac.uk/engage/research-institute-collections/activities/2026-research-institute-collections-visiting-fellows/liberating-collections-fellowship","2027-01-05","Διεθνείς υποτροφίες","Υποτροφία","related",["Ιστορία βιβλίου & εκδόσεων","Αποικιοκρατία & μεταποικιακή ιστορία","Ψηφιακά αρχεία & τεκμηρίωση","Μουσειολογία & επιμέλεια εκθέσεων"],"5.000 GBP για έως έξι εβδομάδες έρευνας στις συλλογές UCL. Θεματικές περιλαμβάνουν αυτοκρατορίες, αμφισβητούμενες ιστορίες, αναγνώστριες και εμπόριο βιβλίου. Απαιτείται δημόσιο παραδοτέο και δικαίωμα εργασίας στο ΗΒ· το UCL δεν υποστηρίζει αιτήσεις βίζας. Προθεσμία 09:00 ώρα Λονδίνου. Η προαιρετική επικοινωνία με επιμελητές είχε προθεσμία 4/12/2026, αλλά οι αιτήσεις παραμένουν δεκτές.",""),
        ("CHICAGO-PLATZMAN-2027","University of Chicago – Platzman Memorial Fellowships","https://www.lib.uchicago.edu/about/news/applications-open-2027-platzman-memorial-fellowships/","2027-02-26","Διεθνείς υποτροφίες","Υποτροφία","related",["Ιστορία βιβλίου & εκδόσεων","Ιστορία ιδεών & διανόησης","Ψηφιακά αρχεία & τεκμηρίωση"],"Έως 3.500 USD για έρευνα σε σπάνια βιβλία και αρχεία. Απαιτείται αιτιολόγηση επιτόπιας έρευνας στις συγκεκριμένες συλλογές. Προτεραιότητα σε νέους ερευνητές· για μη Αμερικανούς απαιτείται βίζα J-1.",""),
        ("NIAS-KB-2027","NIAS – National Library of the Netherlands (KB) Fellowship 2027–2028","https://nias.knaw.nl/fellowships/kb-fellowship","2027-03-15","Διεθνείς υποτροφίες","Υποτροφία","related",["Ιστορία βιβλίου & εκδόσεων","Ιστορία ιδεών & διανόησης","Ψηφιακά αρχεία & τεκμηρίωση","Ιστορία πολιτικών ιδεολογιών"],"Πεντάμηνη χρηματοδοτούμενη φιλοξενία στο Άμστερνταμ. Έρευνα για τον κοινωνικό και δημοκρατικό ρόλο των βιβλιοθηκών ή τις συλλογές τους. Τουλάχιστον τρία έτη μετά το διδακτορικό· πλήρης απασχόληση, μία θέση. Λήξη 12:00 CET.","2027-01-15"),
    ]
    for id,title,url,deadline,programme,category,relevance,themes,reason,opening in entries:
        if deadline<today.isoformat(): continue
        yield {"id":id,"title":title,"url":url,"deadline":deadline,"deadlines":[deadline],"programme":programme,"source":programme,"category":category,"themes":themes,"status":"editorial","match_type":"title","relevance":relevance,"reason":reason,"call_status":"forthcoming" if opening and opening>today.isoformat() else "open","opening_date":opening,"checked_on":"2026-12-12"}

def text_research_calls(today):
    entries=[
        ("SIGHUM-2027","SIGHUM / LaTeCH-CLfL 2027 – Computational Linguistics for Cultural Heritage, Humanities and Literature","https://www.aclweb.org/portal/content/sighum-2027-latech-clfl-eacl-2027","2026-12-15","ACL · SIGHUM",["Υπολογιστική ανάλυση κειμένων & σωμάτων κειμένων","Γλωσσική τεχνολογία & NLP στις ανθρωπιστικές επιστήμες","Ψηφιακές λογοτεχνικές σπουδές","Ψηφιακές ανθρωπιστικές επιστήμες"],"Εργαστήριο στο EACL, Αθήνα, 13/3/2027. Πρωτότυπες εργασίες, σύντομες εργασίες και demos για ανάλυση αφηγήσεων, λογοτεχνικών χαρακτήρων, ιστορικών γλωσσών και NLP. Προθεσμία πλήρους υποβολής, όχι μόνο περίληψη."),
        ("UPF-MARGINS-2027","(Re)thinking the Margins of Translation","https://knowledge-centre-translation-interpretation.ec.europa.eu/et/node/46276","2027-01-20","Universitat Pompeu Fabra",["Μεταφρασεολογία & τεχνολογία μετάφρασης","Συγκριτική λογοτεχνία & σημειωτική","Ιστορία ιδεών & διανόησης"],"Συμπόσιο 20–21/5/2027 στη Βαρκελώνη, θεωρία και ιστορία μετάφρασης, περιθωριοποίηση και GenAI. Περίληψη 200–300 λέξεις, χωρίς τέλος εγγραφής."),
        ("DARIAH-ANNUAL-2027","DARIAH Annual Event 2027 – Infrastructural Sustainability","https://dariah.ie/wordpress/2026/12/dariah-annual-event-2027-cfp-now-open/","2027-01-25","DARIAH-EU",["Ψηφιακές ερευνητικές υποδομές ανθρωπιστικών επιστημών","Ψηφιακές ανθρωπιστικές επιστήμες","Ψηφιακά αρχεία & τεκμηρίωση","Research Software Engineering","Cloud, HPC & ερευνητικές υποδομές","DevOps & αυτοματοποίηση έρευνας"],"Aranjuez, Ισπανία, 25–27/5/2027. Βιώσιμες ψηφιακές υποδομές, δεδομένα, εργαλεία, αναπαραγώγιμες ροές εργασίας και AI. Εισηγήσεις, panels, workshops, posters και demos. Δεν απαιτείται ιδιότητα μέλους DARIAH."),
        ("EAMT-2027","European Association for Machine Translation Conference 2027","https://www.eamt2027.org/calls/","2027-01-31","EAMT",["Μεταφρασεολογία & τεχνολογία μετάφρασης","Γλωσσική τεχνολογία & NLP στις ανθρωπιστικές επιστήμες"],"Βαρκελώνη, 3–6/5/2027. Ερευνητικές εργασίες για τεχνολογία μετάφρασης, αξιολόγηση, μεταφραστές και χρήστες, εφαρμογές. Προθεσμία 23:59 AoE. Δεν είναι αποκλειστικά ανθρωπιστικό συνέδριο."),
        ("HTN-GHENT-2027","History and Translation Network – Agents, Texts and Networks in Historical Perspective","https://htn2027.ugent.be/en","2027-02-01","Ghent University",["Μεταφρασεολογία & τεχνολογία μετάφρασης","Ιστορία βιβλίου & εκδόσεων","Ιστορία ιδεών & διανόησης","Συγκριτική λογοτεχνία & σημειωτική"],"Γάνδη, 20–23/9/2027. Ιστορική μελέτη μετάφρασης, δίκτυα και κυκλοφορία κειμένων. Ανοικτές ατομικές προτάσεις περίπου 300 λέξεων· η αρχική προθεσμία για νέα panels έχει παρέλθει."),
        ("CCLS-2027","6th Annual Conference of Computational Literary Studies – Conference + Journal Track","https://lists.digitalhumanities.org/archives/list/eadh-topics@lists.digitalhumanities.org/thread/DAVUJQZLIA53QIAOYNOPZGMYMN43P4PM/","2027-02-01","Journal of Computational Literary Studies",["Ψηφιακές λογοτεχνικές σπουδές","Υπολογιστική ανάλυση κειμένων & σωμάτων κειμένων","Ψηφιακές ανθρωπιστικές επιστήμες"],"Groningen, 8–9/7/2027. Η προθεσμία του conference+journal track επιβεβαιώνεται από την ανακοίνωση των εκδοτών στο EADH. Το πλήρες CFP στο jcls.io δεν ήταν προσβάσιμο λόγω προστασίας πρόσβασης. Ελέγξτε τους όρους στο σύνδεσμο των εκδοτών."),
    ]
    for id,title,url,deadline,programme,themes,reason in entries:
        if deadline<today.isoformat(): continue
        yield {"id":id,"title":title,"url":url,"deadline":deadline,"deadlines":[deadline],"programme":programme,"source":programme,"category":"Call for Papers","themes":themes,"status":"editorial","match_type":"title","relevance":"related","reason":reason,"call_status":"open","opening_date":"","checked_on":"2026-12-12"}

def technology_calls(today):
    entries=[
        ("ASHPC-2027","Austrian-Slovenian HPC Meeting 2027","https://ashpc.eu/event/29/abstracts/","2026-12-20","ASHPC",["Cloud, HPC & ερευνητικές υποδομές","Research Software Engineering","DevOps & αυτοματοποίηση έρευνας"],"HPC, AI και systems engineering. Εισηγήσεις ή posters· απαιτείται πραγματική συνάφεια με HPC ή AI. Η υποτροφία 200 EUR αφορά μόνο φοιτητές.",True),
        ("DCAC-2027","Digital Culture & AudioVisual Challenges 2027","https://avarts.ionio.gr/dcac/2027/en/call/","2027-01-10","Ιόνιο Πανεπιστήμιο",["VR/AR, WebXR & immersive πολιτισμός","Computer Graphics & animation","Διαδραστικά μέσα & ψηφιακά παιχνίδια"],"VR/AR/MR, ψηφιακός πολιτισμός, θεωρητικές ή εφαρμοσμένες εργασίες. Πλήρης ή σύντομη εργασία (5–9 σελίδες), λήξη 14:00 CET. Εγγραφή 120 EUR early bird ή 160 EUR κανονική.",False),
        ("EVA-LONDON-2027","EVA London 2027 – Electronic Visualisation and the Arts","https://www.computer-arts-society.com/news/eva-london-2027-call-for-proposals.html","2027-01-11","BCS · Computer Arts Society",["AI agents & τεχνητή νοημοσύνη στην έρευνα","VR/AR, WebXR & immersive πολιτισμός","Computer Graphics & animation","Διαδραστικά μέσα & ψηφιακά παιχνίδια"],"Υβριδικό συνέδριο 12–16 Ιουλίου 2027 για 2D/3D, AI στις τέχνες, ψηφιακά μουσεία και immersive media. Η ημερομηνία αφορά την κύρια πρόσκληση, όχι το workshop για φοιτητές και ανεξάρτητους καλλιτέχνες.",False),
        ("AARHUS-AI-SSH-2027","New Paradigms in SSH: Responding to AI and LLMs","https://arts.au.dk/en/text/conference-new-paradigms-in-ssh-responding-to-ai-and-llms","2027-01-15","Aarhus University",["Research Software Engineering","DevOps & αυτοματοποίηση έρευνας","AI agents & τεχνητή νοημοσύνη στην έρευνα"],"AI-assisted coding, LLMs στην έρευνα, αξιολόγηση και αναπαραγωγιμότητα. Πρόταση εισήγησης έως 300 λέξεις ή poster έως 200 λέξεις και σύντομο βιογραφικό. Δεκτές μελέτες περίπτωσης.",False),
        ("HPSF-2027","High Performance Software Foundation Conference 2027","https://events.linuxfoundation.org/hpsf-conference/program/cfp/","2027-01-17","Linux Foundation · HPSF",["Research Software Engineering","Cloud, HPC & ερευνητικές υποδομές","DevOps & αυτοματοποίηση έρευνας"],"Open-source HPC, DevOps επιστημονικού λογισμικού, αυτοματοποίηση, AI και accelerated computing. Διεξαγωγή 12–16 Απριλίου. Προϋπόθεση θεματική συνάφεια με το οικοσύστημα επιστημονικού λογισμικού.",True),
        ("ISC-POSTERS-2027","ISC High Performance 2027 – Research & Project Posters","https://isc-hpc.com/isc-2027-opens-calls-for-the-contributed-program/","2027-01-20","ISC High Performance",["Research Software Engineering","Cloud, HPC & ερευνητικές υποδομές"],"Posters για HPC, AI, λογισμικό συστημάτων και εξελισσόμενα συνεργατικά έργα. Αμβούργο, 7–11 Ιουνίου 2027. Η ημερομηνία αφορά posters, όχι papers.",True),
        ("CASAXR-2027","CASAXR 2027 – Computer Animation, Social Agents and Extended Reality","https://www.cgs-network.org/casaxr27/","2027-02-04","Computer Graphics Society",["AI agents & τεχνητή νοημοσύνη στην έρευνα","VR/AR, WebXR & immersive πολιτισμός","Computer Graphics & animation","Διαδραστικά μέσα & ψηφιακά παιχνίδια"],"Animation, motion synthesis, virtual humans, agentic AI και immersive storytelling. Xi’an, 4–6 Ιουνίου 2027. Υποβολή τεχνικής ερευνητικής εργασίας έως 23:59 GMT.",False),
    ]
    for id,title,url,deadline,programme,themes,reason,technical_only in entries:
        if deadline<today.isoformat(): continue
        yield {"id":id,"title":title,"url":url,"deadline":deadline,"deadlines":[deadline],"programme":programme,"source":programme,"category":"Call for Papers","themes":themes,"status":"editorial","match_type":"title","relevance":"related","reason":reason,"call_status":"open","opening_date":"","checked_on":"2026-12-12","technical_only":technical_only}

def theatre_history_calls(today):
    entries=[
        ("THS-MIGRATION-2028","Theatre History Studies – Theatre, History, Migration","https://www.matc.us/call-for-papers-1","2027-01-05","Theatre History Studies",["Θεατρική ιστορία & κριτική","Θέατρο της διασποράς & μετανάστευση","Ιστορία θεατρικών θιάσων & ρεπερτορίου","Συγκριτική θεατρική ιστορία & πολιτισμική μεταφορά","Ψηφιακά αρχεία & τεκμηρίωση"],"Ειδική ενότητα του τόμου 47 (2028). Ιστορία μετακινήσεων θιάσων και καλλιτεχνών, αρχειακή έρευνα και διασυνοριακή διάδοση θεατρικών πρακτικών. Πλήρες άρθρο 6.000–8.000 λέξεων, όχι περίληψη."),
        ("LAMDA-COMPARATIVE-2027","49th Comparative Drama Conference","https://www.lamda.ac.uk/whats-on/events/comparative-drama-conference/","2027-01-15","LAMDA",["Θεατρική ιστορία & κριτική","Θεατρική μετάφραση & δραματουργία","Υποκριτική & σκηνοθεσία","Ιστορία υποκριτικής & βιογραφίες ηθοποιών","Ιστορία θεατρικών θιάσων & ρεπερτορίου","Συγκριτική θεατρική ιστορία & πολιτισμική μεταφορά"],"Λονδίνο, 7–9/7/2027. Συγκριτική δραματουργία, ιστοριογραφία, θεωρία και παραστάσεις. Περίληψη 250 λέξεων στα αγγλικά για εισήγηση 15 λεπτών. Δυνατή και η διαδικτυακή συμμετοχή."),
        ("THEATRALIA-2027-2","Theatralia 2027/2 – Theatre, Cultural Mediators, and Shared Imaginaries in Central Europe (1890–1950)","https://journals.phil.muni.cz/theatralia/announcement/view/4011","2027-01-31","Masaryk University · Theatralia",["Θεατρική ιστορία & κριτική","Θεατρική μετάφραση & δραματουργία","Ιστορία βιβλίου & εκδόσεων","Ιστορία υποκριτικής & βιογραφίες ηθοποιών","Ιστορία θεατρικών θιάσων & ρεπερτορίου","Συγκριτική θεατρική ιστορία & πολιτισμική μεταφορά"],"Βιογραφίες καλλιτεχνών, περιοδεύον ρεπερτόριο, θεατρικά έντυπα και διαπολιτισμικά δίκτυα στην Κεντρική Ευρώπη 1890–1950. Ελληνικό αντικείμενο εφόσον τεκμηριώνεται η σύνδεση με την περιοχή. Άρθρα 4.500–6.500 λέξεων, στα αγγλικά ή γερμανικά. Η 31/1 αφορά ενότητες με αξιολόγηση από κριτές, όχι την προθεσμία 31/3 των μη αξιολογούμενων ενοτήτων."),
    ]
    for id,title,url,deadline,programme,themes,reason in entries:
        if deadline<today.isoformat(): continue
        yield {"id":id,"title":title,"url":url,"deadline":deadline,"deadlines":[deadline],"programme":programme,"source":programme,"category":"Call for Papers","themes":themes,"status":"editorial","match_type":"title","relevance":"related","reason":reason,"call_status":"open","opening_date":"","checked_on":"2026-12-12"}

def dance_calls(today):
    entries=[
        ("SMI-ICTMD-DANCE-2027","SMI / ICTMD Ireland Annual Plenary Conference 2027","https://www.dkit.ie/smi-ictmd-2027/call-for-papers","2027-01-04","Dundalk Institute of Technology","Call for Papers","related",["Ιστορία & θεωρία του χορού","Σύγχρονος χορός & χορογραφία","Παιδαγωγική του χορού","Καλλιτεχνική πρακτική ως έρευνα"],"Διεπιστημονική έρευνα μουσικής και χορού, εθνοχορολογία και παραστασιακή έρευνα. Δεκτές εισηγήσεις, posters, ταινίες και lecture-performances. Περίληψη έως 250 λέξεις· λήξη 17:00 ώρα Ιρλανδίας.",""),
        ("DANCE-CHRONICLE-MONSTER-2027","Dance Chronicle – Activating the Monstrous in Dance Studies","https://think.taylorandfrancis.com/special_issues/activating-monstrous-dance-studies-thinking-moving-with-monster/","2027-03-01","Dance Chronicle · Taylor & Francis","Call for Papers","direct",["Ιστορία & θεωρία του χορού","Σύγχρονος χορός & χορογραφία","Χορός, σώμα & πολιτική","Φιλοσοφία & θεωρία του θεάτρου","Μεταανθρωπισμός, ζωικότητα & ετερότητα"],"Ειδικό τεύχος για τη μορφή του τέρατος στον χορό και την κίνηση. Η ημερομηνία επιβεβαιώνεται από την ανακοίνωση της Dance Studies Association και το ευρετηριασμένο CFP του εκδότη. Δεν ανακτήθηκε το πλήρες κείμενο· επιβεβαιώστε τις οδηγίες και το στάδιο υποβολής.",""),
        ("CND-DANCE-POWER-2027","Centre national de la danse – Dance and power; the power(s) of dance","https://www.cnd.fr/en/calendar/international-symposium-2027","2027-03-06","Centre national de la danse","Call for Papers","direct",["Ιστορία & θεωρία του χορού","Χορευτικά αρχεία & μνήμη","Χορός, σώμα & πολιτική","Παιδαγωγική του χορού","Νεότερη ευρωπαϊκή & ελληνική ιστορία","Θέατρο, πολιτική & θέαμα"],"Παρίσι, Bibliothèque nationale de France, 19–20/11/2027. Χορός, μνήμη, ιστορικές αφηγήσεις, εξουσία και αντίσταση. Δεκτές περιλήψεις στα αγγλικά ή γαλλικά. Η επίσημη διατύπωση ζητά υποβολή πριν από τις 6 Μαρτίου· συνιστάται έως 5/3.",""),
        ("UNIBO-DANZA-2027","Danza e ricerca – Call for contributions, issue 20 (2027)","https://danzaericerca.unibo.it/announcement/view/833","2027-05-15","University of Bologna","Call for Papers","direct",["Ιστορία & θεωρία του χορού","Σύγχρονος χορός & χορογραφία","Χορευτικά αρχεία & μνήμη","Καλλιτεχνική έρευνα"],"Ιστορική, κριτική και αισθητική έρευνα χορού. Πλήρες άρθρο 25.000–60.000 χαρακτήρων, στα ιταλικά, αγγλικά ή γαλλικά, με περίληψη και βιογραφικό στις τρεις γλώσσες. Διπλή ανώνυμη κρίση.",""),
        ("BALLET-RUSSES-2027","Ballets Russes Special Collections and Archive Research Fellowship","https://www.brarchive.ou.edu/research-fellowship","2027-05-17","Διεθνείς υποτροφίες","Υποτροφία","direct",["Ιστορία & θεωρία του χορού","Χορευτικά αρχεία & μνήμη","Ψηφιακά αρχεία & τεκμηρίωση","Ιστορία θεατρικών θιάσων & ρεπερτορίου"],"University of Oklahoma. Συνολική ενίσχυση 7.500 USD: 4.000 υποτροφία, έως 2.500 για ερευνητική επίσκεψη 1–2 εβδομάδων και έως 1.000 για παρουσίαση. Απαιτείται έρευνα στη συγκεκριμένη συλλογή και διάχυση αποτελεσμάτων. Έναρξη αιτήσεων 1/3/2027.","2027-03-01"),
    ]
    for id,title,url,deadline,programme,category,relevance,themes,reason,opening in entries:
        if deadline<today.isoformat(): continue
        yield {"id":id,"title":title,"url":url,"deadline":deadline,"deadlines":[deadline],"programme":programme,"source":programme,"category":category,"themes":themes,"status":"editorial","match_type":"title","relevance":relevance,"reason":reason,"call_status":"forthcoming" if opening and opening>today.isoformat() else "open","opening_date":opening,"checked_on":"2026-12-12"}

def production_calls(today):
    entries=[
        ("HM-ATHENS-ARTS-2027","Historical Materialism Athens 2027 – Marxism, Culture and the Arts","https://hmathens.org/stream-calls/marxism-culture-and-the-arts/","2026-12-15","Historical Materialism Athens","Call for Papers",["Θέατρο, πολιτική & θέαμα","Ιστορία ιδεών & διανόησης","Θεατρική παραγωγή & οικονομία παραστατικών τεχνών","Πολιτιστική πολιτική & θεατρικοί θεσμοί","Ιστορία βιβλίου & εκδόσεων"],"Αθήνα, 6–9 Μαΐου 2027. Θεματική με ρητό μαρξιστικό θεωρητικό πλαίσιο για την πολιτιστική παραγωγή, την καλλιτεχνική εργασία, τους θεσμούς, τις εκδόσεις και τη σχέση τέχνης και πολιτικής. Περίληψη έως 300 λέξεις, έως 5 λέξεις-κλειδιά."),
        ("JAMU-COMMUNITY-2027","Theatre Conference JAMU 2027 – Sustainable (or) Performance? Community Members","https://www.theatreconferencejamu.cz/en/call-for-proposals","2027-01-10","Janáček Academy of Performing Arts","Καλλιτεχνική κινητικότητα",["Θεατρική παραγωγή & οικονομία παραστατικών τεχνών","Πολιτιστική πολιτική & θεατρικοί θεσμοί","Καλλιτεχνική πρακτική ως έρευνα","Οικοφιλοσοφία & οικοκριτική των τεχνών"],"Μπρνο, 18–19 Φεβρουαρίου 2027. Συμμετοχή στην ομάδα δημιουργικού αναστοχασμού και καλλιτεχνικής ανταπόκρισης στο συνέδριο. Απαιτείται επιστολή κινήτρων και συμμετοχή στις συναντήσεις. Η προθεσμία για εισηγητές έληξε 2/12/2026· η πρόσκληση αυτή δεν αφορά επιστημονική εισήγηση ή χρηματοδότηση."),
        ("NCCPR-OULU-2027","Nordic Conference on Cultural Policy Research – Living on the Edge","https://www.jyu.fi/en/events/living-on-the-edge-arts-culture-and-policies-in-and-of-the-margins","2027-01-17","University of Jyväskylä","Call for Papers",["Πολιτιστική πολιτική & θεατρικοί θεσμοί","Θεατρική παραγωγή & οικονομία παραστατικών τεχνών","Κοινωνιολογία του θεάτρου"],"Oulu, Φινλανδία, 18–20 Αυγούστου 2027. Πολιτιστική πολιτική, θεσμοί, περιφερειακή πρόσβαση στις τέχνες. Απαιτείται ουσιαστική σύνδεση με τη σκανδιναβική πολιτιστική πολιτική, π.χ. συγκριτική μελέτη Ελλάδας–Σκανδιναβίας. Περίληψη έως 250 λέξεις· πλήρης εργασία έως 19/6/2027 εφόσον γίνει δεκτή."),
    ]
    for id,title,url,deadline,programme,category,themes,reason in entries:
        if deadline<today.isoformat(): continue
        yield {"id":id,"title":title,"url":url,"deadline":deadline,"deadlines":[deadline],"programme":programme,"source":programme,"category":category,"themes":themes,"status":"editorial","match_type":"title","relevance":"related","reason":reason,"call_status":"open","opening_date":"","checked_on":"2026-12-12"}

def attica_research_calls(today):
    # Official GSRI / OPSKE notice, verified 2026-12-12.
    if today.isoformat() < "2026-10-06" or today.isoformat() >= "2027-01-28":
        return
    yield {
        "id":"ATT130-2027", "title":"Συμπράξεις Έρευνας και Καινοτομίας στην Αττική (ΑΤΤ130)",
        "url":"https://opske.gr/el/call/sympraxeis-ereynas-kai-kainotomias-stin-attiki",
        "deadline":"2027-01-28","deadlines":["2027-01-28"],
        "source":"ΓΓΕΚ · ΟΠΣΚΕ","programme":"ΕΣΠΑ · Αττική 2021–2027",
        "category":"Χρηματοδότηση","funding_kind":"research",
        "funding_amount":"Έως 400.000 € συνολικός προϋπολογισμός έργου",
        "themes":["Ψηφιακές ανθρωπιστικές επιστήμες","Research Software Engineering","AI agents & τεχνητή νοημοσύνη στην έρευνα","VR/AR, WebXR & immersive πολιτισμός","Διαδραστικά μέσα & ψηφιακά παιχνίδια","Στρατηγική διοίκηση & καινοτομία πολιτισμού"],
        "status":"editorial","relevance":"related","match_type":"curated_scope",
        "reason":"Βιομηχανική έρευνα και πειραματική ανάπτυξη, μεταξύ άλλων στις ψηφιακές τεχνολογίες RIS3 Αττικής. Πολιτιστικές εφαρμογές μόνο εφόσον καλύπτουν συγκεκριμένη επιλέξιμη προτεραιότητα. Διάρκεια 36 μήνες. Συνολική δημόσια δαπάνη δράσης 17 εκατ. €.",
        "applicant_note":"Απαιτείται σύμπραξη επιχείρησης και ερευνητικού οργανισμού, με επιχειρήσεις τουλάχιστον στο 40% του προϋπολογισμού και υλοποίηση στην Αττική. Όχι ατομικό grant. Προθεσμία 28/01/2027 15:00 Ελλάδας. Ελέγξτε την πλήρη πρόσκληση και τυχόν τροποποιήσεις.",
        "call_status":"open","opening_date":"2026-10-06","checked_on":"2026-12-12"
    }

def external_funding(today):
    entries=[
        ("FRITZ-THYSSEN-PROJECTS-2027","Fritz Thyssen Foundation – Support of Research Projects","https://www.fritz-thyssen-stiftung.de/en/funding/types-of-support/support-of-projects/","2027-02-01","research",["Ιστορία βιβλίου & εκδόσεων","Ιστορία ιδεών & διανόησης","Νεότερη ευρωπαϊκή & ελληνική ιστορία","Σύγχρονη φιλοσοφία & αισθητική","Φιλοσοφία & θεωρία του θεάτρου","Αρχαίο δράμα & κλασική πρόσληψη","Συγκριτική θεατρική ιστορία & πολιτισμική μεταφορά","Ιστορία υποκριτικής & βιογραφίες ηθοποιών","Ιστορία θεατρικών θιάσων & ρεπερτορίου","Ιστορία & θεωρία του χορού","Μεταφρασεολογία & τεχνολογία μετάφρασης","Συγκριτική λογοτεχνία & σημειωτική","Υπολογιστική ανάλυση κειμένων & σωμάτων κειμένων","Θεατρική ιστορία & κριτική","Ψηφιακές λογοτεχνικές σπουδές","Ανθρωπιστικές επιστήμες"],"Ερευνητικά έργα περιορισμένης διάρκειας σε ιστορία, γλώσσα και πολιτισμό ή κοινωνικές επιστήμες. Απαιτείται ουσιαστική σύνδεση με το γερμανικό ερευνητικό σύστημα μέσω ερευνητών, ιδρυμάτων ή του αντικειμένου. Δεκτοί ερευνητές ξένων πανεπιστημίων υπό τους όρους του ιδρύματος. Προϋπολογισμός βάσει τεκμηριωμένων δαπανών προσωπικού, ταξιδιών και υλικών· όχι ενιαίο ποσό. Η ημερομηνία αφορά τον επόμενο κύκλο αιτήσεων."),
        ("COLUMBIA-SNF-PHI-2027","Columbia – Stavros Niarchos Foundation Public Humanities Initiative: Projects in Greece","https://snfphi.columbia.edu/projects-in-greece/","2027-01-15","project",["Εφαρμοσμένο & κοινοτικό θέατρο","Θέατρο για παιδιά & νέους","Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών","Ψηφιακή θεατρική εκπαίδευση","Νεοελληνικές σπουδές","Θεατρική ιστορία & κριτική","Πολιτισμός & κληρονομιά","Ψηφιακά αρχεία & τεκμηρίωση","Μουσειολογία & επιμέλεια εκθέσεων","VR/AR, WebXR & immersive πολιτισμός","Διαδραστικά μέσα & ψηφιακά παιχνίδια","Καλλιτεχνική έρευνα","Θέατρο & παραστατικές τέχνες"],"Χρηματοδότηση 8.000 USD για 14 μήνες από 1/3/2027 και δυνατότητα πρόσθετης ενίσχυσης δημόσιας παρουσίασης. Ατομικές και ομαδικές αιτήσεις για ιστορία, δημιουργικές τέχνες και εκπαίδευση στην Ελλάδα. Έμφαση σε δημόσιο αντίκτυπο και νεότερες γενιές. Πρόκειται για εφαρμοσμένη δημόσια ανθρωπιστική δράση, όχι αποκλειστικά ακαδημαϊκή έρευνα."),
    ]
    for id,title,url,deadline,kind,tags,reason in entries:
        if deadline<today.isoformat(): continue
        yield {"id":id,"title":title,"url":url,"deadline":deadline,"deadlines":[deadline],
                "source":"Επίσημος φορέας χρηματοδότησης","programme":"Διεθνείς χρηματοδοτήσεις",
                "category":"Χρηματοδότηση","themes":tags,"status":"editorial",
                "relevance":"related","match_type":"curated_scope","reason":reason,
                "funding_kind":kind,"call_status":"open","opening_date":"","checked_on":"2026-12-12"}

# Cross-disciplinary possibilities; not individual eligibility determinations.
EXTRA_SCOPE_TAGS = {
  "HORIZON-CL2-2027-02-HERITAGE-09-TWO-STAGE": [
    "Μεσαιωνικό & αναγεννησιακό θέατρο",
    "Σαιξπηρικές σπουδές & διασκευές",
    "Φύλο, ετερότητα & αναπαράσταση στο θέατρο",
    "Παγκόσμια & ευρωπαϊκή δραματολογία",
    "Θέατρο-ντοκουμέντο & μαρτυρία",
    "Θέατρο, κινηματογράφος & διαμεσικότητα",
    "Σκηνογραφία νέων μέσων & site-specific performance",
    "Στρατηγική διοίκηση & καινοτομία πολιτισμού",
    "Αρχαία φιλοσοφία & ψυχολογία του δράματος",
    "Νεοελληνική λογοτεχνία & διδακτική",
    "Επιθεώρηση, κωμωδία & δημοφιλή θεάματα",
    "Μεσογειακές σπουδές & πολιτισμικές ανταλλαγές"
  ],
  "HORIZON-CL2-2027-01-HERITAGE-08": [
    "Μεσαιωνικό & αναγεννησιακό θέατρο",
    "Σκηνογραφία νέων μέσων & site-specific performance",
    "Επιθεώρηση, κωμωδία & δημοφιλή θεάματα",
    "Μεσογειακές σπουδές & πολιτισμικές ανταλλαγές"
  ],
  "HORIZON-CL2-2027-01-HERITAGE-05": [
    "Στρατηγική διοίκηση & καινοτομία πολιτισμού"
  ],
  "HORIZON-CL2-2027-01-HERITAGE-07": [
    "Φύλο, ετερότητα & αναπαράσταση στο θέατρο",
    "Θέατρο-ντοκουμέντο & μαρτυρία"
  ],
  "HORIZON-CL2-2027-01-HERITAGE-02": [
    "Σκηνογραφία νέων μέσων & site-specific performance",
    "Στρατηγική διοίκηση & καινοτομία πολιτισμού"
  ],
  "FRITZ-THYSSEN-PROJECTS-2027": [
    "Μεσαιωνικό & αναγεννησιακό θέατρο",
    "Σαιξπηρικές σπουδές & διασκευές",
    "Φύλο, ετερότητα & αναπαράσταση στο θέατρο",
    "Παγκόσμια & ευρωπαϊκή δραματολογία",
    "Θέατρο, κινηματογράφος & διαμεσικότητα",
    "Αρχαία φιλοσοφία & ψυχολογία του δράματος",
    "Νεοελληνική λογοτεχνία & διδακτική",
    "Επιθεώρηση, κωμωδία & δημοφιλή θεάματα",
    "Μεσογειακές σπουδές & πολιτισμικές ανταλλαγές"
  ],
  "COLUMBIA-SNF-PHI-2027": [
    "Μεσαιωνικό & αναγεννησιακό θέατρο",
    "Φύλο, ετερότητα & αναπαράσταση στο θέατρο",
    "Θέατρο-ντοκουμέντο & μαρτυρία",
    "Σκηνογραφία νέων μέσων & site-specific performance",
    "Νεοελληνική λογοτεχνία & διδακτική",
    "Επιθεώρηση, κωμωδία & δημοφιλή θεάματα"
  ],
  "KA220-HED-2027": [
    "Νεοελληνική λογοτεχνία & διδακτική",
    "Αρχαία φιλοσοφία & ψυχολογία του δράματος",
    "Στρατηγική διοίκηση & καινοτομία πολιτισμού"
  ],
  "LAMDA-COMPARATIVE-2027": [
    "Μεσαιωνικό & αναγεννησιακό θέατρο",
    "Σαιξπηρικές σπουδές & διασκευές",
    "Φύλο, ετερότητα & αναπαράσταση στο θέατρο",
    "Παγκόσμια & ευρωπαϊκή δραματολογία",
    "Θέατρο-ντοκουμέντο & μαρτυρία",
    "Θέατρο, κινηματογράφος & διαμεσικότητα",
    "Αρχαία φιλοσοφία & ψυχολογία του δράματος",
    "Επιθεώρηση, κωμωδία & δημοφιλή θεάματα",
    "Φιλοσοφία & θεωρία του θεάτρου",
    "Σύγχρονη δραματουργία & τραγικό",
    "Θεατρική & δημιουργική γραφή",
    "Αρχαίο δράμα & κλασική πρόσληψη"
  ],
  "EASTAP-LISBON-2027": [
    "Θέατρο-ντοκουμέντο & μαρτυρία",
    "Φύλο, ετερότητα & αναπαράσταση στο θέατρο",
    "Φιλοσοφία & θεωρία του θεάτρου"
  ],
  "ISTR-LIMINAL-2027": [
    "Σκηνογραφία νέων μέσων & site-specific performance",
    "Παγκόσμια & ευρωπαϊκή δραματολογία",
    "Φύλο, ετερότητα & αναπαράσταση στο θέατρο"
  ],
  "THEATRALIA-2027-2": [
    "Παγκόσμια & ευρωπαϊκή δραματολογία",
    "Νεοελληνική λογοτεχνία & διδακτική",
    "Θέατρο, κινηματογράφος & διαμεσικότητα"
  ],
  "NCCPR-OULU-2027": [
    "Στρατηγική διοίκηση & καινοτομία πολιτισμού"
  ],
  "CLASSICS-DISCARD-CFP-2027": [
    "Αρχαία φιλοσοφία & ψυχολογία του δράματος"
  ],
  "PRINCETON-SEEGER-2027": [
    "Νεοελληνική λογοτεχνία & διδακτική",
    "Επιθεώρηση, κωμωδία & δημοφιλή θεάματα",
    "Μεσογειακές σπουδές & πολιτισμικές ανταλλαγές"
  ],
  "HOUGHTON-THEATRE-2027": [
    "Μεσαιωνικό & αναγεννησιακό θέατρο",
    "Σαιξπηρικές σπουδές & διασκευές",
    "Επιθεώρηση, κωμωδία & δημοφιλή θεάματα"
  ],
  "DCAC-2027": [
    "Σκηνογραφία νέων μέσων & site-specific performance",
    "Θέατρο, κινηματογράφος & διαμεσικότητα"
  ],
  "EVA-LONDON-2027": [
    "Σκηνογραφία νέων μέσων & site-specific performance",
    "Θέατρο, κινηματογράφος & διαμεσικότητα"
  ]
}

def remaining_calls(today):
    entries=[
        ("MSA-FACULTY-2027","Mediterranean Studies Association – Grant for Faculty Research","https://www.mediterraneanstudies.org/download/guidelines-for-annual-grant-for-faculty-research2027.pdf","2027-02-01","Χρηματοδότηση","research","3.000 USD",["Μεσογειακές σπουδές & πολιτισμικές ανταλλαγές","Μεσαιωνικό & αναγεννησιακό θέατρο","Θεατρική ιστορία & κριτική","Θέατρο της διασποράς & μετανάστευση","Νεότερη ευρωπαϊκή & ελληνική ιστορία","Συγκριτική θεατρική ιστορία & πολιτισμική μεταφορά","Αρχαίο δράμα & κλασική πρόσληψη","Ψηφιακά αρχεία & τεκμηρίωση","Νεοελληνικές σπουδές"],"Διακρατική και διεπιστημονική έρευνα με ουσιαστικό αντικείμενο τη Μεσόγειο. Για διδάσκοντες ανθρωπιστικών επιστημών, τεχνών και κοινωνικών επιστημών. Απαιτείται ενεργή ιδιότητα μέλους MSA, σχέδιο εργασίας και προϋπολογισμός."),
        ("BSA-SMALL-2027","British Shakespeare Association – Small Grants Fund","https://www.britishshakespeare.ws/bsa-small-grants-fund-2/","2027-03-31","Χρηματοδότηση","project","Έως 500 GBP",["Μεσαιωνικό & αναγεννησιακό θέατρο","Σαιξπηρικές σπουδές & διασκευές","Φύλο, ετερότητα & αναπαράσταση στο θέατρο","Θέατρο, κινηματογράφος & διαμεσικότητα","Ψηφιακά αρχεία & τεκμηρίωση","Θεατρική μετάφραση & δραματουργία","Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών"],"Μικτή χρηματοδότηση έρευνας ή εκδήλωσης σχετικής με τον Σαίξπηρ. Απαιτείται ενεργή συνδρομή BSA. Μία αίτηση ανά κύκλο και δύο έτη από προηγούμενη ενίσχυση."),
        ("FOLGER-LONG-2027","Folger Institute – Long-term Scholarly Fellowships 2027–28","https://www.folger.edu/research/the-folger-institute/fellowships/apply-for-a-fellowship/long-term-fellowships/","2026-12-15","Υποτροφία","","35.000 USD / 5 μήνες ή 70.000 USD / 9 μήνες",["Μεσαιωνικό & αναγεννησιακό θέατρο","Σαιξπηρικές σπουδές & διασκευές","Ιστορία βιβλίου & εκδόσεων","Ψηφιακά αρχεία & τεκμηρίωση","Συγκριτική λογοτεχνία & σημειωτική","Ιστορία ιδεών & διανόησης"],"Έρευνα πρώιμης νεότερης εποχής με σύνδεση προς τις συλλογές Folger. Ελέγξτε τους όρους τίτλου σπουδών, διαμονής και πλήρους απασχόλησης."),
        ("FOLGER-SHORT-2027","Folger Institute – Short-term Scholarly Fellowships 2027–28","https://www.folger.edu/research/the-folger-institute/fellowships/apply-for-a-fellowship/short-term-fellowships/","2027-01-15","Υποτροφία","","",["Μεσαιωνικό & αναγεννησιακό θέατρο","Σαιξπηρικές σπουδές & διασκευές","Ιστορία βιβλίου & εκδόσεων","Ψηφιακά αρχεία & τεκμηρίωση","Συγκριτική λογοτεχνία & σημειωτική"],"Βραχεία ερευνητική φιλοξενία σε συναφή πεδία και συλλογές Folger. Ελέγξτε όρους επιλεξιμότητας, διάρκειας και χρηματοδότησης στην επίσημη σελίδα."),
        ("BSA-CFP-2027","Sounding Shakespeare: Voice, Music, Sound, Silence","https://www.britishshakespeare.ws/conference/","2027-01-25","Call for Papers","","",["Μεσαιωνικό & αναγεννησιακό θέατρο","Σαιξπηρικές σπουδές & διασκευές","Φύλο, ετερότητα & αναπαράσταση στο θέατρο","Θέατρο, κινηματογράφος & διαμεσικότητα","Θεατρική μετάφραση & δραματουργία","Υποκριτική & σκηνοθεσία"],"University of Leeds, 21–24/7/2027. Φωνή, σιωπή, μουσική, κινηματογραφικές διασκευές και ψηφιακές παραστάσεις. Η προθεσμία αφορά τον δεύτερο κύκλο προτάσεων."),
        ("THEATRICAL-VOICE-2027","Theatrical Voice Research Centre Conference 2027","https://www.surrey.ac.uk/news/theatrical-voice-research-centre-conference-2027-call-papers","2027-01-15","Call for Papers","","",["Φύλο, ετερότητα & αναπαράσταση στο θέατρο","Θέατρο, κινηματογράφος & διαμεσικότητα","Επιθεώρηση, κωμωδία & δημοφιλή θεάματα","Υποκριτική & σκηνοθεσία","Αρχαίο δράμα & κλασική πρόσληψη","Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών"],"Newcastle University, 3–5/6/2027. Θεατρική φωνή και παραστασιακή έρευνα. Ελέγξτε τους ειδικούς όρους υποβολής."),
        ("USF-MEDIEVAL-2027","The Medieval Reception of Greek Antiquity","https://classicalstudies.org/scs-news/cfp-medieval-reception-greek-antiquity","2027-01-05","Call for Papers","","",["Μεσαιωνικό & αναγεννησιακό θέατρο","Αρχαία φιλοσοφία & ψυχολογία του δράματος","Αρχαίο δράμα & κλασική πρόσληψη","Θεατρική μετάφραση & δραματουργία"],"University of South Florida, 22–24/4/2027. Μεσαιωνική πρόσληψη αρχαίας ελληνικής γραμματείας. Ανώνυμη περίληψη 200–250 λέξεων. Συναφές με το θέατρο μόνο εφόσον η πρόταση αφορά τη μεσαιωνική πρόσληψη."),
    ]
    for id,title,url,deadline,category,kind,amount,themes,reason in entries:
        if deadline<today.isoformat(): continue
        item={"id":id,"title":title,"url":url,"deadline":deadline,"deadlines":[deadline],
              "programme":"Διεθνείς ευκαιρίες","source":"Επίσημος φορέας","category":category,
              "themes":themes,"status":"editorial","relevance":"related","match_type":"curated_scope",
              "reason":reason,"call_status":"open","opening_date":"","checked_on":"2026-12-12"}
        if kind: item["funding_kind"]=kind
        if amount: item["funding_amount"]=amount
        yield item

def extend_scope(item):
    additional=EXTRA_SCOPE_TAGS.get(item["id"].upper(),[])
    if additional:
        item["themes"]=list(dict.fromkeys(item["themes"]+additional))
        item["match_type"]="curated_scope"
    return item

def collect_term(term, today, searcher=search):
    records={}; capped=False
    try:
        for page in range(1,4):
            rows,total=searcher(term,page)
            for row in rows:
                item=normalise(row,today)
                if item: records[item["id"]]=item
            if len(rows)<50 or (isinstance(total,int) and page*50>=total): break
            if page==3: capped=True
    except Exception as exc:
        return records,capped,f"{type(exc).__name__}: {exc}"
    return records,capped,None

def collect_queries(terms, today, searcher=search, workers=MAX_QUERY_WORKERS):
    records={}; failures=[]; successful=0; truncated=[]
    terms=list(dict.fromkeys(terms))
    # executor.map returns results in original query order, keeping the previous
    # deterministic last-query-wins merge even when requests finish out of order.
    with ThreadPoolExecutor(max_workers=max(1,min(MAX_QUERY_WORKERS,workers))) as pool:
        for term,(items,capped,error) in zip(terms,pool.map(lambda term:collect_term(term,today,searcher),terms)):
            records.update(items)
            if capped: truncated.append(term)
            if error:
                failures.append(term)
                print(f"{term}: {error}")
            else: successful+=1
    return records,failures,successful,truncated

# Explicit editorial distinction: a CFP is not necessarily a journal call.
# A conference with proceedings alone stays a conference.
PAPER_TYPES = {"MMVE-2027": ["conference"],
  "ATR-CFP-2027": [
    "publication"
  ],
  "EDTH-CFP-28": [
    "publication"
  ],
  "ARTS-THEATRE-VRAI-2027": [
    "publication"
  ],
  "ADAPTATION-DIGITAL-BODIES-2027": [
    "publication"
  ],
  "THS-MIGRATION-2028": [
    "publication"
  ],
  "THEATRALIA-2027-2": [
    "publication"
  ],
  "DANCE-CHRONICLE-MONSTER-2027": [
    "publication"
  ],
  "UNIBO-DANZA-2027": [
    "publication"
  ],
  "CLASSICS-DISCARD-CFP-2027": [
    "conference"
  ],
  "DAMU-EMBODIED-2027": [
    "conference"
  ],
  "ITYARN-ATINA-2027": [
    "conference"
  ],
  "EASTAP-LISBON-2027": [
    "conference"
  ],
  "ISTR-LIMINAL-2027": [
    "conference"
  ],
  "MPIEA-AESTHETICS-2027": [
    "conference"
  ],
  "ZARAGOZA-POSTHUMAN-2027": [
    "conference"
  ],
  "DGS-VIENNA-2027": [
    "conference"
  ],
  "UTRECHT-HOK-2027": [
    "conference"
  ],
  "SIGHUM-2027": [
    "conference"
  ],
  "UPF-MARGINS-2027": [
    "conference"
  ],
  "DARIAH-ANNUAL-2027": [
    "conference"
  ],
  "EAMT-2027": [
    "conference"
  ],
  "HTN-GHENT-2027": [
    "conference"
  ],
  "ASHPC-2027": [
    "conference"
  ],
  "DCAC-2027": [
    "conference"
  ],
  "EVA-LONDON-2027": [
    "conference"
  ],
  "AARHUS-AI-SSH-2027": [
    "conference"
  ],
  "HPSF-2027": [
    "conference"
  ],
  "ISC-POSTERS-2027": [
    "conference"
  ],
  "CASAXR-2027": [
    "conference"
  ],
  "LAMDA-COMPARATIVE-2027": [
    "conference"
  ],
  "SMI-ICTMD-DANCE-2027": [
    "conference"
  ],
  "CND-DANCE-POWER-2027": [
    "conference"
  ],
  "HM-ATHENS-ARTS-2027": [
    "conference"
  ],
  "NCCPR-OULU-2027": [
    "conference"
  ],
  "BSA-CFP-2027": [
    "conference"
  ],
  "THEATRICAL-VOICE-2027": [
    "conference"
  ],
  "USF-MEDIEVAL-2027": [
    "conference"
  ],
  "CCLS-2027": [
    "conference",
    "publication"
  ]
}

def opportunity_types(item):
    category=item.get("category","")
    if category=="Call for Papers":
        return list(PAPER_TYPES.get(item["id"].upper(),["cfp_review"]))
    if category=="Χρηματοδότηση":
        kind=item.get("funding_kind","unclassified")
        return [kind if kind in ("research","project","unclassified") else "unclassified"]
    if category=="Υποτροφία": return ["fellowship"]
    if category in ("Καλλιτεχνική φιλοξενία","Καλλιτεχνική κινητικότητα","Καλλιτεχνική παραγωγή"): return ["artistic"]
    return ["other"]

def additional_technology_calls(today):
    entries=[
    [
        "NLNET-RESTACK-2027",
        "NLnet Restack – Open Internet Stack",
        "https://nlnet.nl/restack/",
        "2027-01-03",
        "NLnet",
        "Χρηματοδότηση",
        "research",
        "5.000–50.000 €",
        [
            "Research Software Engineering",
            "Cloud, HPC & ερευνητικές υποδομές",
            "DevOps & αυτοματοποίηση έρευνας"
        ],
        "Ανοικτές τεχνολογικές υποδομές, ασφάλεια, αναπαραγωγιμότητα και αυτοματοποίηση εγκατάστασης. Υποχρεωτική ανοικτή άδεια. Τα συνηθισμένα GenAI projects δεν εμπίπτουν στο αντικείμενο.",
        "Ελέγξτε τους όρους επιλεξιμότητας και τη συμβατότητα με την ιδιότητα ΕΤΕΠ/ΕΚΠΑ. Προθεσμία 12:00 CET."
    ],
    [
        "EOSC-GRAVITY-2-2027",
        "EOSC Gravity – Inter-project Grants, call 2",
        "https://eosc.eu/news/second-call-for-inter-project-proposals-under-eosc-gravity-now-open",
        "2027-02-01",
        "EOSC Gravity",
        "Χρηματοδότηση",
        "project",
        "Έως 50.000 € ανά έργο",
        [
            "Research Software Engineering",
            "Cloud, HPC & ερευνητικές υποδομές",
            "DevOps & αυτοματοποίηση έρευνας"
        ],
        "Ερευνητικές εφαρμογές πολλαπλών κόμβων της EOSC Federation. Έξι μήνες υλοποίησης.",
        "Απαιτείται γραπτή υποστήριξη από τους υπάρχοντες κόμβους EOSC που συμμετέχουν. Προθεσμία 14:00 CET."
    ],
    [
        "HORIZON-JU-EUROHPC-2026-AIFSW-15",
        "Development of the Artificial Intelligence Factories software stack",
        "https://www.eurohpc-ju.europa.eu/development-artificial-intelligence-factories-software-stack_en",
        "2027-04-06",
        "EuroHPC JU",
        "Χρηματοδότηση",
        "project",
        "",
        [
            "Research Software Engineering",
            "Cloud, HPC & ερευνητικές υποδομές",
            "DevOps & αυτοματοποίηση έρευνας",
            "AI agents & τεχνητή νοημοσύνη στην έρευνα"
        ],
        "Ευρωπαϊκή πλατφόρμα λογισμικού AI Factories: provisioning, orchestration, MLOps, agentic workflows, ασφάλεια και ανοικτός κώδικας.",
        "Μεγάλης κλίμακας θεσμικό έργο. Εξετάστε συμμετοχή ως τεχνικός ερευνητικός συνεργάτης σε κατάλληλη κοινοπραξία· όχι ατομικό grant. Προθεσμία 17:00 CEST."
    ],
    [
        "MMVE-2027",
        "MMVE 2027 – Immersive Mixed and Virtual Environment Systems",
        "https://mmve-workshop.org/2027/index.html",
        "2027-01-11",
        "ACM MMSys workshop",
        "Call for Papers",
        "",
        "",
        [
            "VR/AR, WebXR & immersive πολιτισμός",
            "Computer Graphics & animation",
            "Διαδραστικά μέσα & ψηφιακά παιχνίδια"
        ],
        "Ερευνητικές εργασίες για immersive media, αξιολόγηση απόδοσης, προσβασιμότητα και εφαρμογές XR. Γάνδη, 30 Μαρτίου–2 Απριλίου 2027.",
        "Προθεσμία υποβολής 11 Ιανουαρίου 23:59:59 CET. Δεν αποτελεί χρηματοδότηση."
    ]
]
    for id,title,url,deadline,programme,category,kind,amount,themes,reason,note in entries:
        if deadline<today.isoformat(): continue
        item={"id":id,"title":title,"url":url,"deadline":deadline,"deadlines":[deadline],"programme":programme,"source":programme,"category":category,"themes":themes,"status":"editorial","match_type":"title","relevance":"related","reason":reason,"call_status":"open","opening_date":"","checked_on":"2026-12-12","technical_only":True,"applicant_note":note}
        if kind: item["funding_kind"]=kind
        if amount: item["funding_amount"]=amount
        yield item

def main():
    today=dt.datetime.now(ZoneInfo("Europe/Athens")).date()
    started=time.monotonic()
    records,failures,successful,truncated=collect_queries(QUERIES,today)
    if not successful: raise SystemExit("All API queries failed; do not deploy an empty replacement.")
    # Official annual call is published outside Funding & Tenders (national agencies).
    # Dated editorial entry, expires automatically; not presented as a theatre-only call.
    if today <= dt.date(2027,3,9):
        records["KA220-HED-2027"]={"id":"KA220-HED-2027","title":"Erasmus+ 2027 – Συμπράξεις συνεργασίας στην ανώτατη εκπαίδευση (KA220-HED)","url":"https://erasmus-plus.ec.europa.eu/programme-guide/part-b/key-action-2/cooperation-partnerships","deadline":"2027-03-09","deadlines":["2027-03-09"],"source":"Ευρωπαϊκή Επιτροπή · Erasmus+","category":"Χρηματοδότηση","programme":"Erasmus+","themes":[EDU_TAG,"Εκπαίδευση & τέχνες","Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών"],"status":"editorial","match_type":"general","relevance":"general","reason":"Οριζόντια εκπαιδευτική χρηματοδότηση· δυνατότητα πρότασης για ψηφιακή θεατρική παιδαγωγική με διεθνείς εταίρους. Όχι ειδική πρόσκληση θεάτρου. Προθεσμία 12:00 Βρυξελλών.","call_status":"open","opening_date":"","checked_on":"2026-12-12"}
    for item in [*editorial_calls(today),*performance_calls(today),*classics_calls(today),*drama_education_calls(today),*visual_calls(today),*philosophy_calls(today),*history_calls(today),*text_research_calls(today),*technology_calls(today),*theatre_history_calls(today),*dance_calls(today),*production_calls(today),*external_funding(today),*remaining_calls(today),*attica_research_calls(today)]:
        if item["id"] not in records: records[item["id"]]=item
    # Retain registry status/dates when available, enrich by exact topic code.
    existing={k.upper() for k in records}
    for item in reviewed_funding(today):
        if item["id"].upper() not in existing:
            records[item["id"]]=item
    for item in additional_technology_calls(today):
        existing_key=next((k for k in records if k.upper()==item["id"].upper()),None)
        if existing_key:
            original=records.pop(existing_key)
            item["themes"]=list(dict.fromkeys(original.get("themes",[])+item["themes"]))
        records[item["id"]]=item
    records={k:enrich_specialist(extend_scope(funding_enrich(v))) for k,v in records.items()}
    for item in records.values():
        item["opportunity_types"]=opportunity_types(item)
    output={"updated_on":today.isoformat(),"partial":bool(failures or truncated),"failed_queries":failures,"capped_queries":truncated,"items":sorted(records.values(),key=lambda x:(x["deadline"],x["title"]))}
    from solo_scout import discover_solo
    output["solo_discovery"]=discover_solo(today)
    (ROOT/"opportunities.json").write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"{len(records)} candidate grants; successful queries: {successful}/{len(QUERIES)}; workers: {MAX_QUERY_WORKERS}; elapsed {time.monotonic()-started:.1f}s")
if __name__=="__main__": main()
