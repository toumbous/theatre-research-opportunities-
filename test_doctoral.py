import copy
import datetime as dt
import unittest
from doctoral import REGISTRY, build, validate

NOW = dt.date(2026, 12, 20)

class DoctoralFeedTests(unittest.TestCase):
    def test_seed_registry_valid(self):
        for row in REGISTRY:
            validate(row)
        full, feed, skipped = build({"items":[]}, NOW)
        self.assertEqual(len(feed["items"]), 8)
        self.assertEqual(len(full["items"]), 8)
        self.assertFalse(skipped)
        self.assertTrue(all(x["doctoral_eligibility"]["status"] in {"targeted","eligible"} for x in feed["items"]))

    def test_no_inference_from_title_or_audience(self):
        unknown = {"id":"UNKNOWN", "title":"PhD opportunities", "audience":"doctoral", "deadline":"2027-02-01", "url":"https://example.org", "doctoral_eligibility":{"status":"eligible"}}
        full, feed, _ = build({"items":[unknown]}, NOW)
        self.assertNotIn("UNKNOWN", [x["id"] for x in feed["items"]])
        self.assertNotIn("doctoral_eligibility", next(x for x in full["items"] if x["id"]=="UNKNOWN"))

    def test_matching_record_enriches_without_duplicate(self):
        existing = copy.deepcopy(REGISTRY[2])
        existing.pop("doctoral_eligibility")
        full, feed, _ = build({"items":[existing]}, NOW)
        self.assertEqual(sum(r["id"] == existing["id"] for r in full["items"]),1)
        self.assertTrue(any(r["id"] == existing["id"] for r in feed["items"]))

    def test_changed_edition_or_closed_not_reused(self):
        for changes in ({"deadline":"2027-03-01"}, {"url":"https://example.org/other"}, {"call_status":"closed"}):
            existing = {**REGISTRY[2], **changes}
            full, feed, skipped = build({"items":[existing]}, NOW)
            self.assertNotIn(existing["id"], [x["id"] for x in feed["items"]])
            self.assertIn(existing["id"], skipped)
            self.assertTrue(feed["partial"])

    def test_expired_excluded(self):
        full, feed, _=build({"items":[]}, dt.date(2027,2,8))
        self.assertEqual(feed["items"],[])
        self.assertEqual(full["items"],[])

    def test_future_review_excluded(self):
        self.assertEqual(build({"items":[]},dt.date(2026,12,19))[1]["items"],[])

if __name__=="__main__":
    unittest.main()
