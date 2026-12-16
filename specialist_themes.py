"""Specific humanities interests. Title patterns and explicit reviewed thematic scope are separate."""
import re

SPECIALIST_THEMES = {
    "Βενετοκρατία, λατινοκρατία & ελληνικός πολιτισμός": "\\b(venetian crete|venetian rule in (?:greece|crete|the aegean)|latin[- ]ruled (?:greece|greek lands|aegean)|frankish greece|greek venetian cultural exchange)\\b",
    "Κρητικό θέατρο & αναγεννησιακή δραματουργία": "\\b(cretan (?:theatre|theater|drama|renaissance|comedy)|greek renaissance (?:theatre|theater|drama)|renaissance dramaturgy)\\b",
    "Θέατρο του Μπαρόκ & πρώιμη νεότερη Ευρώπη": "\\b(baroque (?:theatre|theater|drama|performance)|early modern (?:european )?(?:theatre|theater|drama|dramaturgy|stage))\\b",
    "Νεοελληνικό θέατρο 19ου–20ού αιώνα": "\\b(?:nineteenth|twentieth|19th|20th)[ -]century (?:modern )?greek (?:theatre|theater|drama)\\b|\\b(?:modern )?greek (?:theatre|theater|drama) (?:in the )?(?:nineteenth|twentieth|19th|20th)[ -]century\\b",
    "Βαλκανικές σπουδές & πολιτισμικές ανταλλαγές": "\\b(balkan studies|balkan cultural history|balkan (?:theatre|theater|drama|cultural exchange)|southeast(?:ern)? european cultural history)\\b",
    "Ιστορικά αρχεία & έκδοση πρωτογενών πηγών": "\\b(archival research|historical archives|historical source editions|scholarly editions? of (?:historical|primary) sources|editing primary sources|documentary editions?)\\b",
    "Μεταπολεμική & σύγχρονη νεοελληνική δραματουργία": "\\b(?:post[- ]?war|contemporary|modern) greek (?:drama|dramaturgy|dramatic literature|theatre|theater)\\b",
    "Σκηνικά αντικείμενα, αντικειμενοθέατρο & υλικός πολιτισμός": "\\b(stage objects?|scenic objects?|theatrical props?|theatre props?|theater props?|object theatre|object theater|theatrical material culture|material culture of (?:theatre|theater|performance))\\b",
    "Σημειωτική του θεάτρου & της παράστασης": "\\b((?:theatre|theater|theatrical|performance|dramatic|stage) semiotics|semiotics of (?:theatre|theater|performance|the stage))\\b",
    "Συγκριτική δραματολογία": "\\b(comparative drama(?:tology|turgy|tic literature)?|comparative (?:theatre|theater) studies|comparative dramatic studies)\\b",
    "Θέατρο του παραλόγου & ευρωπαϊκός μοντερνισμός": "\\b(theat(?:re|er) of the absurd|absurdist (?:theatre|theater|drama)|dramatic modernism|modernist (?:theatre|theater|drama)|pirandello|jean genet|eug[eè]ne ionesco|samuel beckett)\\b",
    "Γαλλόφωνη & ιταλική δραματουργία": "\\b(?:french|francophone|italian) (?:theatre|theater|drama|dramaturgy|dramatic literature)\\b",
    "Θεατρικός χώρος, εγκλεισμός & χωρικές αναπαραστάσεις": "\\b(prison theatre|prison theater|theatre in prisons|theater in prisons|carceral performance|theatrical spatiality|spatial dramaturgy|dramaturgy of space)\\b",
    "Θεατρική αγωγή στην πρωτοβάθμια εκπαίδευση": "\\b(?:drama|theatre|theater|arts)[ -](?:education|pedagogy|teaching|learning|in education)\\b.{0,80}\\b(?:primary|elementary) (?:education|school\\w*)\\b|\\b(?:primary|elementary) (?:education|school\\w*)\\b.{0,80}\\b(?:drama|theatre|theater|arts)(?: education| pedagogy| teaching)?\\b",
    "Θέατρο, προσφυγικές σπουδές & αναπαράσταση του ξένου": "\\b(?:refugees?|asylum seekers?|forced migration|displacement|representation of (?:the )?(?:foreigner|stranger|other))\\b.{0,80}\\b(?:theatre|theater|drama|dramaturgy|performing arts|performance)\\b|\\b(?:theatre|theater|drama|dramaturgy|performing arts|performance)\\b.{0,80}\\b(?:refugees?|asylum seekers?|forced migration|displacement|representation of (?:the )?(?:foreigner|stranger|other))\\b",
    "Διαπολιτισμικό θέατρο & πολυπολιτισμικότητα": "\\b(intercultural (?:theatre|theater|drama|performance)|multicultural (?:theatre|theater|drama|performance)|cross-cultural (?:theatre|theater|dramaturgy)|intercultural dialogue through (?:theatre|theater|arts))\\b",
    "Ρατσισμός, ξενοφοβία & παραστατικές τέχνες": "\\b(?:racism|xenophobia|anti[- ]racism|racial discrimination)\\b.{0,80}\\b(?:theatre|theater|drama|dramaturgy|performing arts|performance)\\b|\\b(?:theatre|theater|drama|dramaturgy|performing arts|performance)\\b.{0,80}\\b(?:racism|xenophobia|anti[- ]racism|racial discrimination)\\b",
    "Κριτικός ρεαλισμός & ερευνητική δραματουργία": "\\b(?:critical realism|social realism|research[- ]based dramaturgy|investigative dramaturgy)\\b.{0,60}\\b(?:theatre|theater|drama|dramaturgy|performance)\\b|\\b(?:theatre|theater|drama|dramaturgy|performance)\\b.{0,60}\\b(?:critical realism|social realism)\\b|\\b(?:research[- ]based|investigative) dramaturgy\\b",
    "Φιλοσοφία της φιλοξενίας & ετερότητα": "\\b(philosophy of hospitality|ethics of hospitality|hospitality and alterity|hospitality and otherness|hospitality and xenophobia)\\b",
}
SPECIALIST_QUERIES = ["venetian crete Greek cultural history","Cretan renaissance theatre","baroque early modern theatre","nineteenth twentieth century Greek theatre","Balkan studies cultural history","historical archives scholarly editions primary sources","contemporary postwar Greek drama","stage objects object theatre material culture","theatre performance semiotics","comparative drama dramaturgy","theatre of the absurd dramatic modernism","French Italian dramaturgy","theatre space spatial dramaturgy","drama education primary schools","refugee theatre forced migration performance","intercultural theatre multicultural performance","anti-racism theatre performing arts","critical realism research based dramaturgy","philosophy hospitality alterity","postdoctoral fellowships humanities","individual research grants humanities"]

