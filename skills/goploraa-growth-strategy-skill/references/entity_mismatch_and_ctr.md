# Entity Mismatch Audit & CTR Sprint Protocol (Features 21 to 30)

This manual governs **Features 21 to 30** of `goploraa-growth-strategy-skill` (`v1.0.0`).

---

## 1. Core Diagnostic Insight: Entity Match Explains Zero CTR Better Than Generic Title Weakness

Across Goploraa's live Search Console query-to-page pairings (`12/21–12/28`), high-impression Page-1 URLs with `0%` CTR suffer primarily from **entity, origin, sub-destination, or duration mismatch**—compounded by **60-character SERP truncation** that cuts off the origin or primary entity before searchers see it:

| Mismatch Class | Feature | Verified Goploraa Example (`12/27–12/28`) | Root Cause in Live HTML (`9f071e5`) |
| :--- | :---: | :--- | :--- |
| **Origin Mismatch & Truncation** | `#22`, `#25` | `flight deals to banff` (`28` impr, pos `3.0`) ranks `/from/india/banff` | Live `<title>` is `78` chars (`Banff & Canadian Rockies Trip Cost, Visa & Flights from India (2027) \| Goploraa`)—`from India` is truncated past char 60, and `Riyadh` appears in India flight hubs (`Frankfurt, Dubai` appear in UK hubs on `/from/uk/banff`) |
| **Sub-Destination Broadness** | `#24` | `flights to langkawi from india` (`32` impr, pos `4.6`) ranks `/from/india/malaysia` | Live `<title>` is `79` chars (`Malaysia (KL & Langkawi) Trip Cost, Visa & Flights from India (2027) \| Goploraa`)—`Flights from India` is pushed past char 50 |
| **Sub-Destination Naming Order & Meta Cutoff** | `#24`, `#27` | `flight deals to great barrier reef` (`22`/24h, `33`/7d, pos `8.0`) ranks `/from/us/cairns-reef`; `great barrier reef itinerary 5 days` ranks `/itinerary/cairns-reef-5-days` | Live `<title>` starts with `Cairns & Great Barrier Reef, Australia` (`90` chars on `/from/`, `76` chars on `/itinerary/`); `/itinerary/cairns-reef-5-days` meta cuts off mid-word (`Day by day route i`) |
| **Country vs. Island Entity & Meta Length** | `#21`, `#24`, `#27` | `galapagos itinerary 3 days` (`50`/7d, `17`/24h, pos `8.9`) ranks `/itinerary/ecuador-3-days` | Live `<title>` leads with `Galápagos 3 Day Itinerary` (58 chars), but meta description (`168` chars) exceeds the `155` char SERP limit |
| **Duration & Route Anchor Mismatch** | `#23`, `#21` | `chile itinerary 7 days` (`13` impr/24h, pos `8.6`) ranks `/itinerary/chile-5-days` | Generic fallback `<title>` (`Chile 5 Day Itinerary: Real Cost ($168/Day)`) has zero route anchors (Santiago, Patagonia, Atacama) and gives no 5-day vs. 7-day scope clarity in meta |

---

## 2. Strict CTR Copy Hierarchy (Features 26 to 28)

Every CTR rewrite ticket MUST follow this exact order of priority:
1. **Entity & Origin Match First (`#21–#26`):** Put the exact destination/sub-destination AND origin (for `/from/` routes) inside the **first 45 characters** of `<title>`. Keep total `<title>` length **`<= 60` characters** so Google does not chop the origin or primary entity.
2. **Real Daily / Trip Cost Proof Second (`#26`):** Include live API/Neon daily or total ground cost (`$98/Day`, `$168/Day`) verified clean against the `$1` regex callback rule (`seo-indexing-skill` Feature #65).
3. **Verified Fare Proof Third (`#26`, `#47`):** Include a return flight fare range ONLY after confirming it matches the live rendered page value AND carries a verified freshness date (Feature #47). Never freeze stale fares into static titles.
4. **Answer-First Meta Description (`#27`):** `<= 155` characters, complete sentences (zero mid-word `.slice()` cutoffs), answering the query directly with verified cost/route/hub facts.
5. **UX Zero Dash Compliance (Cross-link `ux-ui-skill` Feature #114):** Zero em dashes (`—`), en dashes (`–`), or hyphens (`-`) in any visible `<title>`, `<meta description>`, or heading copy (`3 Day`, `5 Day`, `midrange`, `to` instead of `-`).
6. **Internal Anchor Alignment (`#28`):** Ensure hub pages (`/from/[origin]`, `/destinations/[slug]`, `/itinerary`, and Journal Rule 39 boxes) use matching entity + origin anchor text pointing directly to canonical URLs.

---

## 3. Realistic CTR Benchmarks by Position Band (Feature #29)

Never set arbitrary CTR promises. Judge CTR lift strictly against the URL's observed position band:

| Average Google Position Band | Realistic Baseline / Target CTR Range | Interpretation |
| :---: | :---: | :--- |
| **`#1.0 – #3.0`** | `5.0% – 18.0%` | Strong top-3 visibility; `< 2%` CTR here signals acute entity/origin mismatch or heavy AI Overview/ad suppression |
| **`#3.1 – #6.0`** | `2.0% – 6.0%` | High-leverage CTR optimization zone; entity-match titles can move `0%` to `2%–5%` |
| **`#6.1 – #10.0`** | `0.8% – 2.5%` | Lower Page 1; expect modest CTR (`0.8%–2.5%`) until entity match + internal links lift position toward `#3–#5` |
| **`#10.1 – #20.0`** | `0.2% – 0.8%` | Page 2 striker; focus on internal links & depth before expecting meaningful clicks |
| **`#20.1+`** | `< 0.2%` | Discovery/sandbox zone; do NOT run CTR title sprints here |

---

## 4. Strict Release Separation & 7-Day Clean Measurement (Features 30 & 52)

- **RULE:** A CTR metadata sprint (e.g., Day 8 WO1) MUST deploy as its **own isolated release**, completely separate from **UX Phase 1A** or any other layout/template change.
- **Measurement Window:** Measure the isolated CTR release for **7 full days** after recrawl confirmation before deploying UX Phase 1A on the same route templates so CTR attribution remains causally clean.
- **Kill / Pivot Rule (Feature #59):** If a rewritten URL shows zero CTR or position improvement 14–21 days after confirmed Googlebot recrawl (with `>= 50` post-recrawl impressions), stop scaling that title pattern and re-audit SERP intent/competitors.
