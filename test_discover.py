import datetime as dt
import unittest
from discover import parse, relevant

class FeedTests(unittest.TestCase):
    def test_only_recent_relevant_local_entries(self):
        data=b"""<rss><channel>
        <item><title>Call for Papers: Theatre</title><link>https://iftr.org/call/</link><pubDate>Thu, 10 Dec 2026 10:00:00 GMT</pubDate></item>
        <item><title>Call for Papers: Old</title><link>https://iftr.org/old/</link><pubDate>Thu, 01 Jan 2026 10:00:00 GMT</pubDate></item>
        <item><title>Call for Papers</title><link>https://example.com/call/</link><pubDate>Thu, 10 Dec 2026 10:00:00 GMT</pubDate></item>
        <item><title>Annual report</title><link>https://iftr.org/report/</link><pubDate>Thu, 10 Dec 2026 10:00:00 GMT</pubDate></item>
        </channel></rss>"""
        result=parse(data,"IFTR",{"iftr.org"},dt.date(2026,12,11))
        self.assertEqual(len(result),1)
        self.assertEqual(result[0]["status"],"unverified")
        self.assertNotIn("deadline",result[0])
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
