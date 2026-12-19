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


### Doctoral opportunities (edition-specific eligibility)

`doctoral.py` enriches the successful common collection and exports `doctoral_opportunities.json` for `doctoral.html` and the PhD TYPO3 site. Only a dated editorial registry entry with explicit doctoral eligibility, an official HTTPS evidence URL, a review date, and an exact edition deadline is admitted. `targeted` means a call or dedicated track directed at doctoral students; `eligible` means the official call explicitly accepts them, subject to all other terms. Unknown eligibility (including calls merely not requiring a doctorate), faculty- or postdoc-only calls and institutional grants are excluded. Entries expire after the reviewed deadline; the browser checks collection age and never falls back to the general feed. A changed URL/deadline or closed status in the common feed fails closed. New editions and new opportunities require editorial review of the official call; the daily job does not reverify eligibility or claim exhaustiveness. No paid services or additional credentials are used.

Run `python -m unittest -v test_doctoral`, then `python doctoral.py` after a successful `collect.py`. The existing Actions workflow deploys both the shared catalogue and the doctoral feed/view. The doctoral page is linked from the Hub navigation and home. The PhD site can consume the same JSON without copying the registry; verify cross-origin access on the actual TYPO3 site.
