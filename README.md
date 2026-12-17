# Research Opportunities Hub
Independent pilot in a dedicated public repository. No paid services, private credentials, VPS or external AI.

1. Run python collect.py using Python 3.11+ and internet access; inspect results and compare with official portal. The API request format and metadata assumptions are not live tested yet; do not publish until a successful run and manual sample check. Only open type-1 grant topics with a future deadline and title relevance are included. Bounded query coverage is explicitly reported; no guarantee of completeness or eligibility.
2. Run python -m http.server 8000, open localhost:8000. Check cards and filters.
3. For automation, enable GitHub Pages with GitHub Actions source, and run the Research opportunities workflow manually. Verify logs and published page before embedding.
4. Use the independent page in a CMS iframe only with institutional approval. IFTR, EADH, ELIDEK, COST and EURAXESS are direct links only; automated integration is not implemented. Verify terms before enabling other collectors.
5. Keep standard public GitHub-hosted runners and GitHub Pages free limits; configure zero spending limit where available. Never enable paid services.

## Version 0.2
EU relevance now includes descriptions and selected horizontal programmes. RSS endpoints for IFTR, EADH and ELIDEK are experimental: the collector respects robots.txt, fetches only feeds, and reports unavailable endpoints. Confirm publisher terms before institutional use. Recent call titles and links are shown separately, never asserted open. Other sources remain direct links. No paid services. Run `python -m unittest -v` and `python discover.py` locally or use Actions.

## Additional discovery sources
Experimental syndication feeds now include the culture ministry portal, GSRI, IKY, Interreg Greece, Athens Epidaurus Festival and contemporary culture ministry. Their availability and publisher terms need confirmation. Direct official directory links cover Fulbright, Erasmus staff mobility, iMOTION, Leventis educational grants, NEON and the other programmes; directory links do not imply active calls. COST uses bounded catalogue discovery, not an exhaustive membership or application database.

## Independent R&D scout

The personal view includes an optional individual-project filter shared across all disciplines. Additional candidates and source leads are matched against the browser's selected interests, using the existing local preferences. The filter only includes explicit individual-application evidence (including the existing Columbia public humanities opportunity), not inferred individual eligibility. No separate technology menu or privileged user account is used. The existing collect.py pipeline collects six official source pages, using bounded requests, robots checks, same-host links and explicit NLnet deadlines. Only the two NLnet programmes with documented individual application routes become dated solo candidates; other sources are review leads, not verified open calls. Same-day deadlines are conservatively omitted because no time-zone cutoff is parsed. The existing general catalogue remains unchanged; no personal data or paid service is required. Check publisher terms, grant eligibility, project scope and applicable employment/financial rules before applying. Run `python -m unittest -v test_solo_scout` and inspect the generated `opportunities.json` before merging/deployment. Network extraction is experimental and may miss changed or dynamic pages.

### Personal degree eligibility filter
The optional `Χωρίς απαίτηση διδακτορικού` checkbox applies only to the personal view and is saved locally in the browser, off by default. It excludes unreviewed calls and only admits specific call editions whose official terms have been manually reviewed, with evidence links and review date. The filter does not guarantee other eligibility requirements. A changed deadline/edition needs fresh review; new calls are not automatically certified. The public catalogue and other users' defaults are unchanged.


### TYPO3 integration (responsive iframe)
Use the approved HTML content element on the department website. The embedded version removes its own heading only when framed; the standalone page retains the heading. The technology interests remain in the shared thematic selector rather than a separate home shortcut.

