# Real-World Live Research Playbook (20-Minute Stop Rule, Language Markets & 8 Engines)

## 1. Two-Step Live Discovery: Travel Policy Search + Live Google Trends Breakout Board (Rule 8)

Never rely on general web search alone. Every run executes BOTH in sequence within the **20-Minute Stop Rule**:
1. **Breaking Travel-Policy & Cost Scan (`search_web`):** Check official visa/ETA deadlines, municipal tourist taxes, FX moves, and airline route changes (**40%** of daily mix).
2. **Live `trends.google.com/trending` Breakout Board (`scripts/fetch_google_trends.py`):** Pull the live Google Trends breakout board across Tier 1, Tier 2, and Tier 3 countries (**60%** of daily mix):
   - Command: `python scripts/fetch_google_trends.py --wave <1|2|3|4> --top 12` (or `--all-priority`).
   - Covers all Google Trends categories (Travel, News, Entertainment, Film, Sports, Health, Weather, Finance, Culture) across **Past 4h, Past 24h, Past 48h, and Past 7d** (via live RSS + optional SerpApi `hours=4|24|48|168` or live browser check on `trends.google.com/trending?geo=<CC>`).
   - Every selected Google Trends breakout MUST carry its exact **`Trend Proof`** (`Geo | Window | Volume | News Source`) into the Approval Summary Table.

**Hard 20-Minute Stop Rule:** Cap discovery at **20 minutes**. If you have not locked a cluster at
minute 20, immediately default to the highest-volume Tier-1 breakout that passes Rule 10 (3-Point
Goploraa Filter).

## 2. Scan by Language Market, Not Only Individual Countries (Rule 8 & Rule 9)

Use [country_tiers.json](./country_tiers.json) and [localization.json](./localization.json) to scan
by **language market**:
- **English Split (Check Separately):** Check `US`, `GB`, `AU`, `NZ`, `CA`, `IE`, `SG`, and `HK`
  individually. An English breakout in the US does NOT automatically trend in the UK, Australia, or
  New Zealand.
- **DACH German (`de`):** A trend in Germany (`DE`) almost always carries into Austria (`AT`),
  German Switzerland (`CH` -> `de-CH`, CHF), and Luxembourg (`LU` -> `de-LU`).
- **Francophone (`fr`):** A trend in France (`FR`) crosses into Belgium (`BE` -> `fr-BE`),
  Luxembourg (`LU` -> `fr-LU`), Switzerland (`CH` -> `fr-CH`), and Canada (`CA` -> `fr-CA`).
- **Dutch Benelux (`nl`):** Check Netherlands (`NL`) and Flemish Belgium (`BE` -> `nl-BE`) together.
- **Italian & Swiss Italian (`it`):** Check Italy (`IT`) and Ticino (`CH` -> `it-CH`) together.
- **Gulf Arabic (`ar`) & Israel (`he`):** Publish English first, localized RTL second within 48h.
- **Nordics (`da, fi, nb-NO, sv, is`):** Publish `en-GB` first; add native version within 48h when
  a breakout is local to that country.
- **Tier 2 (51 markets) & Tier 3 (72 markets, 80%+ coverage):** Scan for high-ROI growth corridors
  (Brazil, Mexico, Poland, Greece, Turkey, Morocco, Oman, India, Vietnam, Tanzania, Kenya, Nigeria).

## 3. Engagement Minimum Sample Rule (Rule 7)

Before adjusting headline formulas or pillar mix using `fetch_journal_performance.py`:
- **Require at least 300 views/sessions AND at least 30 AI citations** on a post before treating its
  average read time, scroll depth, or upvote rate as statistically meaningful.
- Never chase noise on low-traffic posts.

## 4. Turning ONE Major Trend Into a 10-Post Travel Cluster (Rule 9)

Map high-volume breakouts into 1 Pillar + 9 supporting spokes linking back to the Pillar and to
`/destinations/`, `/cost/`, `/compare/`, and `/from/`:
1. Pillar Explainer / Master Guide
2. Safety / Reassurance or Origin-Localized Angle
3. Primary Spotlight Destination Guide
4. Budget / Value Angle
5. Head-to-Head Comparison
6. Practical Logistics / Official Checklist
7. Family / Niche Audience Angle
8. Secondary Location / Road Trip Route
9. Myth-Busting / Scam Warning
10. Evergreen 2027 / Annual Planner

## 5. The 8 Live Real-World Research Engines
1. **Google Trends & Pinterest Trends (`trends.pinterest.com`):** Multi-timeframe & language-market breakouts.
2. **Airline Route Launches & Fare Wars:** Simple Flying, AeroRoutes, carrier press releases.
3. **Currency & Purchasing-Power Moves:** Real-time FX swings (`JPY`, `CHF`, `EUR`, `GBP`, `USD`, `TRY`, `VND`, `MAD`, `MXN`).
4. **Film Tourism ("Set-Jetting"), Culture & Major 2027 Events:** Film trails (respecting Rule 19 private property), national draws, festivals, F1, Eid, cherry blossoms.
5. **Breaking Tourist Taxes, Visitor Caps & Visa/ETA Shifts:** Official portals (GOV.UK, Europa.eu, Venice, Kyoto, Bali, Japan).
6. **Health Alerts, Weather Anomalies & Official Advisories:** UKHSA, FSA, CDC, FCDO, State Dept, NOAA.
7. **Macro Travel Price Reports:** Google Flights, Skyscanner, Kayak, Expedia Unpack, UN Tourism.
8. **Live Traveler Debates (Read-Only):** Travel subreddits and FlyerTalk (never astroturf).

## 6. Mandatory 3-Point Goploraa Filter (Rule 10)
1. **Decision Impact:** Changes *where*, *when*, *how safely*, or *how much* a traveler spends.
2. **Goploraa Tie-In:** Connects directly to 2+ live `::destination[slug]` cards and Goploraa tools.
3. **Trust & Accuracy:** 100% verified against official primary sources plus Rule 19/20 compliance.
