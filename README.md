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
