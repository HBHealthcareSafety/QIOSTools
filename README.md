# QI-OS™ Tools

The distribution site for worksheets, handouts and interactive tools used in
The QI Operating System™ Course.

**Live site:** https://hbhealthcaresafety.github.io/QIOSTools/

Anyone holding that link can open it. There is no sign-in, and GitHub accounts
are not needed. Attendees get the one link; everything added to the site
appears there.

---

## What is published here, and what is not

Everything in this repository is readable by anyone who finds it. `robots.txt`
keeps the site out of search results, which makes it unlisted rather than
private.

| Publish here | Keep out of here |
|---|---|
| Worksheets and handouts given to attendees | Anything marked Confidential & Proprietary |
| Interactive tools and calculators | Member, Alumni or Prospect material |
| Slides already shared in a session | Pricing, rate cards, account work |
| Public-facing resources | Anything a health system reads under agreement |

Gated curriculum belongs in the membership platform, not here.

---

## Adding a handout — no code, no downloads

1. Open the **`handouts`** folder on GitHub.
2. Click **Add file → Upload files**.
3. Drag the PDF in and click **Commit changes**.

About a minute later it is on the live site. Nothing else is edited.

**The file name becomes the title on the site.** Name files the way they should
read:

```
01 - PREPARE Worksheet.pdf        ->  PREPARE Worksheet
02 - Six Word Goal Canvas.pdf     ->  Six Word Goal Canvas
```

The leading `01 - ` sets the order on the page and is not displayed.
Underscores become spaces, and ` - ` becomes an em dash.

---

## Adding an interactive tool

Either shape works:

```
tools/Huddle Timer.html              a single self-contained file
tools/readmission-calculator/        a folder with index.html inside
```

Copy `templates/tool-template.html` as the starting point. It carries the
palette, the fonts and the IP markings already.

---

## Removing something

Open the file on GitHub, click the **⋯** menu, choose **Delete file**, and
commit. It is gone from the live site about a minute later. Deleting a file
does not erase it from the repository's history, so treat anything ever
published here as published.

---

## How the site builds itself

`.github/workflows/build-hub.yml` runs on every push. It calls
`scripts/build_index.py`, which reads the two content folders, writes
`manifest.json`, and rewrites the card lists on `index.html` between the
`BEGIN:TOOLS` / `END:TOOLS` and `BEGIN:HANDOUTS` / `END:HANDOUTS` marker
comments. Everything outside those markers stays hand-editable.

To rebuild locally before committing:

```bash
python3 scripts/build_index.py
```

---

## Brand standard

`assets/brand.css` holds the whole palette. Use those colours and no others:
teal `#2E5F6B`, rust `#BB4835`, olive `#7C7B31`, tan `#B79B75`, cream
`#FAF7F1`, chartreuse `#B3B034`, white, and `#1A1A1A` for running copy. No
tints, and no opacity below 1. Headings are Montserrat; body copy is Nunito
Sans.

Every page carries the copyright line and the trademark line in its footer.
The site is Public, so no page carries a confidentiality marking.

---

© 2026 Influence Ignited, LLC. All Rights Reserved.

QI Operating System™ and QI-OS™ are trademarks of Influence Ignited, LLC.
