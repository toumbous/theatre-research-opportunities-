"""Edition-specific, editorial doctoral eligibility. Never infer from title or no-PhD requirement."""
from __future__ import annotations
import copy
import datetime as dt
import json
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
REVIEWED = "2026-12-20"
# Each evidence URL is the organiser's own call/eligibility page (not an aggregator).
# A new deadline or edition requires a new review. Notes paraphrase the source.
def reviewed(id, title, source, url, deadline, kind, status, note, themes, *, amount="", evidence=None, relevance="direct"):
    return {
        "id": id, "title": title, "programme": source, "source": source, "url": url,
        "deadline": deadline, "deadlines": [deadline],
        "category": "Υποτροφία" if kind == "fellowship" else "Call for Papers" if kind in {"conference","publication","workshop"} else "Χρηματοδότηση",
        "opportunity_types": [kind] if kind != "workshop" else ["workshop","conference"],
        "themes": themes, "status": "editorial", "call_status": "open",
        "opening_date": "", "relevance": relevance, "match_type": "curated_scope",
        "reason": note, "checked_on": REVIEWED,
        "doctoral_eligibility": {"status": status, "evidence_url": evidence or url, "checked_on": REVIEWED,
                                "deadline": deadline, "kind": kind, "note": note},
        **({"funding_amount": amount} if amount else {})
    }

REGISTRY = [
    reviewed("HFRI-6TH-PHD-2027", "ΕΛΙΔΕΚ – 6η Προκήρυξη Υποτροφιών Υποψηφίων Διδακτόρων",
             "ΕΛΙΔΕΚ", "https://www.elidek.gr/details/?id=55", "2027-01-29", "fellowship", "targeted",
             "Αφορά υποψήφιους διδάκτορες ελληνικών ΑΕΙ, συμπεριλαμβανομένων των ανθρωπιστικών επιστημών. Ισχύουν ειδικοί όροι για τον χρόνο ορισμού της τριμελούς επιτροπής. Λήξη στις 13:00 ώρα Ελλάδας.",
             ["Ανθρωπιστικές επιστήμες", "Θέατρο & παραστατικές τέχνες"],
             evidence="https://www.elidek.gr/fq_6th_phd/", amount="1.000 € / μήνα, 18–36 μήνες"),
    reviewed("CHS-HELLENIC-PREDOC-2027", "Ερευνητικές Υποτροφίες Ελληνικών Σπουδών 2027–2028",
             "Harvard · Κέντρο Ελληνικών Σπουδών", "https://greece.chs.harvard.edu/research-fellowships/hellenic-studies-predoc",
             "2027-01-31", "fellowship", "targeted",
             "Υποψήφιοι διδάκτορες πανεπιστημίων στην Ελλάδα που έχουν ολοκληρώσει τουλάχιστον το πρώτο έτος και ερευνούν τον αρχαίο ελληνικό πολιτισμό έως την ύστερη αρχαιότητα. Απαιτούνται αγγλικά.",
             ["Αρχαίο δράμα & κλασική πρόσληψη", "Ανθρωπιστικές επιστήμες"], amount="Ερευνητική ενίσχυση έως 3.000 €"),
    reviewed("THEATRICAL-VOICE-2027", "Theatrical Voice Research Centre Conference 2027",
             "University of Surrey / Newcastle University",
             "https://www.surrey.ac.uk/news/theatrical-voice-research-centre-conference-2027-call-papers",
             "2027-01-15", "conference", "eligible",
             "Η πρόσκληση αναφέρει ρητά υποψήφιους διδάκτορες. Θεματική: θεατρική φωνή, ερμηνεία, ιστορία και παραστασιακή έρευνα. Υποβολή περίληψης.",
             ["Θέατρο & παραστατικές τέχνες", "Υποκριτική & σκηνοθεσία"]),
    reviewed("ISTR-LIMINAL-2027", "Irish Society for Theatre Research – Liminal Stages",
             "Irish Society for Theatre Research", "https://istr.ie/istr-conference-2027/",
             "2027-02-07", "conference", "targeted",
             "Ειδικό πάνελ για υποψήφιους διδάκτορες με ανατροφοδότηση. Δηλώστε το ενδιαφέρον σας για το πάνελ στο email υποβολής. Για παρουσίαση απαιτείται ενεργή ιδιότητα μέλους ISTR.",
             ["Θεατρική ιστορία & κριτική", "Σκηνογραφία & ενδυματολογία", "Θέατρο & παραστατικές τέχνες"]),
    reviewed("NECS-GRADUATE-WORKSHOP-2027", "NECS Graduate Workshop – Researching Film and Media Audiences",
             "European Network for Cinema and Media Studies",
             "https://cms.necs.org/sites/default/files/documents/media/necs_2027_gw_call_for_papers_0.pdf",
             "2027-01-28", "workshop", "targeted",
             "Εργαστήριο για μεταπτυχιακούς και υποψήφιους διδάκτορες στην έρευνα κοινού και μέσων. Απαιτείται ενεργή συνδρομή NECS για το 2027. Τα έξοδα ταξιδιού/διαμονής καλύπτονται από τους συμμετέχοντες.",
             ["Θέατρο, κινηματογράφος & διαμεσικότητα", "Κοινωνιολογία του θεάτρου"], relevance="related"),
    reviewed("RIJKSMUSEUM-JOHAN-HUIZINGA-2027", "Johan Huizinga Fellowship 2027–2028",
             "Rijksmuseum", "https://www.rijksmuseum.nl/en/education/university-education/fellowship/johan-huizinga-fellowship",
             "2027-02-04", "fellowship", "eligible",
             "Δεκτοί υποψήφιοι διδάκτορες όλων των εθνικοτήτων, για έρευνα στην ιστορική και κοινωνική σημασία αντικειμένων της συλλογής. Απαιτείται σύνδεση του έργου με τη διατριβή και τις συλλογές.",
             ["Μουσειολογία & επιμέλεια εκθέσεων", "Πολιτισμός & κληρονομιά"], amount="39.000 € για 12 μήνες (προ φόρων/κρατήσεων)", relevance="related"),
    reviewed("HOUGHTON-THEATRE-2027", "Harvard Houghton Library – Visiting Fellowships",
             "Harvard Library", "https://library.harvard.edu/about/grants-fellowships/houghton-library-visiting-fellowships",
             "2027-01-15", "fellowship", "eligible",
             "Δεκτοί υποψήφιοι διδάκτορες όλων των εθνικοτήτων. Περιλαμβάνονται συλλογές θεάτρου, χορού και παραστατικών τεχνών. Απαιτείται ερευνητική πρόταση που αξιοποιεί συγκεκριμένα τεκμήρια και τετράβδομη παρουσία στη βιβλιοθήκη.",
             ["Θεατρική ιστορία & κριτική", "Ψηφιακά αρχεία & τεκμηρίωση", "Θέατρο & παραστατικές τέχνες"],
             amount="4.500 USD"),
    reviewed("FOLGER-SHORT-2027", "Folger Institute – Short-term Scholarly Fellowships 2027–28",
             "Folger Shakespeare Library", "https://www.folger.edu/research/the-folger-institute/fellowships/apply-for-a-fellowship/short-term-fellowships/",
             "2027-01-15", "fellowship", "eligible",
             "Δεκτοί υποψήφιοι διδάκτορες στο στάδιο ABD ή ισοδύναμο διεθνές στάδιο. Η έρευνα πρέπει να αξιοποιεί τις συλλογές/προγράμματα Folger. Δυνατή επιτόπια, εξ αποστάσεως ή μικτή φιλοξενία.",
             ["Σαιξπηρικές σπουδές & διασκευές", "Θεατρική ιστορία & κριτική", "Ψηφιακά αρχεία & τεκμηρίωση"]),
]

