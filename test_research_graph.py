import datetime as dt
import unittest
from unittest.mock import patch
from research_graph import parse_page, discover_graph

TODAY=dt.date(2026,12,17)
BASE="https://example.org/networks"
class ResearchGraphTests(unittest.TestCase):
    def test_leads_and_network_candidates(self):
        raw=b'''<a href="/call">Open call for AI education research</a>
        <a href="https://partner.example/">Partner Theatre</a>
        <a href="https://facebook.com/foo">Facebook</a>
        <a href="http://unsafe.example/">Unsafe Theatre</a>
        <a href="https://user:pass@bad.example/">Bad Theatre</a>
        <a href="/old">Open call for research deadline 01/01/2025</a>'''
        leads,candidates=parse_page(raw,"Test",BASE,"network",TODAY)
        self.assertEqual(len(leads),1)
        self.assertEqual(leads[0]["status"],"review")
        self.assertIn("AI / digital",leads[0]["themes"])
        self.assertEqual([x["domain"] for x in candidates],["partner.example"])
        self.assertEqual(candidates[0]["evidence"],BASE)
    def test_opportunity_pages_do_not_discover_domains(self):
        raw=b'<a href="https://partner.example/">Partner Theatre</a>'
        self.assertEqual(parse_page(raw,"Test",BASE,"opportunities",TODAY),( [], [] ))
    def test_candidate_not_fetched_and_failure_reported(self):
        seen=[]
        def reader(url):
            seen.append(url)
            if url.endswith("/fail"): raise ValueError("blocked")
            return b'<a href="https://partner.example/">Partner Theatre</a>',{"example.org"}
        with patch("research_graph.SEEDS",[("Test",BASE,"network"),("Fail","https://example.org/fail","network")]):
            output=discover_graph(TODAY,reader)
        self.assertEqual(seen,[BASE,"https://example.org/fail"])
        self.assertEqual(output["sources"][1]["status"],"unavailable")
        self.assertEqual(len(output["candidates"]),1)

    def test_ai_is_opt_in_and_cannot_modify_records(self):
        from research_graph_ai import ai_ranks
        leads=[{"title":"AI in education","themes":["Education"],"status":"review"}]
        with patch.dict("os.environ",{"RESEARCH_GRAPH_AI":"0"},clear=True):
            self.assertEqual(ai_ranks(leads),( {},"disabled"))
        with patch.dict("os.environ",{"RESEARCH_GRAPH_AI":"1","RESEARCH_OPENAI_API_KEY":"test"},clear=True):
            ranks,status=ai_ranks(leads,lambda payload:{"choices":[{"message":{"content":'{"ranks":[{"id":0,"score":5},{"id":1,"score":4},{"id":0,"score":9}]}'}}]})
            self.assertEqual((ranks,status),({0:5},"ok"))
        self.assertEqual(leads[0]["status"],"review")

    def test_engineering_and_creative_topics(self):
        raw=b'''<a href="/hpc">Open call for HPC cloud and open-source research software</a>
        <a href="/xr">Funding for immersive 3D digital twins</a>'''
        leads,_=parse_page(raw,"Test",BASE,"opportunities",TODAY)
        by_url={x["url"]:x for x in leads}
        self.assertIn("Research infrastructure",by_url["https://example.org/hpc"]["themes"])
        self.assertIn("Open source / open science",by_url["https://example.org/hpc"]["themes"])
        self.assertIn("Creative computing / XR",by_url["https://example.org/xr"]["themes"])
        self.assertEqual(by_url["https://example.org/xr"]["status"],"review")
