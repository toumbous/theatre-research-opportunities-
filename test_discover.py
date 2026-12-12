import datetime as dt
import unittest
from discover import parse, relevant, title_deadline, dedup_key, article_deadline, catalogue_candidates, national_scope, NATIONAL_CATALOGUES

class FeedTests(unittest.TestCase):
    def test_only_recent_relevant_local_entries(self):
        data=b"""<rss><channel>
        <item><title>Call for Papers: Theatre</title><description>Deadline: 20/01/2027</description><link>https://iftr.org/call/</link><pubDate>Thu, 10 Dec 2026 10:00:00 GMT</pubDate></item>
        <item><title>Call for Papers: Old</title><link>https://iftr.org/old/</link><pubDate>Thu, 01 Jan 2026 10:00:00 GMT</pubDate></item>
        <item><title>Call for Papers</title><link>https://example.com/call/</link><pubDate>Thu, 10 Dec 2026 10:00:00 GMT</pubDate></item>
        <item><title>Annual report</title><link>https://iftr.org/report/</link><pubDate>Thu, 10 Dec 2026 10:00:00 GMT</pubDate></item>
        </channel></rss>"""
        result=parse(data,"IFTR",{"iftr.org"},dt.date(2026,12,11))
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]["status"],"unverified")
        self.assertNotIn("deadline",result[0])
        self.assertEqual(result[0]["deadline_hint"],"2027-01-20")
    def test_national_catalogue_is_not_active_call(self):
        base="https://kallipos.gr/invitations/"
        raw='<a href="/new.pdf">Νέα πρόσκληση συγγραφής 2027</a><a href="/results">Αποτελέσματα πρόσκλησης 2026</a><a href="https://evil.example/call">Πρόσκληση συγγραφής 2027</a>'.encode()
        found=catalogue_candidates(raw,"Κάλλιπος",base,"individual")
        self.assertEqual(len(found),1)
        self.assertEqual(found[0]["status"],"catalogue_review")
        self.assertNotIn("deadline_hint",found[0])
        self.assertEqual(found[0]["kind"],"publication_support")
    def test_national_catalogue_targeting(self):
        self.assertEqual(len(NATIONAL_CATALOGUES),7)
        self.assertIsNone(national_scope("Υποτροφίες για προπτυχιακούς φοιτητές","ΥΠΑΙΘΑ · Υποτροφίες"))
        self.assertEqual(national_scope("Υποτροφίες για ερευνητές","ΥΠΑΙΘΑ · Υποτροφίες"),"fellowship")
        self.assertEqual(national_scope("Σχεδιασμός επιμορφωτικού προγράμματος","ΥΠΑΙΘΑ · ΤΠΑ"),"review")
        self.assertIsNone(national_scope("Διαγωνισμός προμήθειας ψηφιακού υλικού","ΙΕΠ"))
        self.assertIsNone(national_scope("Αποτελέσματα πρόσκλησης εκπαιδευτικού υλικού","ΙΕΠ"))
    def test_reject_non_feed(self):
        with self.assertRaises(ValueError):
            parse(b"<html/>","IFTR",{"iftr.org"},dt.date(2026,12,11))
    def test_reject_dtd(self):
        with self.assertRaises(ValueError):
            parse(b"<!DOCTYPE rss><rss/>","IFTR",{"iftr.org"},dt.date(2026,12,11))

    def test_greek_cultural_funding(self):
        self.assertTrue(relevant("Προσκλήσεις επιχορηγήσεων πολιτιστικών δράσεων","Υπουργείο Πολιτισμού"))
        self.assertTrue(relevant("Πρόσκληση υποβολής αιτήσεων χρηματοδότησης","ΓΓΕΚ"))
        self.assertFalse(relevant("Προκήρυξη πλήρωσης θέσης ερευνητή","ΓΓΕΚ"))
        self.assertFalse(relevant("Αποτελέσματα προσκλήσεων επιχορηγήσεων","Υπουργείο Πολιτισμού"))

    def test_mobility_and_artistic_calls(self):
        self.assertTrue(relevant("ΠΡΟΚΗΡΥΞΗ ΥΠΟΤΡΟΦΙΩΝ ΚΙΝΗΤΙΚΟΤΗΤΑΣ","ΙΚΥ"))
        self.assertTrue(relevant("Open Call for Artistic Proposals","Φεστιβάλ Αθηνών Επιδαύρου"))
        self.assertTrue(relevant("Πρόσκληση υποβολής προτάσεων","Interreg Ελλάδας"))
        self.assertFalse(relevant("Ανοικτός διαγωνισμός προμήθειας υλικού","Φεστιβάλ Αθηνών Επιδαύρου"))
        self.assertFalse(relevant("Αποτελέσματα υποτροφιών","ΙΚΥ"))

    def test_audited_false_positives(self):
        for title in ("Προκήρυξη θέσης Ερευνητή Φυσικής Χημείας","Προκηρύξεις θέσεων Ερευνητών για το Ελληνικό Ινστιτούτο Παστέρ","Πρόσκληση επιλογής Εμπειρογνωμόνων για αξιολόγηση ερευνητικών προτάσεων","Δημοσίευση αρχείου συχνών ερωτήσεων-απαντήσεων για την Πρόσκληση","3η Τροποποίηση του Καταλόγου Χρηματοδότησης"):
            self.assertFalse(relevant(title,"ΓΓΕΚ"),title)
    def test_expired_explicit_deadline(self):
        self.assertEqual(title_deadline("Παράταση προθεσμίας υποβολής προτάσεων επιχορήγησης έως και τις 07/12/2026"),dt.date(2026,12,7))
    def test_duplicate_elidek_doctoral(self):
        self.assertEqual(dedup_key("6η Προκήρυξη Υποτροφιών ΕΛ.ΙΔ.Ε.Κ. για Υποψήφιους/ες Διδάκτορες"),dedup_key("Νέα Προκήρυξη Υποτροφιών ΕΛ.ΙΔ.Ε.Κ. για Υποψήφιους/ες Διδάκτορες συνολικού προϋπολογισμού 6,9 εκατ. ευρώ"))

    def test_deadline_formats(self):
        for title in ("Παράταση μέχρι 7/12/26","Παράταση έως 07.12.2026","Παράταση έως τις 7 Δεκεμβρίου 2026","Deadline: 7 December 2026"):
            self.assertEqual(title_deadline(title),dt.date(2026,12,7),title)
        self.assertIsNone(title_deadline("Δημοσιεύτηκε 7/12/26"))
        self.assertIsNone(title_deadline("Deadline: 7/12/26; deadline: 9/12/26"))
    def test_feed_fail_closed(self):
        for description in ("Deadline: 7/12/26","No deadline stated","Deadline: 7/12/26; deadline: 20/12/26"):
            xml=f"<rss><channel><item><title>Call for Papers: Theatre</title><link>https://iftr.org/call/</link><pubDate>Thu, 10 Dec 2026 10:00:00 GMT</pubDate><description>{description}</description></item></channel></rss>"
            self.assertEqual(parse(xml.encode(),"IFTR",{"iftr.org"},dt.date(2026,12,12)),[],description)

    def test_official_notice_deadline(self):
        self.assertEqual(title_deadline("Λήξη Υποβολών: Παρασκευή 29 Ιανουαρίου 2027, 13:00"),dt.date(2027,1,29))
        self.assertEqual(article_deadline("<article><p>Λήξη Υποβολών:</p><b>Παρασκευή 29 Ιανουαρίου 2027</b></article>".encode()),dt.date(2027,1,29))
    def test_full_article_required_when_resolver_given(self):
        data=b"<rss><channel><item><title>Call for Papers: Theatre</title><link>https://iftr.org/call/</link><pubDate>Thu, 10 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>"
        self.assertEqual(parse(data,"IFTR",{"iftr.org"},dt.date(2026,12,12),lambda _:None),[])
        result=parse(data,"IFTR",{"iftr.org"},dt.date(2026,12,12),lambda _:dt.date(2027,1,29))
        self.assertEqual(result[0]["deadline_hint"],"2027-01-29")
