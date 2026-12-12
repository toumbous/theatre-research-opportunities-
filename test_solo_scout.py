import datetime as dt
import unittest
from solo_scout import nlnet_deadline, discover_solo

class SoloScoutTests(unittest.TestCase):
    def test_deadline(self):
        self.assertEqual(nlnet_deadline("with a deadline of January 3 rd 2027 12:00 CET"),dt.date(2027,1,3))
        self.assertIsNone(nlnet_deadline("deadline of January 3rd 2027; deadline of February 4th 2027"))
        self.assertIsNone(nlnet_deadline("January 3rd 2027"))

    def test_discovery(self):
        def read(url):
            if "codesupply" in url: raise OSError("offline")
            if "restack" in url:
                return b"<p>deadline of January 3<sup>rd</sup> 2027</p>",{"nlnet.nl"}
            if "starts.eu" in url:
                return b'<a href="/opportunities/example">Open Call example</a><a href="https://evil.example/x">Open Call external</a>',{"starts.eu"}
            return b"<p>no data</p>",{url.split("/")[2]}
        data=discover_solo(dt.date(2026,12,12),read)
        self.assertEqual(len(data["items"]),1)
        self.assertEqual(data["items"][0]["application"],"individual")
        self.assertEqual(len(data["leads"]),1)
        self.assertTrue(any(x["status"]=="unavailable" for x in data["sources"]))
        self.assertFalse(discover_solo(dt.date(2027,1,4),read)["items"])
        self.assertFalse(discover_solo(dt.date(2027,1,3),read)["items"])

if __name__=="__main__": unittest.main()
