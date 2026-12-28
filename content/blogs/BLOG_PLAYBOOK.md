# Timberkala Editorial Playbook — SEO, AEO & GEO Standard

This document is the **binding writing specification** for every Timberkala blog post—whether drafted weekly for human review or auto-drafted by the daily publishing automation. Every post must match the editorial authority, HTML structure, and CSS system established in `content/blogs/01-*.html` through `05-*.html` and `assets/section-blog-post.css`.

---

## 1. Pre-Write Anti-Cannibalization Check (Mandatory)

Before drafting any post:
1. Read `content/blogs/editorial-calendar.json` and check all `published`, `approved`, and `drafted` entries.
2. Verify no existing article already targets the same `primary_keyword`, `slug`, or core question.
3. Identify **2+ previously published Timberkala posts** from `editorial-calendar.json` (where `status == "published"` and `url` is populated) to interlink contextually inside the body.

---

## 2. Required HTML Skeleton (Exact Order)

All body HTML must be wrapped inside `<div class="tk-article-wrapper"> ... </div>` and use the theme's existing CSS classes (`assets/section-blog-post.css`). Do **not** include `<h1>` (Shopify renders the article title as `<h1>`), `<style>`, or `<script>` tags.

### 1) Leading Metadata HTML Comment
Every file must begin with a structured HTML comment so `shopify_blog.py` and `qa_check.py` can parse metadata reliably:

```html
<!--
=============================================================================
ID: 06
Primary Keyword: <exact primary keyword>
Secondary Keywords: <comma-separated secondary keywords>
Intent: <Informational / Comparison / Buying Guide / Seasonal / Vastu / Care>
Slug: <url-handle-matching-calendar>
Meta Title: <max 60 chars, ending with | Timberkala>
Meta Description: <140-160 chars>
Excerpt: <40-60 words direct summary matching direct-answer box>
Tags: <comma-separated Shopify tags, e.g. Reclaimed Teak, Vastu Decor, Wall Art>
=============================================================================
-->
```

### 2) Direct-Answer Box (AEO & Featured Snippet Target)
Immediately inside `<div class="tk-article-wrapper">`:
```html
  <div class="tk-direct-answer-box">
    <div class="tk-direct-answer-box__badge">✦ Direct Answer · <Short Category Label></div>
    <p class="tk-direct-answer-box__text">
      <strong><First sentence directly answering the primary query in clear, factual prose.></strong>
      <1–2 supporting sentences with specific facts, materials, or actionable guidance.>
    </p>
  </div>
```
- **Word count:** strictly **40–60 words** inside `.tk-direct-answer-box__text`.
- **Rule:** Answer the primary query in the very first sentence—no throat-clearing, no fluff.

### 3) Table of Contents
```html
  <div class="tk-article-toc">
    <div class="tk-article-toc__header">
      <span>✦ Inside This <Topic> Guide</span>
    </div>
    <ol>
      <li><a href="#section-anchor-1">...</a></li>
      ...
    </ol>
  </div>
```
- Every `href="#..."` must match a real `<h2 id="...">` anchor in the article.

### 4) Intro + Key Takeaways + 6 to 9 H2 Sections
- Open with 2 concise paragraphs framing the Indian home context (urban apartments, villas, climate, or craft heritage).
- Include a **"Key Takeaways"** bulleted list (`<ul>`) summarizing 4–5 scannable, quotable insights.
- Write **6 to 9 `<h2>` sections** (including the Curated Showcase, FAQs, and Closing Summary), each with a unique kebab-case `id` attribute.
- Phrase `<h2>` headings as **real user questions** where natural (e.g., *"Which Wooden Wall Decor Works Best for Humid Indian Monsoons?"*) to capture People Also Ask (PAA) and voice search queries.
- Include at least one `.tk-artisan-highlight` quote block from `Master Woodcraft Atelier` (craft philosophy or practical workshop observation—never a fabricated external study or fake customer quote).

### 5) Comparison Table or Numbered Process Steps
Every post must include **at least one** structured extraction block:
- A comparison matrix wrapped in `<div class="tk-comparison-table-wrapper"><table class="tk-comparison-table">...</table></div>` (with `<thead>`, `<tbody>`, and optional `.tk-table-badge--winner` / `.tk-table-badge--neutral` badges), **OR**
- A numbered `<ol>` step-by-step craft/installation/styling guide.

### 6) Curated Showcase (2–4 Real Store Links)
Include a `<h2 id="curated-showcase">...</h2>` section containing `<div class="tk-curated-showcase">...</div>` with **2 to 4** `.tk-curated-card` items pointing to **verified real collection or product handles** from `content/blogs/tools/collections.json` (or existing live products):
```html
  <div class="tk-curated-showcase">
    <a href="/collections/<real-handle>" class="tk-curated-card">
      <div class="tk-curated-card__img-wrap">
        <img src="<verified-timberkala-cdn-image>" alt="<descriptive alt text>" class="tk-curated-card__img" loading="lazy" width="300" height="220">
      </div>
      <div class="tk-curated-card__body">
        <span class="tk-curated-card__tag"><Craft Tag></span>
        <h4 class="tk-curated-card__title"><Collection or Piece Name></h4>
        <p class="tk-curated-card__desc"><Concise factual description></p>
        <div class="tk-curated-card__footer">
          <span class="tk-curated-card__price"><Collection Label></span>
          <span class="tk-curated-card__btn">Explore Collection →</span>
        </div>
      </div>
    </a>
  </div>
```
- **Never invent prices or fake product handles.** Use the collection/category label in `.tk-curated-card__price` (e.g., `Wall Accents`, `Glass on Wood`, `Table Decor`) unless a verified price was fetched from Shopify.