def parse_date(s):
    if not isinstance(s, str):
        raise ValueError("invalid date")
    d = dt.date.fromisoformat(s)
    if d.isoformat() != s:
        raise ValueError("invalid date format")
    return d

def official_https(value):
    try:
        u = urlparse(value)
        return u.scheme == "https" and bool(u.hostname) and not u.username and not u.password and not u.port
    except (ValueError, TypeError):
        return False

def validate(record):
    e = record["doctoral_eligibility"]
    if e["status"] not in {"targeted","eligible"} or not e["note"].strip() or not official_https(e["evidence_url"]) or not official_https(record["url"]):
        raise ValueError("unverified doctoral record")
    if parse_date(e["deadline"]) != parse_date(record["deadline"]) or parse_date(e["checked_on"]) > parse_date(e["deadline"]):
        raise ValueError("edition/date mismatch")
    if e["kind"] not in record["opportunity_types"]:
        raise ValueError("kind mismatch")

def build(data, today, registry=REGISTRY):
    """Return enriched shared data and strict doctoral feed. Do not copy unknown eligibility."""
    full = copy.deepcopy(data)
    if not isinstance(full.get("items"), list):
        raise ValueError("invalid common feed")
    records = full["items"]
    for row in records:
        row.pop("doctoral_eligibility", None)
    matched = []
    skipped = []
    ids = set()
    for entry in registry:
        validate(entry)
        key = entry["id"].upper()
        if key in ids:
            raise ValueError("duplicate registry id")
        ids.add(key)
        e = entry["doctoral_eligibility"]
        # Never publish evidence before the review date or beyond the reviewed deadline.
        if not (parse_date(e["checked_on"]) <= today <= parse_date(entry["deadline"])):
            continue
        same = [r for r in records if str(r.get("id","")).upper() == key]
        if len(same) > 1:
            skipped.append(key)
            continue
        if same:
            row = same[0]
            if row.get("deadline") != entry["deadline"] or row.get("url") != entry["url"] or row.get("call_status") in {"closed","expired","cancelled","canceled","withdrawn"}:
                skipped.append(key)
                continue
            row["doctoral_eligibility"] = copy.deepcopy(e)
            # Preserve the shared catalogue's richer themes and data, but retain the reviewed kind.
            row["opportunity_types"] = list(dict.fromkeys([*row.get("opportunity_types", []), *entry["opportunity_types"]]))
        else:
            # Add the reviewed edition if not yet collected. Avoid duplicate URL/deadline pairs.
            if any(r.get("url") == entry["url"] and r.get("deadline") == entry["deadline"] for r in records):
                skipped.append(key)
                continue
            row = copy.deepcopy(entry)
            records.append(row)
        matched.append(copy.deepcopy(row))
    records.sort(key=lambda x: (x.get("deadline",""), x.get("title","")))
    matched.sort(key=lambda x: (x["deadline"], x["title"]))
    doctoral = {"schema_version": 1, "updated_on": today.isoformat(), "partial": bool(skipped), "review_method": "edition-specific editorial review of official eligibility", "items": matched}
    return full, doctoral, skipped

def main():
    today = dt.datetime.now(ZoneInfo("Europe/Athens")).date()
    common = ROOT / "opportunities.json"
    data = json.loads(common.read_text(encoding="utf-8"))
    full, doctoral, skipped = build(data, today)
    common.write_text(json.dumps(full, ensure_ascii=False, indent=2), encoding="utf-8")
    (ROOT / "doctoral_opportunities.json").write_text(json.dumps(doctoral, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Doctoral opportunities: {len(doctoral['items'])}; mismatched editions excluded: {skipped}")
if __name__ == "__main__":
    main()
