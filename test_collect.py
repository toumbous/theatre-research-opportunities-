import datetime as dt
import unittest
from collect import normalise, education_match, classify, editorial_calls, performance_calls, classics_calls, drama_education_calls, visual_calls, philosophy_calls, history_calls, text_research_calls, technology_calls, theatre_history_calls, dance_calls, production_calls, reviewed_funding, funding_enrich, external_funding, remaining_calls, extend_scope, REMAINING_THEMES, collect_queries, MAX_QUERY_WORKERS, opportunity_types, additional_technology_calls, technical_match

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
    def test_applied_theatre_themes(self):
        self.row["metadata"]["title"]=["Community theatre and migration"]
        item=normalise(self.row,self.today)
        self.assertIn("Εφαρμοσμένο & κοινοτικό θέατρο",item["themes"])
    def test_targeted_jean_monnet(self):
        self.assertEqual(classify("ERASMUS-JMO-2027-HEI-TCH-RSCH-MODULE","Jean Monnet Modules","")[0],"general")
        self.assertIsNone(classify("ERASMUS-JMO-2027-OTHER","Unrelated Jean Monnet call",""))
    def test_targeted_cerv(self):
        self.row["metadata"].update({"identifier":["CERV-2026-CITIZENS-REM-HISTMIGRATION"],"title":["Migration and multicultural societies"]})
        item=normalise(self.row,self.today)
        self.assertEqual(item["programme"],"CERV")
        self.assertIn("Θέατρο της διασποράς & μετανάστευση",item["themes"])
    def test_editorial_calls_expire(self):
        entries=list(editorial_calls(dt.date(2026,12,12)))
        self.assertEqual(len(entries),4)
        self.assertNotIn("PRINCETON-SEEGER-2027",{x["id"] for x in editorial_calls(dt.date(2027,1,6))})
        self.assertEqual(list(editorial_calls(dt.date(2027,2,25))),[])
    def test_performance_themes(self):
        for title,tag in [("Stanislavski and actor training","Υποκριτική & σκηνοθεσία"),("Ancient drama in contemporary performance","Performance Studies & αρχαίο δράμα"),("Practice-as-research in performing arts","Καλλιτεχνική πρακτική ως έρευνα"),("Theatre and social inclusion","Θέατρο & κοινωνική συμπερίληψη")]:
            self.row["metadata"]["title"]=[title]
            self.assertIn(tag,normalise(self.row,self.today)["themes"])
        self.assertIsNone(classify("HORIZON-TEST-02","Mental health and clinical rehabilitation",""))
    def test_performance_calls_expire(self):
        calls={x["id"]:x for x in performance_calls(dt.date(2026,12,12))}
        self.assertEqual(len(calls),5)
        self.assertEqual(calls["ATR-CFP-2027"]["category"],"Call for Papers")
        self.assertEqual(len(calls["CME-MOBILITY-2026-27"]["deadlines"]),4)
        later={x["id"]:x for x in performance_calls(dt.date(2027,2,1))}
        self.assertNotIn("IRIS-2027",later)
        self.assertEqual(later["CME-MOBILITY-2026-27"]["deadline"],"2027-02-28")
        self.assertEqual(later["ATR-CFP-2027"]["deadline"],"2027-04-26")
        self.assertEqual(list(performance_calls(dt.date(2027,5,1))),[])
    def test_classical_research_themes(self):
        for title,tag in [("Aristophanes and classical reception","Αρχαίο δράμα & κλασική πρόσληψη"),("Theatre translation and dramaturgy","Θεατρική μετάφραση & δραματουργία"),("Theatre history and criticism","Θεατρική ιστορία & κριτική"),("Digital archives for theatre","Ψηφιακά αρχεία & τεκμηρίωση")]:
            self.row["metadata"]["title"]=[title]
            self.assertIn(tag,normalise(self.row,self.today)["themes"])
    def test_classics_calls_expire(self):
        calls={x["id"]:x for x in classics_calls(dt.date(2026,12,12))}
        self.assertEqual(len(calls),3)
        self.assertEqual(calls["GREEKDRAMAFEST-2027"]["category"],"Καλλιτεχνική παραγωγή")
        self.assertEqual(calls["CLASSICS-DISCARD-CFP-2027"]["category"],"Call for Papers")
        self.assertNotIn("DARIAH-TRAINING-2027",{x["id"] for x in classics_calls(dt.date(2027,1,12))})
        self.assertEqual(list(classics_calls(dt.date(2027,1,17))),[])
    def test_drama_education_themes(self):
        for title,tag in [("Creative writing and playwriting","Θεατρική & δημιουργική γραφή"),("Drama-based language learning","Θέατρο & γλωσσική εκπαίδευση"),("Drama in education","Θεατρική παιδαγωγική & επιμόρφωση εκπαιδευτικών"),("Theatre for young audiences","Θέατρο για παιδιά & νέους")]:
            self.row["metadata"]["title"]=[title]
            self.assertIn(tag,normalise(self.row,self.today)["themes"])
        self.assertIsNone(classify("HORIZON-TEST-02","Generic foreign language learning",""))
    def test_drama_education_calls_expire(self):
        calls={x["id"]:x for x in drama_education_calls(dt.date(2026,12,12))}
        self.assertEqual(len(calls),5)
        self.assertEqual(calls["ERASMUS-EDU-2027-PEX-TEACH-ACA"]["relevance"],"general")
        self.assertNotIn("DAMU-EMBODIED-2027",{x["id"] for x in drama_education_calls(dt.date(2026,12,31))})
        self.assertEqual(list(drama_education_calls(dt.date(2027,3,10))),[])
    def test_visual_theatre_themes(self):
        for title,tag in [("Scenography and costume design","Σκηνογραφία & ενδυματολογία"),("Theatre architecture","Θεατρική αρχιτεκτονική & χώρος"),("Visual arts of the theatre","Θέατρο & εικαστικές τέχνες"),("Theatre and politics","Θέατρο, πολιτική & θέαμα"),("Museum education","Μουσειολογία & επιμέλεια εκθέσεων")]:
            self.row["metadata"]["title"]=[title]
            self.assertIn(tag,normalise(self.row,self.today)["themes"])
        self.assertIsNone(classify("HORIZON-TEST-02","Generic cloud architecture",""))
    def test_visual_calls_expire(self):
        calls={x["id"]:x for x in visual_calls(dt.date(2026,12,12))}
        self.assertEqual(len(calls),4)
        self.assertEqual(calls["HOUGHTON-THEATRE-2027"]["category"],"Υποτροφία")
        self.assertNotIn("HOUGHTON-THEATRE-2027",{x["id"] for x in visual_calls(dt.date(2027,1,16))})
        self.assertEqual(list(visual_calls(dt.date(2027,2,8))),[])
    def test_philosophy_themes(self):
        for title,tag in [("Performance philosophy","Φιλοσοφία & θεωρία του θεάτρου"),("Deleuze and theatre","Σύγχρονη φιλοσοφία & αισθητική"),("Contemporary dramaturgy","Σύγχρονη δραματουργία & τραγικό"),("Ecodramaturgy and performance","Οικοφιλοσοφία & οικοκριτική των τεχνών"),("Posthumanism and performing arts","Μεταανθρωπισμός, ζωικότητα & ετερότητα")]:
            self.row["metadata"]["title"]=[title]
            self.assertIn(tag,normalise(self.row,self.today)["themes"])
        self.assertIsNone(classify("HORIZON-TEST-02","Multispecies livestock surveillance",""))
    def test_philosophy_calls_expire(self):
        calls={x["id"]:x for x in philosophy_calls(dt.date(2026,12,12))}
        self.assertEqual(len(calls),5)
        self.assertTrue(all(x["category"]=="Call for Papers" for x in calls.values()))
        self.assertNotIn("ARTS-THEATRE-VRAI-2027",{x["id"] for x in philosophy_calls(dt.date(2027,1,6))})
        self.assertEqual(list(philosophy_calls(dt.date(2027,3,1))),[])
    def test_historical_research_themes(self):
        for title,tag in [("Book history and print culture","Ιστορία βιβλίου & εκδόσεων"),("Intellectual history","Ιστορία ιδεών & διανόησης"),("Modern European history","Νεότερη ευρωπαϊκή & ελληνική ιστορία"),("History of colonialism","Αποικιοκρατία & μεταποικιακή ιστορία"),("History of political ideologies","Ιστορία πολιτικών ιδεολογιών"),("Greek Revolution and philhellenism","Ελληνική Επανάσταση & φιλελληνισμός")]:
            self.row["metadata"]["title"]=[title]
            self.assertIn(tag,normalise(self.row,self.today)["themes"])
        self.assertIsNone(classify("HORIZON-TEST-02","Modern battery manufacturing",""))
    def test_history_calls_expire(self):
        calls={x["id"]:x for x in history_calls(dt.date(2026,12,12))}
        self.assertEqual(len(calls),4)
        self.assertEqual(calls["NIAS-KB-2027"]["call_status"],"forthcoming")
        later={x["id"]:x for x in history_calls(dt.date(2027,1,15))}
        self.assertEqual(later["NIAS-KB-2027"]["call_status"],"open")
        self.assertNotIn("UTRECHT-HOK-2027",later)
        self.assertEqual(list(history_calls(dt.date(2027,3,16))),[])
        self.assertIn("Ιστορία βιβλίου & εκδόσεων",{x["id"]:x for x in visual_calls(dt.date(2026,12,12))}["HOUGHTON-THEATRE-2027"]["themes"])
    def test_text_research_themes(self):
        for title,tag in [("Corpus linguistics for humanities","Υπολογιστική ανάλυση κειμένων & σωμάτων κειμένων"),("NLP for historical literature","Γλωσσική τεχνολογία & NLP στις ανθρωπιστικές επιστήμες"),("Computational literary studies","Ψηφιακές λογοτεχνικές σπουδές"),("Translation studies","Μεταφρασεολογία & τεχνολογία μετάφρασης"),("Comparative literature","Συγκριτική λογοτεχνία & σημειωτική"),("Humanities research infrastructure","Ψηφιακές ερευνητικές υποδομές ανθρωπιστικών επιστημών")]:
            self.row["metadata"]["title"]=[title]
            self.assertIn(tag,normalise(self.row,self.today)["themes"])
        self.assertIsNone(classify("HORIZON-TEST-02","NLP for industrial logistics",""))
    def test_text_research_calls_expire(self):
        calls={x["id"]:x for x in text_research_calls(dt.date(2026,12,12))}
        self.assertEqual(len(calls),6)
        self.assertTrue(all(x["category"]=="Call for Papers" for x in calls.values()))
        self.assertNotIn("SIGHUM-2027",{x["id"] for x in text_research_calls(dt.date(2026,12,16))})
        self.assertEqual(list(text_research_calls(dt.date(2027,2,2))),[])
    def test_technology_calls(self):
        calls={x["id"]:x for x in technology_calls(dt.date(2026,12,12))}
        self.assertEqual(len(calls),7)
        self.assertTrue(calls["HPSF-2027"]["technical_only"])
        self.assertFalse(calls["EVA-LONDON-2027"]["technical_only"])
        self.assertNotIn("ASHPC-2027",{x["id"] for x in technology_calls(dt.date(2026,12,21))})
        self.assertEqual(list(technology_calls(dt.date(2027,2,5))),[])
        self.assertIsNone(classify("HORIZON-TEST-02","Generic HPC hardware",""))
        self.row["metadata"]["title"]=["Research software engineering for humanities"]
        self.assertIn("Research Software Engineering",normalise(self.row,self.today)["themes"])
        self.assertIsNone(classify("HORIZON-TEST-02","AI agents for industrial logistics",""))
    def test_theatre_history_themes(self):
        for title,tag in [("History of acting","Ιστορία υποκριτικής & βιογραφίες ηθοποιών"),("History of theatre companies","Ιστορία θεατρικών θιάσων & ρεπερτορίου"),("Theatre historiography","Συγκριτική θεατρική ιστορία & πολιτισμική μεταφορά")]:
            self.row["metadata"]["title"]=[title]
            self.assertIn(tag,normalise(self.row,self.today)["themes"])
        self.assertIsNone(classify("HORIZON-TEST-02","Company histories in logistics",""))
    def test_theatre_history_calls_expire(self):
        calls={x["id"]:x for x in theatre_history_calls(dt.date(2026,12,12))}
        self.assertEqual(len(calls),3)
        self.assertNotIn("THS-MIGRATION-2028",{x["id"] for x in theatre_history_calls(dt.date(2027,1,6))})
        self.assertEqual(list(theatre_history_calls(dt.date(2027,2,1))),[])
        self.assertIn("Ιστορία υποκριτικής & βιογραφίες ηθοποιών",{x["id"]:x for x in visual_calls(dt.date(2026,12,12))}["HOUGHTON-THEATRE-2027"]["themes"])
    def test_dance_themes(self):
        for title,tag in [("Dance history","Ιστορία & θεωρία του χορού"),("Contemporary choreography","Σύγχρονος χορός & χορογραφία"),("Dance archives","Χορευτικά αρχεία & μνήμη"),("Dance and power","Χορός, σώμα & πολιτική"),("Dance pedagogy","Παιδαγωγική του χορού"),("Dance curation","Επιμέλεια χορού & φεστιβάλ")]:
            self.row["metadata"]["title"]=[title]
            self.assertIn(tag,normalise(self.row,self.today)["themes"])
        self.assertIsNone(classify("HORIZON-TEST-02","Generic industrial robotics",""))
    def test_dance_calls_dates(self):
        calls={x["id"]:x for x in dance_calls(dt.date(2026,12,12))}
        self.assertEqual(len(calls),5)
        self.assertEqual(calls["BALLET-RUSSES-2027"]["call_status"],"forthcoming")
        later={x["id"]:x for x in dance_calls(dt.date(2027,3,1))}
        self.assertEqual(later["BALLET-RUSSES-2027"]["call_status"],"open")
        self.assertNotIn("SMI-ICTMD-DANCE-2027",later)
        self.assertEqual(list(dance_calls(dt.date(2027,5,18))),[])
    def test_production_themes(self):
        for title,tag in [("History of theatre directing","Ιστορία σκηνοθεσίας & σκηνική πράξη"),("Theatrical production","Θεατρική παραγωγή & οικονομία παραστατικών τεχνών"),("Cultural policy","Πολιτιστική πολιτική & θεατρικοί θεσμοί")]:
            self.row["metadata"]["title"]=[title]
            self.assertIn(tag,normalise(self.row,self.today)["themes"])
        self.assertIsNone(classify("HORIZON-TEST-02","Industrial production management",""))
    def test_production_call_dates(self):
        calls={x["id"]:x for x in production_calls(dt.date(2026,12,12))}
        self.assertEqual(len(calls),3)
        self.assertEqual(calls["JAMU-COMMUNITY-2027"]["category"],"Καλλιτεχνική κινητικότητα")
        self.assertNotIn("HM-ATHENS-ARTS-2027",{x["id"] for x in production_calls(dt.date(2026,12,16))})
        self.assertEqual(list(production_calls(dt.date(2027,1,18))),[])
    def test_reviewed_funding_coverage(self):
        calls={x["id"]:x for x in reviewed_funding(dt.date(2026,12,12))}
        self.assertEqual(len(calls),10)
        self.assertEqual(calls["HORIZON-CL2-2027-01-HERITAGE-02"]["funding_kind"],"project")
        self.assertEqual(calls["ERC-2027-COG"]["call_status"],"open")
        self.assertEqual(calls["HORIZON-CL2-2027-01-HERITAGE-08"]["call_status"],"forthcoming")
        first=calls["HORIZON-CL2-2027-02-HERITAGE-09-TWO-STAGE"]
        self.assertEqual(first["deadlines"],["2027-05-04"])
        self.assertEqual(first["second_stage"],"2027-09-30")
        self.assertNotIn(first["id"],{x["id"] for x in reviewed_funding(dt.date(2027,5,5))})
        for tag in ["Αρχαίο δράμα & κλασική πρόσληψη","Φιλοσοφία & θεωρία του θεάτρου","Ιστορία βιβλίου & εκδόσεων","Ψηφιακές λογοτεχνικές σπουδές","Θεατρική παραγωγή & οικονομία παραστατικών τεχνών","Ιστορία & θεωρία του χορού","Ψηφιακή θεατρική εκπαίδευση","Θέατρο & κοινωνική συμπερίληψη","Σκηνογραφία & ενδυματολογία","Ιστορία υποκριτικής & βιογραφίες ηθοποιών","Ψηφιακά αρχεία & τεκμηρίωση","Θέατρο της διασποράς & μετανάστευση","AI agents & τεχνητή νοημοσύνη στην έρευνα"]:
            self.assertTrue(any(x["funding_kind"]=="research" and tag in x["themes"] for x in calls.values()),tag)
    def test_external_research_funding(self):
        calls={x["id"]:x for x in external_funding(dt.date(2026,12,12))}
        self.assertEqual(calls["FRITZ-THYSSEN-PROJECTS-2027"]["funding_kind"],"research")
        self.assertEqual(funding_enrich(calls["COLUMBIA-SNF-PHI-2027"])["funding_kind"],"project")
        self.assertEqual(list(external_funding(dt.date(2027,2,2))),[])
    def test_remaining_themes(self):
        for title,tag in [["Renaissance theatre","Μεσαιωνικό & αναγεννησιακό θέατρο"],["Shakespeare studies","Σαιξπηρικές σπουδές & διασκευές"],["Gender and theatre","Φύλο, ετερότητα & αναπαράσταση στο θέατρο"],["European dramaturgy","Παγκόσμια & ευρωπαϊκή δραματολογία"],["Documentary theatre","Θέατρο-ντοκουμέντο & μαρτυρία"],["Theatre and cinema","Θέατρο, κινηματογράφος & διαμεσικότητα"],["Digital scenography","Σκηνογραφία νέων μέσων & site-specific performance"],["Cultural management","Στρατηγική διοίκηση & καινοτομία πολιτισμού"],["Ancient Greek philosophy","Αρχαία φιλοσοφία & ψυχολογία του δράματος"],["Modern Greek literature","Νεοελληνική λογοτεχνία & διδακτική"],["Theatrical revue","Επιθεώρηση, κωμωδία & δημοφιλή θεάματα"],["Mediterranean studies","Μεσογειακές σπουδές & πολιτισμικές ανταλλαγές"]]:
            self.row["metadata"]["title"]=[title]
            self.assertIn(tag,normalise(self.row,self.today)["themes"])
        self.assertIsNone(classify("HORIZON-TEST-02","Industrial management systems",""))

    def test_remaining_calls_and_scope(self):
        calls={x["id"]:x for x in remaining_calls(dt.date(2026,12,12))}
        self.assertEqual(len(calls),7)
        self.assertEqual(calls["MSA-FACULTY-2027"]["funding_kind"],"research")
        self.assertEqual(calls["BSA-SMALL-2027"]["funding_kind"],"project")
        self.assertEqual(list(remaining_calls(dt.date(2027,4,1))),[])
        grants=[extend_scope(x) for x in reviewed_funding(dt.date(2026,12,12))]
        for tag in REMAINING_THEMES:
            self.assertTrue(any(x.get("funding_kind")=="research" and tag in x["themes"] for x in grants),tag)

    def test_parallel_collection_preserves_order_and_partial_results(self):
        import copy
        calls=[]
        def fake_search(term,page):
            calls.append((term,page))
            if term=="failed" and page==2: raise OSError("test failure")
            row=copy.deepcopy(self.row)
            row["metadata"]["identifier"]=["HORIZON-TEST-"+("FAIL" if term=="failed" else "SAME")]
            row["metadata"]["title"]=["Digital heritage for museums "+term]
            return ([row]*50,150) if term in ("capped","failed") else ([row],1)
        terms=["first","failed","capped","last","first"]
        records,failures,successful,capped=collect_queries(terms,self.today,fake_search)
        self.assertEqual(failures,["failed"])
        self.assertEqual(successful,3)
        self.assertEqual(capped,[])
        self.assertIn("HORIZON-TEST-FAIL",records)
        self.assertTrue(records["HORIZON-TEST-SAME"]["title"].endswith("last"))
        self.assertEqual(calls.count(("first",1)),1)
        self.assertEqual({page for term,page in calls if term=="capped"},{1,2,3})
    def test_six_queries_run_concurrently(self):
        import copy
        import threading
        self.assertEqual(MAX_QUERY_WORKERS, 6)
        barrier=threading.Barrier(MAX_QUERY_WORKERS, timeout=5)
        def fake_search(term,page):
            barrier.wait()
            row=copy.deepcopy(self.row)
            row["metadata"]["identifier"]=["HORIZON-TEST-"+term]
            return [row],1
        terms=[str(i) for i in range(6)]
        records,failures,successful,capped=collect_queries(terms,self.today,fake_search)
        self.assertEqual(successful,6)
        self.assertEqual(len(records),6)
        self.assertFalse(failures)
        self.assertFalse(capped)

    def test_shared_rate_limit_wait_releases_lock(self):
        import collect
        from unittest.mock import patch
        # A concurrent 429 extends the deadline while a worker is waiting.
        ticks=iter([10.0,12.0,15.0])
        sleeps=[]
        def fake_sleep(delay):
            self.assertTrue(collect._request_lock.acquire(blocking=False))
            try:
                sleeps.append(delay)
                collect._next_request=15.0
            finally:
                collect._request_lock.release()
        with patch.object(collect,"_next_request",12.0), patch.object(collect,"_rate_stop",False), patch.object(collect.time,"monotonic",side_effect=lambda:next(ticks)), patch.object(collect.time,"sleep",side_effect=fake_sleep):
            collect.wait_for_request()
            self.assertEqual(sleeps,[2.0,3.0])
            self.assertEqual(collect._next_request,15.0+collect.REQUEST_INTERVAL)

    def test_parallel_collection_reports_page_cap(self):
        def fake_search(term,page):
            return [self.row]*50,200
        records,failures,successful,capped=collect_queries(["large"],self.today,fake_search)
        self.assertEqual(successful,1)
        self.assertEqual(capped,["large"])
        self.assertFalse(failures)
    def test_opportunity_types_distinguish_research_conference_publication(self):
        self.assertEqual(opportunity_types({"id":"HORIZON-TEST","category":"Χρηματοδότηση","funding_kind":"research"}),["research"])
        self.assertEqual(opportunity_types({"id":"HORIZON-TEST","category":"Χρηματοδότηση"}),["unclassified"])
        self.assertEqual(opportunity_types({"id":"BSA-SMALL-2027","category":"Χρηματοδότηση","funding_kind":"project"}),["project"])
        self.assertEqual(opportunity_types({"id":"ATR-CFP-2027","category":"Call for Papers"}),["publication"])
        self.assertEqual(opportunity_types({"id":"LAMDA-COMPARATIVE-2027","category":"Call for Papers"}),["conference"])
        self.assertEqual(opportunity_types({"id":"CCLS-2027","category":"Call for Papers"}),["conference","publication"])
        self.assertEqual(opportunity_types({"id":"NEW-UNKNOWN","category":"Call for Papers"}),["cfp_review"])

    def test_all_existing_editorial_cfps_have_a_type(self):
        today=dt.date(2026,12,12)
        items=[x for fn in (editorial_calls,performance_calls,classics_calls,drama_education_calls,visual_calls,philosophy_calls,history_calls,text_research_calls,technology_calls,theatre_history_calls,dance_calls,production_calls,external_funding,remaining_calls) for x in fn(today)]
        for x in items:
            if x["category"]=="Call for Papers":
                self.assertNotEqual(opportunity_types(x),["cfp_review"],x["id"])

    def test_technical_calls_are_opt_in_and_expire(self):
        items=list(additional_technology_calls(dt.date(2026,12,12)))
        self.assertEqual(len(items),4)
        self.assertTrue(all(x["technical_only"] for x in items))
        self.assertEqual(opportunity_types(next(x for x in items if x["id"]=="MMVE-2027")),["conference"])
        self.assertEqual(list(additional_technology_calls(dt.date(2027,4,7))),[])
    def test_technical_scope_is_selective(self):
        self.assertTrue(technical_match("HORIZON-INFRA-TEST","European Open Science Cloud"))
        self.assertFalse(technical_match("HORIZON-CL4-TEST","Industrial battery technology"))
        self.assertFalse(technical_match("HORIZON-CL4-TEST","HPC for clinical patients"))
        self.assertFalse(technical_match("HORIZON-CL5-TEST","Research software engineering"))
    def test_technical_registry_result(self):
        self.row["metadata"]["identifier"]=["HORIZON-INFRA-TEST"]
        self.row["metadata"]["title"]=["European Open Science Cloud"]
        item=normalise(self.row,self.today)
        self.assertTrue(item["technical_only"])
        self.assertIn("Research Software Engineering",item["themes"])
    def test_wrong_type(self):
        self.row["metadata"]["type"]=["2"]
        self.assertIsNone(normalise(self.row,self.today))
if __name__=="__main__":
    unittest.main()
