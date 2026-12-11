import datetime as dt
import unittest
from networks import parse_page

class NetworksTests(unittest.TestCase):
    def test_select_relevant_active_networks(self):
        html="""<a href="/actions/CA25117/"><span>CA25117</span><span>07/10/2026 – 06/10/2030</span><h3>Virtual worlds and ethics</h3></a>
        <a href="/actions/CA25118/">CA25118 07/10/2026 - 06/10/2030 Battery technology</a>
        <a href="/actions/CA25119/">CA25119 07/10/2021 - 06/10/2025 Theatre</a>
        <a href="https://example.com/actions/CA25120/">CA25120 07/10/2026 - 06/10/2030 Theatre</a>"""
        result,seen=parse_page(html,dt.date(2026,12,11))
        self.assertEqual(seen,3)
        self.assertEqual(list(result),["CA25117"])
        self.assertEqual(result["CA25117"]["end"],"2030-10-06")
    def test_reject_mismatched_codes(self):
        result,seen=parse_page('<a href="/actions/CA25117/">CA25119 07/10/2026 - 06/10/2030 Theatre</a>',dt.date(2026,12,11))
        self.assertEqual(seen,0)
        self.assertFalse(result)
    def test_empty_layout(self):
        self.assertEqual(parse_page("<html>Blocked</html>",dt.date(2026,12,11)),({},0))