# Exact programme IDs: potential research fit, not a guarantee of subject or applicant eligibility.
SPECIALIST_SCOPE = {
    "MSA-FACULTY-2027": ["Βενετοκρατία, λατινοκρατία & ελληνικός πολιτισμός","Κρητικό θέατρο & αναγεννησιακή δραματουργία"],
    "FOLGER-SHORT-2027": ["Κρητικό θέατρο & αναγεννησιακή δραματουργία","Θέατρο του Μπαρόκ & πρώιμη νεότερη Ευρώπη"],
    "BSA-CFP-2027": ["Θέατρο του Μπαρόκ & πρώιμη νεότερη Ευρώπη"],
    "PRINCETON-SEEGER-2027": ["Νεοελληνικό θέατρο 19ου–20ού αιώνα","Μεταπολεμική & σύγχρονη νεοελληνική δραματουργία"],
    "HARVARD-BSA-MGS-2027": ["Νεοελληνικό θέατρο 19ου–20ού αιώνα","Μεταπολεμική & σύγχρονη νεοελληνική δραματουργία"],
    "THEATRALIA-2027-2": ["Νεοελληνικό θέατρο 19ου–20ού αιώνα"],
    "THS-MIGRATION-2028": ["Νεοελληνικό θέατρο 19ου–20ού αιώνα","Ιστορικά αρχεία & έκδοση πρωτογενών πηγών"],
    "HOUGHTON-THEATRE-2027": ["Ιστορικά αρχεία & έκδοση πρωτογενών πηγών"],
    "CHICAGO-PLATZMAN-2027": ["Ιστορικά αρχεία & έκδοση πρωτογενών πηγών"],
    "LAMDA-COMPARATIVE-2027": ["Μεταπολεμική & σύγχρονη νεοελληνική δραματουργία","Συγκριτική δραματολογία"],
    "KA220-SCH-2027": ["Θεατρική αγωγή στην πρωτοβάθμια εκπαίδευση"],
    "COLUMBIA-SNF-PHI-2027": ["Θεατρική αγωγή στην πρωτοβάθμια εκπαίδευση"],
    "HORIZON-CL2-2027-01-TRANSFO-05": ["Θεατρική αγωγή στην πρωτοβάθμια εκπαίδευση"],
    "CERV-2026-CITIZENS-REM-HISTMIGRATION": ["Θέατρο, προσφυγικές σπουδές & αναπαράσταση του ξένου","Διαπολιτισμικό θέατρο & πολυπολιτισμικότητα"],
    "HORIZON-CL2-2027-01-HERITAGE-07": ["Θέατρο, προσφυγικές σπουδές & αναπαράσταση του ξένου"],
    "KA220-ADU-YOU-2027": ["Διαπολιτισμικό θέατρο & πολυπολιτισμικότητα"],
}

def specialist_tags(title):
    return [label for label, pattern in SPECIALIST_THEMES.items() if re.search(pattern, title, re.I)]

def enrich_specialist(item):
    title_tags = specialist_tags(item.get("title", ""))
    scope_tags = SPECIALIST_SCOPE.get(item.get("id", "").upper(), [])
    item["themes"] = list(dict.fromkeys(item.get("themes", []) + title_tags + scope_tags))
    if scope_tags and item.get("match_type") != "general":
        item["match_type"] = "curated_scope"
    return item
