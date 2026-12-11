import datetime as dt
import unittest
from collect import normalise, education_match, classify

class NormaliseTests(unittest.TestCase):
    def setUp(self):
        self.today=dt.date(2026,12,11)
        self.row={"metadata":{"title":["Digital heritage for museums"],"identifier":["HORIZON-TEST-01"],"status":["31094502"],"type":["1"],"deadlineDate":["2027-01-20T17:00:00Z","2026-01-01","2027-02-01"]}}
    def test_open_relevant(self):
        item=normalise(self.row,self.today)
        self.assertEqual(item["deadline"],"2027-01-20")
        self.assertEqual(len(item["deadlines"]),2)
        self.assertTrue(item["url"].endswith("HORIZON-TEST-01"))
    def test_expired(self):
        self.row["metadata"]["deadlineDate"]=["2026-01-01"]
        self.assertIsNone(normalise(self.row,self.today))
    def test_closed(self):
        self.row["metadata"]["status"]=["31094503"]
        self.assertIsNone(normalise(self.row,self.today))
    def test_irrelevant(self):
        self.row["metadata"]["title"]=["Industrial battery technology"]
        self.assertIsNone(normalise(self.row,self.today))
    def test_invalid_identifier(self):
        self.row["metadata"]["identifier"]=["https://example.com"]
        self.assertIsNone(normalise(self.row,self.today))
    def test_description_match(self):
        self.row["metadata"]["title"]=["Innovative research methods"]
        self.row["metadata"]["descriptionByte"]=["<p>New methods for cultural heritage</p>"]
        self.assertEqual(normalise(self.row,self.today)["match_type"],"description")
    def test_general_programme(self):
        self.row["metadata"]["title"]=["Postdoctoral fellowships"]
        self.row["metadata"]["identifier"]=["HORIZON-MSCA-TEST"]
        self.assertEqual(normalise(self.row,self.today)["match_type"],"general")
    def test_cluster2_without_keyword(self):
        self.row["metadata"]["identifier"]=["HORIZON-CL2-2027-01-TEST"]
        self.row["metadata"]["title"]=["Democratic participation"]
        self.assertIsNone(normalise(self.row,self.today))
    def test_unrelated_horizon_still_excluded(self):
        self.row["metadata"]["identifier"]=["HORIZON-CL5-2027-TEST"]
        self.row["metadata"]["title"]=["Industrial battery technology"]
        self.assertIsNone(normalise(self.row,self.today))
    def test_forthcoming_heritage(self):
        self.row["metadata"].update({"identifier":["HORIZON-CL2-2027-01-HERITAGE-05"],"title":["Re-imagining the creative economy"],"status":["31094501"],"startDate":["2027-05-13"]})
        item=normalise(self.row,self.today)
        self.assertEqual(item["call_status"],"forthcoming")
        self.assertEqual(item["opening_date"],"2027-05-13")
        self.assertEqual(item["relevance"],"related")
    def test_direct_performing_arts(self):
        self.row["metadata"]["title"]=["European prize for performing arts"]
        self.assertEqual(normalise(self.row,self.today)["relevance"],"direct")
    def test_journalism_excluded(self):
        self.row["metadata"].update({"identifier":["CREA-CROSS-TEST"],"title":["Journalism Partnerships"],"description":["cultural heritage and performing arts"]})
        self.assertIsNone(normalise(self.row,self.today))
    def test_medical_false_positive(self):
        self.row["metadata"].update({"title":["Clinical rehabilitation and healthcare"],"description":["virtual worlds and performing arts"]})
        self.assertIsNone(normalise(self.row,self.today))
    def test_generic_creative_europe_not_enough(self):
        self.row["metadata"].update({"identifier":["CREA-CULT-TEST"],"title":["Administrative support"]})
        self.assertIsNone(normalise(self.row,self.today))
    def test_digital_theatre_pedagogy(self):
        self.assertTrue(education_match("Digital pedagogy for theatre education"))
        self.assertFalse(education_match("VR hardware and medical education"))
        self.assertIsNone(classify("HORIZON-CL4-2027-04-HUMAN-01","Hardware components for Virtual Worlds","performing arts"))
        self.assertIsNone(classify("HORIZON-NATURE-2027-01-03","Biodiversity","cultural heritage"))
    def test_wrong_type(self):
        self.row["metadata"]["type"]=["2"]
        self.assertIsNone(normalise(self.row,self.today))
if __name__=="__main__":
    unittest.main()
