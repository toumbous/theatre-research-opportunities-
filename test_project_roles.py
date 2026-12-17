import datetime as dt
import unittest
from unittest.mock import patch
from project_roles import classify,parse_roles,discover_roles

class ProjectRolesTests(unittest.TestCase):
    def test_expert_call_and_rejection(self):
        self.assertEqual(classify("Πρόσκληση εγγραφής σε μητρώο Εμπειρογνωμόνων για ψηφιακό υλικό")[0],"expert_registry")
        self.assertIsNone(classify("Αποτελέσματα αξιολόγησης πρόσκλησης για μητρώο εμπειρογνωμόνων"))
        self.assertIsNone(classify("Πρόσκληση για προμήθεια εξοπλισμού"))
        self.assertEqual(classify("Πρόσκληση για σύμβαση μίσθωσης έργου ανάπτυξης λογισμικού")[0],"project_contract")
    def test_expired_external_and_review(self):
        raw='''<a href="/new">Πρόσκληση για σύμβαση μίσθωσης έργου ανάπτυξης λογισμικού</a>
        <a href="/old">Πρόσκληση εγγραφής σε μητρώο Εμπειρογνωμόνων deadline 01/01/2025</a>
        <a href="https://other.example/new">Πρόσκληση για σύμβαση μίσθωσης έργου</a>'''.encode()
        found=parse_roles(raw,"Test","https://example.org/",{"example.org"},dt.date(2026,12,17))
        self.assertEqual(len(found),1)
        self.assertEqual(found[0]["status"],"review")
        self.assertEqual(found[0]["pay"],"unverified")
        self.assertIn("Software / IT",found[0]["themes"])
    def test_manual_not_crawled(self):
        with patch("project_roles.SOURCES",[("Archive","https://example.org/","archive")]):
            report=discover_roles(dt.date(2026,12,17),lambda url:self.fail("archive crawled"))
        self.assertEqual(report["sources"][0]["status"],"manual_review")

    def test_expiry_label_not_deadline_word(self):
        self.assertIsNone(classify("[ΛΗΞΗ] Πρόσκληση για ερευνητικό συνεργάτη"))
        self.assertIsNotNone(classify("Πρόσκληση για ερευνητικό συνεργάτη – λήξη υποβολής αιτήσεων 20/01/2027"))
