# AutoEdge Marketing Site

A static marketing site for AutoEdge — an independent review and comparison site for algorithmic trading bots across stocks, crypto, and prediction markets.

## Goals (in priority order)

1. **Community / SEO** — Plan C (community-first). Capture audience before the bot marketplace mainstreams.
2. **Trust building** — credibility through transparent methodology and limitations disclosure.
3. **Optionality for monetization** — affiliate-friendly URL structure but no affiliate links shipped yet.

NOT a goal: signup conversion or selling bots. Lead with free value, no gates.

## Audience

Retail algorithmic traders and bot-curious traders:
- English-speaking (global)
- Mix: Stock traders (TradingView/IBKR/Alpaca users), crypto traders (3Commas/Cryptohopper/Pionex users), prediction-market traders (Polymarket/Kalshi users)
- Skeptical of "guaranteed profit" bot marketing
- Want hard data on bot performance, not vibes
- Already comfortable with API keys, automation concepts

**English-only site.** Global audience, no localization.

## Tech Stack

- Pure HTML/CSS/JS (no build step, no framework)
- Future Vercel hosting: https://autoedge-marketing.vercel.app
- Future custom domain: `autoedge.io` (not yet registered)

## Design System

### Colors
- Background: `#08090b` (near-black)
- Card BG: `#15171c`
- Border: `#22252c`
- Text: `#e8eaed`
- Muted text: `#8a8f99`
- Accent violet: `#a78bfa` (brand)
- Warning yellow: `#fbbf24`
- Danger red: `#ef4444`
- Positive emerald: `#10b981`

### Grade colors (bot review tiers)
- S: `#a78bfa` (violet) — top
- A: `#06b6d4` (cyan)
- B: `#10b981` (emerald)
- C: `#f59e0b` (amber)
- D: `#94a3b8` (silver)
- F: `#ef4444` (red) — failed

### Category colors
- Stocks: `#60a5fa` (blue)
- Crypto: `#f59e0b` (amber)
- Prediction Markets: `#10b981` (emerald)

### Typography
- Display/headlines: **Fraunces** (serif, italic for emphasis)
- Body: **Inter** (sans)
- Numbers/code: **JetBrains Mono**

### Tone
- Bloomberg Terminal × Independent Research Lab
- Confident but not hyped
- Honest about limitations (we don't run live trading verification, scores are based on disclosed methodology + community reports)
- No "best ever" / "secret strategy" / marketing language

## Content Conventions

### Don't
- Promise returns or imply guaranteed profits
- Hide methodology — disclose everything
- Use emojis in body copy (sparingly OK in tags)
- Use marketing puffery — every claim must be quantified or qualified

### Do
- Show specific bot names, real features, real pricing
- Use grade letters S/A/B/C/D/F not stars or 1-100 (clearer signal)
- Acknowledge limitations explicitly
- Cite specific examples (bot names, real exchanges, real strategies)

## SEO Requirements

Every page must have:
- Unique `<title>` (50-60 chars, keyword-led)
- Unique `<meta description>` (150-160 chars)
- Open Graph tags (og:title, og:description, og:image, og:url)
- Twitter Card tags
- Canonical URL
- JSON-LD structured data (Article for blog posts, WebApplication for landing)

URL structure:
- `/` — landing
- `/how-it-works`
- `/about`
- `/blog/` — blog index
- `/blog/[slug]` — individual posts
- `/reviews/stocks/` `/reviews/crypto/` `/reviews/prediction-markets/`
- `/methodology/scoring` `/methodology/limitations` `/methodology/transparency`
- `/vs-3commas` `/vs-cryptohopper` `/vs-tradingview`

## Legal / Compliance

- Site is a REVIEW / DIRECTORY tool, NOT a bot supplier or trading platform
- We do NOT execute trades, hold funds, or run bots
- Add disclaimer in footer of every page
- Independent — not affiliated with any reviewed bot
- No financial advice
- No promise of returns

## File Layout

```
/
├── index.html                  # Landing
├── how-it-works.html           # Methodology overview
├── about.html
├── roadmap.html
├── get-started.html            # Onboarding (how to start with a bot)
├── press.html
├── glossary.html
├── 404.html
├── blog/
│   ├── index.html
│   ├── [slug].html
│   └── rss.xml
├── reviews/
│   ├── stocks/index.html
│   ├── crypto/index.html
│   └── prediction-markets/index.html
├── methodology/
│   ├── scoring.html
│   ├── limitations.html
│   └── transparency.html
├── vs-3commas.html
├── vs-cryptohopper.html
├── vs-tradingview.html
├── css/style.css
├── js/main.js
├── assets/                     # Images, OG
├── sitemap.xml
├── robots.txt
└── vercel.json
```

## Out of Scope

- No backend / no database (static only)
- No user accounts
- No bot execution
- No payment processing
- No actual trading functionality
- No live bot performance verification (community-reported + disclosed methodology)

## Plan C rationale

We chose community/content-first (Plan C) over bot marketplace (Plan A/B) because:
1. **Legal risk minimum** — review/comparison content is editorial, not regulated as financial product
2. **Speed to ship** — no API integrations, no escrow, no compliance approvals
3. **Audience capture before commoditization** — when bots mainstream (5-10 year horizon), the trusted directory has the audience
4. **Optionality** — can pivot to affiliate revenue (bot signup referrals) or marketplace later without rebuilding