### 7) FAQ Section (5–7 Self-Contained Q&As)
```html
  <h2 id="faqs">Frequently Asked Questions</h2>
  <div class="tk-article-faq">
    <div class="tk-article-faq-item">
      <h3 class="tk-article-faq-item__q"><Question phrased as a real search query?></h3>
      <p class="tk-article-faq-item__a">
        <2–4 self-contained sentences that can be quoted verbatim by Google AI Overviews, ChatGPT, Claude, Gemini, and Perplexity without needing prior paragraphs.>
      </p>
    </div>
  </div>
```
- Minimum **5 FAQ items**, target **5–7 items**.

### 8) Closing Summary
End with a brief `<h2 id="closing-summary">...</h2>` (2–3 sentences + clear CTA link to a relevant `/collections/...` page) before closing `<div class="tk-article-wrapper">`.

---

## 3. Length, Metadata & Linking Rules

| Rule | Target | QA Enforcement |
|---|---|---|
| Total body word count | 1,500–2,200 words | 1,400–2,500 words |
| Direct-answer box | 40–60 words | 40–60 words |
| Meta Title | ≤ 60 chars, ends with `\| Timberkala` | ≤ 60 chars, ends with `\| Timberkala` |
| Meta Description | 140–160 chars | 140–160 chars |
| Excerpt (Shopify `summary`) | 40–60 words | 40–60 words |
| H2 sections | 6–9 sections (with `id`) | ≥ 6 sections |
| FAQ items | 5–7 items | ≥ 5 items |
| Internal store links (`/collections/...` or `/products/...`) | ≥ 3 distinct or contextual links | ≥ 3 links pointing to valid handles |
| Internal blog links (`/blogs/...`) | ≥ 2 links to published posts (once 2+ posts are live) | Checked when ≥ 2 published posts exist |
| Author | `Master Woodcraft Atelier` | Fixed in `shopify_blog.py` |

---

## 4. AEO & GEO Optimization Rules

1. **Answer First:** Every H2 section should open with a clear, direct statement in its first sentence before elaborating.
2. **Entity-Rich Language:** Ground every piece in real, verifiable entities:
   - **Wood species:** Reclaimed Teak (*Tectona grandis* / Sagwan), Sheesham (*Dalbergia sissoo*), Albesia wood, Mango wood (*Mangifera indica*), Driftwood roots.
   - **Craft techniques:** Hand-chiseling, molten recycled glass slumping at ~1,000°C–1,150°C, controlled annealing, kiln-drying, natural air-seasoning, organic beeswax and cold-pressed coconut/mineral oil finishing, interlocking aluminum French cleats.
   - **Indian context & geography:** Mumbai, Bengaluru, Delhi NCR, Pune, Chennai, Kochi, Hyderabad; monsoon humidity vs. dry winter heating/AC; Vastu directions (*Ishanya Kona*, *Uttara Dish*, *Purva Dish*, *Vamamukhi* vs. *Dakshinabhimukhi*).
3. **Quotable Single-Fact Sentences:** Write clean declarative sentences (15–25 words) that LLMs can extract cleanly as citations.
4. **Key Takeaways List:** Always include a `Key Takeaways` `<ul>` near the top or before the closing summary.
5. **Temporal Anchoring:** Mention the relevant year (`2026` or `2027` depending on publish date) naturally in buying guides, trend pieces, and seasonal posts.

---

## 5. Quality & Anti-Spam Guardrails (Google Scaled Content Abuse Policy)

- **Zero fabricated data:** Never invent percentages, market-size numbers, survey stats, third-party study citations, fake customer testimonials, or unverified prices.
- **No keyword stuffing:** Include the primary keyword naturally in the Meta Title, Meta Description, Direct Answer box, 1–2 body paragraphs, and 1 H2 where natural. Never repeat awkward exact-match phrases unnaturally.
- **Distinct angle per post:** Every article must deliver genuine practical value rooted in Timberkala's real craft—reclaimed teak root anatomy, molten glass-on-wood fusion, Vastu principles, Indian climate care, or room-specific spatial proportioning.
- **Zero placeholders:** Never leave `TODO`, `TBD`, `lorem`, `[insert ...]`, or broken template tags anywhere in the HTML.

---

## 6. Verified CDN Image Pool (Until Product Images Are Mapped)

Until product-specific CDN URLs are synced, reuse only verified Timberkala Shopify CDN URLs already live in `content/blogs/01`-`05`:
- Wall Accents / Ganesha: `https://cdn.shopify.com/s/files/1/0909/3352/6833/files/DSC08192.webp`
- Teak Wall / Atelier Sculptures: `https://cdn.shopify.com/s/files/1/0909/3352/6833/files/DSC07877.webp`
- Glass on Wood (Valley Vase): `https://cdn.shopify.com/s/files/1/0909/3352/6833/files/1_5.webp`
- Table Decor Centerpieces: `https://cdn.shopify.com/s/files/1/0909/3352/6833/files/DSC07782.webp`
- Mukha Buddha / Spiritual: `https://cdn.shopify.com/s/files/1/0909/3352/6833/files/16_be324254-bc94-4598-8621-b6d8132938c6.webp`
- Animal & Bird Figurines: `https://cdn.shopify.com/s/files/1/0909/3352/6833/files/249.webp`
- Giraffe Sculpture: `https://cdn.shopify.com/s/files/1/0909/3352/6833/files/DSC07705.webp`
- Wooden Wind Chimes / Hangings: `https://cdn.shopify.com/s/files/1/0909/3352/6833/files/1_6.webp`
