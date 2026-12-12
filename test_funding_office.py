import datetime as dt
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import collect
import discover


class FundingOfficeTests(unittest.TestCase):
    source = "ΕΚΠΑ · Γραφείο Προσέλκυσης Χρηματοδοτήσεων"
    url = "https://funding.eadppa.gr/nea/"

    def test_attica_verified_entry_expires_conservatively(self):
        item, = collect.attica_research_calls(dt.date(2026, 12, 12))
        self.assertEqual(item["id"], "ATT130-2027")
        self.assertEqual(item["funding_kind"], "research")
        self.assertEqual(item["deadline"], "2027-01-28")
        self.assertIn("Όχι ατομικό grant", item["applicant_note"])
        self.assertEqual(list(collect.attica_research_calls(dt.date(2027, 1, 28))), [])
        self.assertEqual(list(collect.attica_research_calls(dt.date(2026, 10, 5))), [])

    def test_office_catalogue_only_relevant_review_links(self):
        html = """
        <a href="/call-1/">Πρόσκληση χρηματοδότησης ερευνητικών έργων</a>
        <a href="/event/">Ενημερωτική εκδήλωση για τις προκηρύξεις Horizon</a>
        <a href="/att130/">Πρόσκληση για Συμπράξεις Έρευνας και Καινοτομίας στην Αττική</a>
        <a href="https://www.espa.gr/fake/">Πρόσκληση χρηματοδότησης ερευνητικών έργων</a>
        """
        items = discover.catalogue_candidates(html.encode(), self.source, self.url, "mixed")
        self.assertEqual([x["url"] for x in items], ["https://funding.eadppa.gr/call-1/"])

    def test_office_unavailable_robots_skips_collection(self):
        err = HTTPError(self.url, 404, "not found", {}, None)
        with patch.object(discover, "NATIONAL_CATALOGUES", [(self.source,self.url,"mixed")]), patch.object(discover, "get", side_effect=err) as get:
            result = discover.national_catalogues(dt.date(2026,12,12))
        self.assertEqual(get.call_count, 1)
        self.assertEqual(result["sources"][0]["status"], "unavailable")
        self.assertEqual(result["candidates"], [])