~~~html
<style>
.research-hub-frame{display:block;width:100%;height:85vh;min-height:600px;border:0;background:#fff}
.research-hub-external{text-align:right;margin:0 0 12px;font-size:14px}
.research-hub-external a{color:#702c3c;font-weight:600}
</style>
<div class="research-hub-external">
  <a href="https://toumbous.github.io/theatre-research-opportunities-/" target="_blank" rel="noopener noreferrer">Άνοιγμα σε πλήρη οθόνη ↗</a>
</div>
<iframe id="research-hub-frame" class="research-hub-frame"
  src="https://toumbous.github.io/theatre-research-opportunities-/embed.html"
  title="Ερευνητικές και Ακαδημαϊκές Ευκαιρίες"
  loading="lazy" referrerpolicy="no-referrer"
  sandbox="allow-scripts allow-same-origin allow-forms allow-popups allow-popups-to-escape-sandbox">
</iframe>
<script>
(function(){
  const frame=document.getElementById('research-hub-frame');
  const origin=new URL(frame.src).origin;
  function requestHeight(){
    frame.contentWindow.postMessage({type:'theatre-research-hub:measure'},origin);
  }
  window.addEventListener('message',function(event){
    if(event.origin!==origin||event.source!==frame.contentWindow)return;
    const data=event.data;
    if(data?.type==='theatre-research-hub:ready'){requestHeight();return;}
    if(data?.type!=='theatre-research-hub:resize'||!Number.isFinite(data.height)||data.height<1||data.height>100000)return;
    frame.style.minHeight='0';
    frame.style.height=Math.ceil(data.height)+'px';
  });
  frame.addEventListener('load',requestHeight);
  requestHeight();
})();
</script>
~~~

The resize handshake is limited to the exact department origins https://www.theatre.uoa.gr and https://theatre.uoa.gr. The host checks both sender origin and frame identity. Only content height is communicated. If the CMS strips scripts or blocks cross-origin framing, the static-height iframe (or standalone link) is the fallback; request the appropriate institutional approval/configuration. Test on the actual CMS page, particularly on mobile. No server/API credentials are required.

### Funding support office and SSH resources
The public EADPPA funding office news page is an additional bounded national-catalogue source. It is checked only if robots.txt can be retrieved and permits access, with same-host HTTPS requests and the existing delay/size limits. Only relevant link titles and URLs are recorded as review leads (not verified open calls); no full article text is republished. The source remains a direct link if unavailable. ATT130 is an independently verified editorial research record using the official OPSKE URL, omitted conservatively on the deadline day. Its news listing is suppressed from the EADPPA review results. The SSH 2026–2027 online guide and update page are direct reference links, not an automated SSH ingestion pipeline. No new service, key or paid dependency is needed.


## Research Intelligence — institutional network discovery

The daily `discover.py` run includes `research_graph.py` and writes the new
`research_graph` field into `discovery.json`. The Research Networks tab
displays the monitored sources, public opportunity leads, and candidate
organizations with their evidence page. The 11 initial pages include EWC,
Learn INN, ASSITEJ/ITYARN, Small Size, Artika, La Baracca, The Right Time,
Leonteios and NKUA Theology. IEP remains in the national catalogue.

- Only approved public seed pages are fetched, with robots.txt, timeouts,
  response size limits and a per-source result cap.
- New domains linked from network directories are candidates, not verified
  partners. Review the evidence and add the official announcement/directory
  URL to SEEDS before crawling it. This is a deliberately bounded expansion.
- Leads are not included in confirmed grants or individual eligibility
  counts. Title-level deadline hints and scores require source verification.
- Optional AI ranking is disabled by default. To enable it locally, set
  `RESEARCH_GRAPH_AI=1` and `RESEARCH_OPENAI_API_KEY` in the environment.
  The daily Actions workflow uses a repository variable of the same name
  and a repository secret `RESEARCH_OPENAI_API_KEY` if configured.
  It sends at most 20 public titles and their topic labels in one API call
  per run, with a deterministic fallback. API usage may incur charges.
  The model cannot approve sources, change URLs, or infer eligibility.
- Run `python -m unittest test_research_graph -v` for fixture-based tests.
  Live site accessibility varies; failed sources are shown explicitly.


### Project-role scout
`project_roles.py` collects candidate expert-register, scientific collaborator
and project-contract notices from current IEP, CTI, GRNET and NKUA ELKE
catalogues. The historical IEP register, EKT registry and COSMOTE careers
are manual-review links (not automated calls). Results appear in the personal
opportunities tab via discovery.json. This tab and JSON are public, not a
private account or private dataset. No pay, eligibility, or open status is
inferred. Known expired title dates and award/results notices are excluded.
Source availability and detailed terms must be checked. Tests:
`python -m unittest test_project_roles -v`.


### Historical research-report discovery (December 2026)

The expanded institutional source registry is seeded from public project
consortia, rather than personal relationships. Source evidence:
- NKUA Theatre Studies study guide archive: https://www.theatre.uoa.gr/spoydes/odigos_spoydon/
- 2025–2026 guide, printed p. 174 (2024–2025 activities): IEP, Gender Drama-ID,
  WAAE and the Children's University of Attica.
- 2024–2025 guide, printed p. 180 (2023–2024 activities): DigiArts, LYRIQAS,
  Gender Drama-ID, DUB-IN.
- 2023–2024 guide, printed p. 180 (2022–2023 activities): the same consortium
  projects (not four additional awards).
- 2021–2022 guide, printed p. 202 (2020–2021 activities): ACTitude,
  STEP UP-DC, IEP skills labs, LabMAT interactive documentary (ELIDEK).
- STEP UP-DC consortium: https://www.stepup-dc.eu/partners/
- DigiArts consortium: https://www.happinessacademy.eu/projects/digital-arts-dialogue
- DUB-IN consortium: https://www.epr.eu/project/dub-in-the-transformative-power-of-my-voice/
- Gender Drama-ID: https://www.cedeum.org/en/projekti/rodna-drama-id/
- ACTitude: https://actitude-project.eu/about/
- Creative Europe cooperation projects: https://creative-europe.culture.gr/creative-europe/ypo-programma-politismos/diasynoriaki-synergasia/
- Historical reports establish institutional leads, not current open
  opportunities or personal pay. Foreign careers sites marked manual in the
  project-role scout may still be inspected by the graph as bounded HTML
  catalogues. Dynamic listings and robots restrictions can limit coverage.

### Digital cultural heritage and research infrastructure expansion

Official source provenance (reviewed December 17, 2026):
- Digital culture grants: https://portal.culture.gov.gr/epichorigiseis/psifiakos-politismos/ (2027 round closed December 7, 2026; institutional eligibility).
- NKUA Georgousopoulos archive: https://ancientdramalab.theatre.uoa.gr/ereyna/psifiopoiisi_kai_tekmiriosi_archeioy_kosta_georgoysopoyloy_1971_2024
- Thymele: https://thymele-project.uop.gr/ (HFRI-funded consortium).
- APOLLONIS: https://apollonis-infrastructure.gr/the-infrastructure/the-team/
- CLARIN and DARIAH funding and Athena/ILSP contracts are official discovery sources, not verified open or individually eligible awards.
- Jean Monnet modules: https://erasmus-plus.ec.europa.eu/programme-guide/part-b/jean-monnet-actions/higher-education-projects (2027 deadline February 3; HEI applicant).
- Erasmus+ project search and downloadable lists are bounded HTML network seeds; dataset ingestion and organization-level historical statistics are not implemented.


### International creative research and project roles

Added 11 institutional seed pages and five project-role catalogue entries:
University of Florida CAME (partnerships, research, Maker in Residence and
partners), Digital Worlds Institute, Hellenic American Project, FORTH IMS
and ICS, ELIAMEP, CNRS employment, and IKY scholarship announcements.
CAME's partnership page is an institutional contact route, not a funded call.
Historical residency pages and research directories are discovery evidence,
not verified open or paid opportunities. FORTH ICS and CNRS are manual-review
directories in the project-role scout: their listing formats require dedicated
parsing before reliable automated role extraction. The generic graph still
performs bounded link discovery when permitted by robots.txt. No personal
profiles are collected. Live crawler coverage, deadlines and eligibility
remain subject to verification.


### Broad engineering and Europeana discovery

The scope is no longer limited to theatre: the registry now includes Europeana
and the Cultural Heritage Data Space, Archives Portal Europe, Time Machine,
ECHOES, EIT Culture & Creativity, NLnet/NGI, STARTS, Ars Electronica, EMAP,
Epic MegaGrants, EuroHPC, EGI, EOSC, GÉANT, CERN, Fraunhofer, Demokritos and
EU digital/education funding catalogues. New thematic tags distinguish
research infrastructure, open-source/open-science and creative computing/XR.

The solo scout includes additional creative and open-source catalogues as
review-only leads; it does not infer individual eligibility, amount or
deadline. The EGI/EuroHPC access schemes may provide compute resources
rather than cash, conference calls are not grants, and institutional calls
must not be treated as personal income. The CERN/Fraunhofer and National
Theatre application directories are manual-review entries in project roles;
generic graph scanning is bounded and may miss dynamic listings.
Europeana's old PRO community page redirects to the current Network
Association and Data Space; the registry uses the current URLs.
Historical, future and dynamic listings require verification, and the graph
does not automatically crawl candidate domains or claim current availability.
ECHOES January 2027 and POLARIS January–March 2027 were announced future
rounds, not confirmed open calls on 2026-12-17.
