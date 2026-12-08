---
name: pre-ship-checklist
description: "Pre-ship compliance checklist for anything Storyloom publishes: privacy, terms, cookies, refunds, consent, data minimisation, analytics, embeds, accessibility, age gates, Google Fonts GDPR exposure, session replay, CAN-SPAM, renewals, DMCA. Checklist only, not legal advice. Use before shipping a site, a page, or a public release."
allowed-tools: Read, Write, Edit, Glob, Grep
---

# Pre-ship checklist

A checklist to run before anything Storyloom publishes to the public web: a site, a
page, a dashboard, a release post. It catches the compliance items that vibe-coded
projects most often ship without. It is a **checklist, not legal advice**, and it does
not make anything compliant by itself. Anything it flags goes to the owner, and to a
lawyer if the owner says so.

Sources: @niki.aroca (2026-11-12, 20 legal/compliance items) and @adilet.fndr
(2026-09-27, legal traps in vibe-coded apps) in
`~/workspace/your_files/instagram-production-techniques.txt`. Dollar figures in the
source reels (for example a "$261k+ liability" claim) are **unverified creator claims**,
not facts, and are not repeated here as numbers. The checklist is the value; the
figures are not.

## How to use it

Run it once per shippable thing, near the end, before the owner ships. For each item,
answer one of: **present**, **missing**, **not applicable (with reason)**. "Not
applicable" without a reason is not an answer. A missing item is reported with its
section below; the owner decides whether to fix it, accept the risk, or get advice.
Never mark an item present on the basis of a template, a placeholder, or a policy page
that does not exist yet. A link to a page that does not exist is a missing item, and
also an `antislop` R-24/R-26 failure (dead link, dead control).

Scope note: Storyloom's main output is video, not a website. Most of these items bite
only when a site, page, or form ships alongside it (a project page, a dashboard, a
newsletter signup, a store). If no site ships, most items are not applicable, and the
checklist says so in one line instead of being skipped silently.

## 1. Policies that must exist (as real pages, not placeholders)

- [ ] **Privacy policy**: what personal data is collected, why, where it goes, how long
      it is kept, and how a person asks for deletion. It must describe what the site
      actually does, not what a template says it does.
- [ ] **Terms of use / terms of service**: what the site is for, what users may and may
      not do, and what happens when terms change.
- [ ] **Cookie policy and consent**: which cookies and local storage exist, what each
      one does, and a consent mechanism that actually blocks non-essential cookies
      until consent is given. A banner that does nothing is worse than no banner.
- [ ] **Refund policy**: if anything is sold, the refund terms, stated before purchase,
      not buried after checkout.
- [ ] **Renewal terms**: if anything renews (subscription, plan), the renewal price,
      renewal date, and how to cancel, stated before purchase. Hidden renewal terms
      are one of the traps in the source reel.

## 2. Consent and data

- [ ] **Form consent**: every form that collects personal data states what the data is
      for and gets consent before submission. No pre-ticked consent boxes.
- [ ] **Data minimisation**: each field collected has a stated purpose. A field with no
      purpose is removed, not kept "in case".
- [ ] **Analytics**: what analytics runs, what it collects, whether it is anonymised,
      and whether it respects opt-out / do-not-track signals. If analytics is
      self-hosted and collects no personal data, say so; "no analytics" must be true,
      not assumed.
- [ ] **Third-party embeds**: every embed (video player, map, font, comment widget,
      payment button) is listed, with what data it sends to its provider. An embed
      is a data transfer; if it is not listed, it is not checked.
- [ ] **Google Fonts GDPR exposure**: loading fonts from Google's servers sends
      visitors' IP addresses to Google. Self-host the fonts (Storyloom already
      self-hosts Inter in `tools/fonts`) or document the exposure and the legal basis
      for it. Do not assume a font link is data-free.
- [ ] **Session-replay risk**: session-replay or heatmap tools record keystrokes,
      clicks, and sometimes form contents. The source reel flags wiretapping risk.
      If any replay tool is installed, it is listed here with what it records and
      whether consent covers it. Default: do not install one.

## 3. Accessibility

- [ ] **Accessibility statement / conformance**: keyboard navigation works, focus is
      visible, and the page is operable without a mouse (`antislop` R-32, R-39).
- [ ] **Alt text**: every informative image has alt text; decorative images have empty
      alt. Every video has captions or a transcript. (Storyloom episodes already
      produce captions; a published episode page must link them.)
- [ ] **Contrast**: text meets WCAG AA (4.5:1 normal, 3:1 large) in every shipped theme
      (`antislop` R-25, R-34).

## 4. Age and audience

- [ ] **Age gate**: if the site collects data from, or is directed at, children, the
      age-gate and parental-consent handling is in place (COPPA in the source reel;
      local law where the audience lives). If the audience is adults only, the site
      says so where data is collected, and no child-directed content or data
      collection is present.

## 5. Communications and content

- [ ] **CAN-SPAM / email rules**: marketing email has a working unsubscribe, a physical
      postal address where required, and an accurate sender and subject. Transactional
      mail is not used as a marketing channel.
- [ ] **DMCA agent**: if the site hosts user-uploaded content, a DMCA agent is
      registered and the takedown contact is published. If there is no user content,
      say so; do not register what is not needed.
- [ ] **Licences and attribution**: every third-party asset on the page (fonts, images,
      video, sound, code) has its licence recorded, with attribution where the licence
      requires it. Storyloom's convention is a licence manifest / `CREDITS.md`
      (`docs/human3d-credits.md` is the existing example). Unattributed CC-BY material
      is a missing item.

## 6. The publish itself

- [ ] **No dead links or dead controls**: every link goes somewhere real; every button
      does something (`antislop` R-24, R-26). Policy pages linked from a footer exist.
- [ ] **No fabricated claims**: no security, compliance, or performance claim without
      evidence (`antislop` R-36). "GDPR compliant" is a claim, not a vibe; do not
      write it unless it has been verified.
- [ ] **No fake numbers**: no statistics without a real source (`antislop` R-17).
- [ ] **Contact that works**: a real contact route (email or form) that reaches a human
      who answers. A contact page that goes nowhere is a missing item.

## Report format

One section per numbered group above. Per item: present / missing / not applicable
(with reason). End with two lists: **missing items** (with the section number) and
**items needing the owner's decision**. Do not write "compliant" or "legally safe"
anywhere in the report. The strongest honest sentence this checklist supports is:
"all items checked, N missing, listed above".

## Non-negotiables

- **Checklist only, explicitly not legal advice.** Nothing here is a legal opinion,
  and nothing here replaces a lawyer. If the owner asks "is this legal?", the answer
  is "this checklist cannot answer that; get advice", not a guess.
- **Dollar figures in the source reels are unverified claims.** Do not cite them,
  do not repeat them to the owner as facts, and do not use them to argue urgency.
- **No policy page is written by copying a template and changing the name.** A policy
  that does not describe what the site actually does is a missing item with extra steps.
- **Free only.** Any compliance tool or service proposed must be free (open source,
  free tier with no payment). Never suggest a paid compliance scanner, lawyer
  marketplace, or cookie-consent service without the owner asking for paid options.
