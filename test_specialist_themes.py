import unittest
import json
import re
from pathlib import Path
from specialist_themes import SPECIALIST_THEMES, SPECIALIST_QUERIES, specialist_tags, enrich_specialist
from collect import THEMES, QUERIES, classify

class SpecialistThemesTests(unittest.TestCase):
    def test_title_matches_and_classification(self):
        for label, title in [["Βενετοκρατία, λατινοκρατία & ελληνικός πολιτισμός","Venetian Crete"],["Κρητικό θέατρο & αναγεννησιακή δραματουργία","Cretan Renaissance"],["Θέατρο του Μπαρόκ & πρώιμη νεότερη Ευρώπη","Baroque theatre"],["Νεοελληνικό θέατρο 19ου–20ού αιώνα","19th-century Greek drama"],["Βαλκανικές σπουδές & πολιτισμικές ανταλλαγές","Balkan studies"],["Ιστορικά αρχεία & έκδοση πρωτογενών πηγών","Editing primary sources"],["Μεταπολεμική & σύγχρονη νεοελληνική δραματουργία","Postwar Greek drama"],["Σκηνικά αντικείμενα, αντικειμενοθέατρο & υλικός πολιτισμός","Stage objects"],["Σημειωτική του θεάτρου & της παράστασης","Performance semiotics"],["Συγκριτική δραματολογία","Comparative drama"],["Θέατρο του παραλόγου & ευρωπαϊκός μοντερνισμός","Theatre of the absurd"],["Γαλλόφωνη & ιταλική δραματουργία","Italian dramaturgy"],["Θεατρικός χώρος, εγκλεισμός & χωρικές αναπαραστάσεις","Spatial dramaturgy"],["Θεατρική αγωγή στην πρωτοβάθμια εκπαίδευση","Drama education in primary schools"],["Θέατρο, προσφυγικές σπουδές & αναπαράσταση του ξένου","Refugee theatre"],["Διαπολιτισμικό θέατρο & πολυπολιτισμικότητα","Intercultural theatre"],["Ρατσισμός, ξενοφοβία & παραστατικές τέχνες","Racism and performing arts"],["Κριτικός ρεαλισμός & ερευνητική δραματουργία","Research-based dramaturgy"],["Φιλοσοφία της φιλοξενίας & ετερότητα","Ethics of hospitality"]]:
            with self.subTest(label=label):
                self.assertIn(label, specialist_tags(title))
                self.assertIn(label, THEMES)
                self.assertEqual(classify("TEST-2027", title, "")[0], "related")

    def test_noise(self):
        for title in ("Refugee housing infrastructure", "Primary school mathematics", "Hotel hospitality marketing", "Racism in healthcare", "Stage battery hardware"):
            self.assertEqual(specialist_tags(title), [])

    def test_curated_scope_preserves_existing_tags(self):
        item = {"id":"CERV-2026-CITIZENS-REM-HISTMIGRATION","title":"Migration and multicultural European societies","themes":["existing"],"match_type":"title"}
        enrich_specialist(item)
        self.assertIn("existing", item["themes"])
        self.assertIn("Θέατρο, προσφυγικές σπουδές & αναπαράσταση του ξένου", item["themes"])
        self.assertEqual(item["match_type"],"curated_scope")
        self.assertEqual(enrich_specialist({"id":"UNKNOWN","title":"Generic funding","themes":["old"]})["themes"],["old"])
        before = list(item["themes"])
        enrich_specialist(item)
        self.assertEqual(item["themes"],before)

    def test_frontend_and_queries(self):
        source=Path(__file__).with_name("index.html").read_text(encoding="utf-8")
        themes=json.loads(re.search(r"const interestThemes=(\[.*?\]);",source).group(1))
        groups=json.loads(re.search(r"const interestGroups=(\[.*?\]);",source).group(1))
        grouped=[theme for _,values in groups for theme in values]
        self.assertEqual(len(themes),len(set(themes)))
        self.assertCountEqual(themes,grouped)
        for label in SPECIALIST_THEMES:
            self.assertIn(label,themes)
        self.assertTrue(set(SPECIALIST_QUERIES).issubset(QUERIES))
