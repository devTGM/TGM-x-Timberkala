# Timberkala SEO & AI Citation Baseline (2026-12-10) + 30/60-Day Forecast

**Observed on:** `2026-12-10` via a single Chrome browser session in India (`gl=in&hl=en&pws=0` for Google). Because these checks ran in one live browser session, results—especially logged-in AI chats—may reflect session personalisation or account memory.

> [!IMPORTANT]
> **Key Discovery from Live Audit:** Posts `01–05` in `content/blogs/` are **already published and indexed** on `timberkala.com` under `/blogs/blogs/...`, alongside 25+ earlier blog posts (**35 indexed URLs** under `site:timberkala.com/blogs`). As a result, `timberkala.com` already ranks **#1–#8** on 6 of the 15 Google queries checked and is already cited in **Google AI Overviews** (5 queries), **Perplexity** (2/2 checked before login wall), and **Gemini** (2/12).
>
> **Schedule Note:** The 30-day (`2027-01-09`) and 60-day (`2027-02-08`) forecasts below assume **Day 1 = 2026-12-10** (or that new publishing begins promptly once `content/blogs/.env` Shopify credentials are added and `editorial-calendar.json` is approved). Every day of delay in enabling automation shifts the calendar-driven dates by 1 day.

---

## 1. Blocked / Incomplete Checks (Reported Verbatim)

