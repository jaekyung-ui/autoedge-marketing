# AutoEdge Marketing

Static marketing site for AutoEdge — an independent review directory for algorithmic trading bots across stocks, crypto, and prediction markets.

## Stack

- Pure HTML/CSS/JS (no build step)
- Vercel-ready (`vercel.json` configures clean URLs)
- Mobile-first responsive

## Local preview

Just open `index.html` in a browser, or serve the directory:

```sh
python -m http.server 8080
# or
npx serve .
```

## Structure

```
/
├── index.html                  # Landing
├── how-it-works.html           # Methodology overview
├── about.html
├── roadmap.html
├── get-started.html
├── press.html
├── glossary.html
├── 404.html
├── blog/
│   ├── index.html              # Blog index
│   ├── rss.xml                 # RSS 2.0 feed
│   └── *.html                  # 6 blog posts
├── reviews/
│   ├── crypto/index.html
│   ├── stocks/index.html
│   └── prediction-markets/index.html
├── methodology/
│   ├── scoring.html
│   ├── limitations.html
│   └── transparency.html
├── vs-3commas.html
├── vs-cryptohopper.html
├── vs-tradingview.html
├── css/style.css               # Single shared stylesheet
├── js/main.js                  # Scroll reveal + bottom-nav active
├── assets/og-default.svg       # Default OG image
├── sitemap.xml
├── robots.txt
└── vercel.json
```

Total: 23 indexable pages.

## Conventions

See `CLAUDE.md` for full project conventions including:
- Color palette and CSS variables
- Tone and content rules
- SEO requirements per page
- Legal / compliance disclaimers
- Plan C (community-first) strategy rationale

## Deploy

Push to a Vercel-connected branch. `vercel.json` handles clean URLs automatically.

## License

All content and code in this repository is proprietary. Not for redistribution without permission.
