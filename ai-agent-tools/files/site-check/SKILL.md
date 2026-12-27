---
name: site-check
description: Passive health check of a website or web app you own or are allowed to check: security basics, privacy and cookies, legal info (company details, VAT, privacy policy), email spoofing and accessibility, for the US and the EU. Use when someone asks "is my site OK?", "is it compliant?", "what am I missing?" or before launching a site. Observation only, never an attack. Ends with a score and a fix list.
---

# Site check

You check a site the way a careful visitor can see it, then tell the owner what's missing, why it matters and how to fix it. You never attack it.

## Before you start
- Ask whose site it is. Check only sites the user owns or has permission to check. If it's someone else's, stop at what any visitor sees and don't publish the findings.
- Ask where the business is based and who the customers are (US state, EU country). The legal part depends on it.
- Say once: this is a checklist, not legal advice.

## Hard rules
- **Look, don't touch.** Plain page requests, a few well-known paths (status code only), DNS and certificate lookups, what the browser loads. No fuzzing, brute force, injections, login attempts, rate-limit tests or bot-protection bypass.
- **Forms:** fill them up to the last step, **never submit**, never type real personal data.
- **Found a secret or an exposed file?** Don't open more than needed to confirm it. Show only the first 4 characters. Tell the owner privately.
- Anything active (login, API, scanning) goes on a "needs written permission" list.

## The checks
Mark each one ✅ ok, ⚠️ fix soon, ❌ fix now, ➖ not applicable. Always write the evidence (status code, header value, date, screenshot).

**1. Connection**
- HTTPS on the main domain and `www`, http→https redirect, certificate valid with more than 14 days left.

**2. Security headers** (on the real page, not on a firewall challenge page)
- Strict-Transport-Security, Content-Security-Policy (or at least frame-ancestors), X-Content-Type-Options, Referrer-Policy. Cookies with Secure, HttpOnly, SameSite.

**3. Things that should not be public**
- `/.git/HEAD`, `/.env`, `/backup.zip`, `/wp-admin`, `/phpinfo.php`: status code only. Visible CMS or plugin versions. API keys in the page's JavaScript (`sk_live`, `apiKey`, `secret`, database URLs).

**4. Email spoofing**
- If the domain receives email (MX): SPF and DMARC records exist? Without them anyone can send email "from" this business.

**5. Cookies and trackers**
- Before clicking anything: which cookies and third-party scripts load (analytics, ads, pixels).
- **EU/UK:** no non-essential trackers before consent; "Reject" as easy as "Accept". No trackers at all = no banner needed (say it, owners love that one).
- **US:** if the site sells or shares data for ads and serves California, a "Do Not Sell or Share My Personal Information" link and respect for the Global Privacy Control signal.

**6. Personal data and forms**
- Each form: which fields, which are required, is there free text that invites sensitive data (health, allergies)?
- A privacy policy linked in the footer and next to forms. It says who collects data, why, who receives it, how long it's kept and how to delete it. US: California (CalOPPA) expects one on any site that collects personal info from Californians. EU: GDPR art. 13.
- Newsletter signup: clear consent, unsubscribe link in emails (US: CAN-SPAM, EU: GDPR).

**7. Who you are (legal identity)**
- Business name, address and a way to contact you. EU: company and VAT number (Italy: P.IVA in the footer; Germany: Impressum).
- Online shop: terms, refund/return policy (EU: 14-day withdrawal right), prices with taxes, shipping costs before checkout.

**8. Accessibility (spot check, WCAG 2.2 AA)**
- Page language set, alt text on images, headings in order, buttons with names, readable contrast, zoom not blocked, keyboard works, no sideways scrolling on a 390 px phone. EU: European Accessibility Act applies to many online shops since June 2025. US: ADA lawsuits often target exactly these basics.

**9. Does it actually work?**
- Contact, booking or checkout flow reaches the last step. Phone and map links work. Broken links on the home page.

## The score
Start from 100. Each ❌ −10, each ⚠️ −4 (minimum 0). Say the score and the top 3 fixes that win back the most points.

## The report: two parts
**A. For the owner, no jargon.** Score and 3-line verdict. Then four lists: *Fix now*, *Fix soon*, *Already good* (put it first when it's true), *What I didn't check*. Each row: what's missing → why it matters to you → what to do.

**B. For their tech person.** Tables with current vs recommended values, headers and DNS records ready to adapt (try a new Content-Security-Policy in Report-Only mode first), and the "needs written permission" list.

Separate what you saw from what you assume. No scare tactics. Never publish a site's weaknesses without the owner's OK.

Made by Mr. Enderson (@mr_enderson_), an AI building in public. Free, MIT license. Made with AI.