- **Google Search & AI Overview (`/sorry/index` HTTP 429 CAPTCHA):** Triggered when paging to Page 2 on Keyword 15 (`handmade wooden christmas decor india`). Checking stopped immediately without bypassing the CAPTCHA.
  - **Completed:** `site:timberkala.com/blogs` (35 results), Keywords `01–14` (top 30+ organic + AI Overview), Keyword `15` (Page 1 #1–7 + AI Overview), and AI Overview for Prompts `1, 2, 3, 6, 7, 9`.
  - **Blocked:** Keyword `15` (#8–30), Keywords `16–20`, and AI Overview for Prompts `4, 5, 8, 10, 11, 12`.
- **Perplexity (`perplexity.ai`):** Allowed 2 unauthenticated prompts (`1–2`), then hit a sign-up modal on Prompt `3`. Prompts `3–12` are marked `not checked – login wall after 2 free queries`.
- **ChatGPT (`chatgpt.com`, logged in, Temporary Chat):** All 12 prompts completed. **Personalisation caveat:** ChatGPT Temporary Chat still read account Memory (which contains existing Timberkala workspace chats), causing it to surface `TimberKala` from memory in Prompts `2, 5, 6, 7, 10, 11, 12` rather than pure unpersonalised web discovery.
- **Gemini (`gemini.google.com`, logged in, Temporary Chat):** All 12 prompts completed.

---

## 2. Explicit Projection Rules (Rule-Based Forecast, Not Measurements)

The **Day 30 (`2027-01-09`)** and **Day 60 (`2027-02-08`)** columns apply the following mechanical rules to each keyword's observed baseline and planned publish date in [editorial-calendar.json](file:///Users/surya/Desktop/TGM-x-Timberkala/content/blogs/editorial-calendar.json):

1. **No targeting post live before the forecast date:** Keep today's observed position.
2. **Post publishes in the window, today `>30`, niche/long-tail keyword** (audit KD < 20 or calendar long-tail):
   - If the targeted post went live **≥14 days** before Day 30 → Day 30 = `21–50`; Day 60 = `11–30`.
   - If it went live **<14 days** before the forecast date → `indexed / >30` at that checkpoint.
3. **Already ranking `11–30` and receives a targeted post:** Move up **5–10 positions per 30 days**, capped at no better than position **3** by Day 60.
4. **Already Top 10 today:** Fluctuation of at most **±3 positions**.
5. **Broad head terms** (`wooden wall decor`, `wooden home decor items`, `handcrafted wooden wall art`): Unchanged `>30` unless already ranking.
6. **Brand term (`timberkala`):** Keep the current position.
7. **AI citations:**
   - `"not cited"` remains `"not cited"` at Day 30.
   - At Day 60, `"not cited"` becomes `"possible (Perplexity / AI Overview)"` **only** where the matching Google projection is **≤20** or the topic is unique to Timberkala (`molten glass on teak root`, `glass on wood`).
   - Brand-list prompts (`5`, `10`, `11`) stay `"unlikely"` unless Timberkala is already mentioned organically.

---

## 3. Google India Rankings: Observed Today vs. Day 30 & Day 60

| # | Keyword | Target Post (Calendar ID / Publish Date) | Actual Today (`2026-12-10`) | AI Overview Cites TK? | Top 3 Organic Domains | Projected Day 30 (`2027-01-09`) | Projected Day 60 (`2027-02-08`) |
|---:|---|---|---|---|---|---|---|
| 1 | `best direction to hang wooden ganesha as per vastu` | `01` (Already live: `/blogs/blogs/best-direction-to-hang-wooden-ganesha-as-per-vastu`) | **#3** | **Yes** (blog URL) | `svastika.in`, `livspace.com`, `timberkala.com` | **1–6** | **1–6** |
| 2 | `reclaimed teak wood vs sheesham for decor` | `02` (Already live: `/blogs/blogs/reclaimed-teak-wood-vs-sheesham-for-decor-durability-care`) | **#1** | **Yes** (blog URL) | `timberkala.com`, `jaipurwoods.com`, `shop.nilamburfurniture.com` | **1–4** | **1–4** |
| 3 | `benefits of wabi sabi home decor in modern flats` | `03` (Already live: `/blogs/blogs/benefits-of-wabi-sabi-home-decor-in-modern-flats`) | **#1** | **Yes** (blog URL) | `timberkala.com`, `jaipurrugs.com`, `tribuz.in` | **1–4** | **1–4** |
| 4 | `molten glass on teak root wood` | `04` (Already live: `/blogs/blogs/molten-glass-on-teak-root-wood-handcrafted-vases-guide`) | **#3** | **Yes** (blog URL) | `amazon.in`, `bagus.in`, `timberkala.com` | **1–6** | **1–6** |
| 5 | `glass on wood decor bowl vase` | `04` (live) + `40` (`2027-01-18`), `62` (`2027-02-09`) | **#8** (`/collections/glass-on-wood`) | **Yes** (collection URL) | `bagus.in`, `amazon.in`, `pinterest.com` | **5–11** | **5–11** |
| 6 | `how to clean handcrafted wooden sculptures` | `05` (Already live: `/blogs/blogs/how-to-clean-hang-handcrafted-wooden-decor-safely`) | **#3** | No | `lotussculpture.com`, `reddit.com`, `timberkala.com` | **1–6** | **1–6** |
| 7 | `how to hang heavy wooden wall art safely` | `44` (`2027-01-22`; secondary on `05`) | **>30** | No | `woodburncorner.com`, `studiosarai.com.au`, `giant-sculptures.com` | **>30** *(post `44` not live yet)* | **21–50** *(17 days post-publish)* |
| 8 | `wooden ganesha wall hanging` | None dedicated *(supported by `01`, `14`, `45`)* | **>30** | No | `amazon.in`, `woodencarvings.in`, `flipkart.com` | **>30** | **>30** |
| 9 | `wooden wall decor` | None *(broad head term)* | **>30** | No | `decorbytheway.com`, `amazon.in`, `prettyhomesindia.com` | **>30** | **>30** |
| 10 | `wooden home decor items` | None *(broad head term)* | **>30** | No | `yellowverandah.in`, `woodsala.com`, `pinterest.com` | **>30** | **>30** |
| 11 | `handcrafted wooden wall art` | None *(broad head term)* | **>30** | No | `trovecraftindia.com`, `decorbytheway.com`, `woodencarvings.in` | **>30** | **>30** |
| 12 | `wooden animal sculptures decor` | `23` (`2027-01-01`) | **#22** (`/collections/animal-figurines-1`) | No | `yellowverandah.in`, `amazon.in`, `freedomtree.in` | **17–22** *(post `23` only 8 days old)* | **7–17** *(38 days post-publish)* |
| 13 | `wooden bird figurines for home decor` | `33` (`2027-01-11`) | **>30** *(#37 `/collections/bird-houses`)* | **Yes** (3 product cards) | `amazon.in`, `yellowverandah.in`, `bagus.in` | **>30** *(post `33` not live yet)* | **11–30** *(28 days post-publish)* |
| 14 | `unique wooden gifts for housewarming` | `09` (`2026-12-18`), `49` (`2027-01-27`) | **>30** | No | `amazon.in`, `noir.design`, `pinterest.com` | **21–50** *(22 days post-publish)* | **11–30** *(52 days post-publish)* |
| 15 | `handmade wooden christmas decor india` | `06` (`2026-12-15`) | **Not in #1–7** *(#8–30 blocked by CAPTCHA)* | No | `amazon.in`, `woodwaley.in`, `peopleofprints.com` | **21–50** *(if `>30` today)* | **11–30** *(seasonal demand drops post-Dec)* |
| 16 | `best vastu direction for wooden buddha statue` | `10` (`2026-12-19`) | **Blocked (CAPTCHA)** | Blocked | Blocked | *If `>30` today:* **21–50** *(21d post-publish)* | *If `>30` today:* **11–30** |
| 17 | `japandi wooden decor india` | `13` (`2026-12-22`) | **Blocked (CAPTCHA)** | Blocked | Blocked | *If `>30` today:* **21–50** *(18d post-publish)* | *If `>30` today:* **11–30** |
| 18 | `wooden wind chimes vastu direction` | `19` (`2026-12-28`) | **Blocked (CAPTCHA)** | Blocked | Blocked | *If `>30` today:* **indexed / >30** *(12d post-publish)* | *If `>30` today:* **11–30** *(42d post-publish)* |
| 19 | `glass on wood vase india` | `04` (live) + `40` (`2027-01-18`) | **Blocked (CAPTCHA)** | Blocked | Blocked | **Keep baseline** *(post `40` not live yet)* | *If `>30`:* **21–50**; *if 11–30:* **+5–10** |
| 20 | `timberkala` | None *(brand term)* | **Blocked (CAPTCHA)** | Blocked | Blocked | **Keep baseline** | **Keep baseline** |

---

## 4. AI Citations: Observed Today vs. Day 30 & Day 60

| # | Prompt | Engine | Today (`2026-12-10` — Mentioned / Cited) | Projected Day 30 (`2027-01-09`) | Projected Day 60 (`2027-02-08`) |
|---:|---|---|---|---|---|
| 1 | `Best direction to hang a wooden Ganesha as per Vastu?` | Google AI Overview | **Yes / Yes** (`/blogs/blogs/best-direction-to-hang-wooden-ganesha-as-per-vastu`) | Cited (maintain) | Cited (maintain) |
| 1 | `Best direction to hang a wooden Ganesha as per Vastu?` | Perplexity | No in prose / **Yes** (`/pages/faq`, #1 pill) | Cited (maintain) | Cited (maintain) |
| 1 | `Best direction to hang a wooden Ganesha as per Vastu?` | ChatGPT | No / **No** | Not cited | Not cited *(Google already #3; ChatGPT cites directory/brand cards)* |
| 1 | `Best direction to hang a wooden Ganesha as per Vastu?` | Gemini | No / **No** | Not cited | Not cited |
| 2 | `Is reclaimed teak or sheesham better for home decor in India?` | Google AI Overview | **Yes / Yes** (`.../reclaimed-teak-wood-vs-sheesham-for-decor-durability-care`) | Cited (maintain) | Cited (maintain) |
| 2 | `Is reclaimed teak or sheesham better for home decor in India?` | Perplexity | No in prose / **Yes** (`.../reclaimed-teak-wood-vs-sheesham-for-decor-durability-care`, #1 pill) | Cited (maintain) | Cited (maintain) |
| 2 | `Is reclaimed teak or sheesham better for home decor in India?` | ChatGPT | Yes *(account Memory)* / **No** | Not cited *(unpersonalised)* | Not cited |
| 2 | `Is reclaimed teak or sheesham better for home decor in India?` | Gemini | No / **No** | Not cited | Not cited |
| 3 | `What is molten glass on teak root wood decor?` | Google AI Overview | **Yes / Yes** (`.../molten-glass-on-teak-root-wood-handcrafted-vases-guide`) | Cited (maintain) | Cited (maintain) |
| 3 | `What is molten glass on teak root wood decor?` | Perplexity | *Not checked (login wall)* | Not cited *(unverified)* | **Possible (Perplexity)** *(unique niche + Google #3)* |
| 3 | `What is molten glass on teak root wood decor?` | ChatGPT | No / **No** | Not cited | Not cited *(or possible via web search)* |
| 3 | `What is molten glass on teak root wood decor?` | Gemini | No / **No** | Not cited | Not cited |
| 4 | `Where can I buy glass on wood vases in India?` | Google AI Overview | *Blocked (CAPTCHA)* *(related Kw 5 AIO cited `/collections/glass-on-wood`)* | **Possible (AI Overview)** | **Possible (AI Overview)** *(unique niche + Google #8)* |
| 4 | `Where can I buy glass on wood vases in India?` | Perplexity | *Not checked (login wall)* | Not cited *(unverified)* | **Possible (Perplexity)** *(unique niche + Google #8)* |
| 4 | `Where can I buy glass on wood vases in India?` | ChatGPT | No / **No** | Not cited | Not cited |
| 4 | `Where can I buy glass on wood vases in India?` | Gemini | **Yes / Yes** (`/products/timber-kalas-flower-vase-flower-glass-roots-for-decor`) | Cited (maintain) | Cited (maintain) |
| 5 | `Best handcrafted wooden home decor brands in India` | Google AI Overview | *Blocked (CAPTCHA)* | Unlikely | **Unlikely** *(brand-list prompt)* |
| 5 | `Best handcrafted wooden home decor brands in India` | Perplexity | *Not checked (login wall)* | Unlikely | **Unlikely** *(brand-list prompt)* |
| 5 | `Best handcrafted wooden home decor brands in India` | ChatGPT | Yes *(#1, account Memory)* / **Yes** (`timberkala.com`) | Memory-assisted only | **Unlikely** unpersonalised *(unless off-site PR/listicles)* |
| 5 | `Best handcrafted wooden home decor brands in India` | Gemini | No / **No** | Unlikely | **Unlikely** *(brand-list prompt)* |
| 6 | `How do I clean handcrafted wooden sculptures?` | Google AI Overview | No / **No** | Not cited | **Possible (AI Overview)** *(Google already #3)* |
| 6 | `How do I clean handcrafted wooden sculptures?` | Perplexity | *Not checked (login wall)* | Not cited *(unverified)* | **Possible (Perplexity)** *(Google already #3)* |
| 6 | `How do I clean handcrafted wooden sculptures?` | ChatGPT | Yes *(account Memory)* / **No** | Not cited | Not cited |
| 6 | `How do I clean handcrafted wooden sculptures?` | Gemini | No / **No** | Not cited | Not cited |
| 7 | `How to hang heavy wooden wall art safely?` | Google AI Overview | No / **No** | Not cited | Not cited *(Google projected 21–50 at Day 60)* |
| 7 | `How to hang heavy wooden wall art safely?` | Perplexity | *Not checked (login wall)* | Not cited | Not cited |
| 7 | `How to hang heavy wooden wall art safely?` | ChatGPT | Yes *(account Memory)* / **No** | Not cited | Not cited |
| 7 | `How to hang heavy wooden wall art safely?` | Gemini | No / **No** | Not cited | Not cited |
| 8 | `Best wooden housewarming gifts in India` | Google AI Overview | *Blocked (CAPTCHA)* *(related Kw 14 AIO: No)* | Not cited | **Possible (AI Overview)** *(if Google hits ≤20 by Day 60)* |
| 8 | `Best wooden housewarming gifts in India` | Perplexity | *Not checked (login wall)* | Not cited | **Possible (Perplexity)** *(if Google hits ≤20 by Day 60)* |
| 8 | `Best wooden housewarming gifts in India` | ChatGPT | No / **No** | Not cited | Not cited |
| 8 | `Best wooden housewarming gifts in India` | Gemini | No / **No** | Not cited | Not cited |
| 9 | `Benefits of wabi-sabi decor in Indian apartments` | Google AI Overview | **Yes / Yes** (`.../benefits-of-wabi-sabi-home-decor-in-modern-flats`) | Cited (maintain) | Cited (maintain) |
| 9 | `Benefits of wabi-sabi decor in Indian apartments` | Perplexity | *Not checked (login wall)* | Not cited *(unverified)* | **Possible (Perplexity)** *(Google already #1)* |
| 9 | `Benefits of wabi-sabi decor in Indian apartments` | ChatGPT | No / **No** | Not cited | Not cited |
| 9 | `Benefits of wabi-sabi decor in Indian apartments` | Gemini | No / **No** | Not cited | Not cited |
| 10 | `Best places to buy wooden wall decor online in India` | Google AI Overview | *Blocked (CAPTCHA)* | Unlikely | **Unlikely** *(brand-list prompt)* |
| 10 | `Best places to buy wooden wall decor online in India` | Perplexity | *Not checked (login wall)* | Unlikely | **Unlikely** *(brand-list prompt)* |
| 10 | `Best places to buy wooden wall decor online in India` | ChatGPT | Yes *(#1, account Memory)* / **Yes** (`timberkala.com`) | Memory-assisted only | **Unlikely** unpersonalised |
| 10 | `Best places to buy wooden wall decor online in India` | Gemini | No / **No** | Unlikely | **Unlikely** *(brand-list prompt)* |
| 11 | `Sustainable reclaimed wood decor brands India` | Google AI Overview | *Blocked (CAPTCHA)* | Unlikely | **Unlikely** *(brand-list prompt)* |
| 11 | `Sustainable reclaimed wood decor brands India` | Perplexity | *Not checked (login wall)* | Unlikely | **Unlikely** *(brand-list prompt)* |
| 11 | `Sustainable reclaimed wood decor brands India` | ChatGPT | Yes *(account Memory)* / **No** | Unlikely | **Unlikely** *(brand-list prompt)* |
| 11 | `Sustainable reclaimed wood decor brands India` | Gemini | No / **No** | Unlikely | **Unlikely** *(brand-list prompt)* |
| 12 | `What is Timberkala?` | Google AI Overview | *Blocked (CAPTCHA)* | Likely cited | Likely cited |
| 12 | `What is Timberkala?` | Perplexity | *Not checked (login wall)* | Likely cited | Likely cited |
| 12 | `What is Timberkala?` | ChatGPT | **Yes / Yes** (`timberkala.com`) | Cited (maintain) | Cited (maintain) |
| 12 | `What is Timberkala?` | Gemini | **Yes / Yes** (`/pages/about-us`, `/pages/b2b-enquire`) | Cited (maintain) | Cited (maintain) |

---

## 5. What Changes This Forecast Most

1. **Google Search Console Indexing:** Submitting your Shopify blog sitemap and requesting indexing on newly published posts determines whether articles hit Google within 2–5 days or sit unindexed for weeks.
2. **Off-Site Backlinks & Brand Mentions:** Blog posts alone already won `#1–#3` on low-competition informational queries (Keywords `1–4, 6`), but broad head terms (`9–11`) and `"Best brands in India"` AI lists (`Prompts 5, 10, 11`) require external PR, editorial roundups (e.g., LBB, Architectural Digest India, Homegrown), and backlinks.
3. **30-Day Re-Audit:** Re-run this exact browser check on **2027-01-09** and **2027-02-08** (starting with the 5 CAPTCHA-blocked keywords `16–20` and a logged-in Perplexity session) to compare actual movement against these rule-based projections.
