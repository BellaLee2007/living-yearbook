[![Living Yearbook. One year. A different book for everyone.](docs/front-en.jpg)](https://raw.githubusercontent.com/BellaLee2007/living-yearbook/main/docs/living-yearbook-examples.zip)

# Living Yearbook

**[Download four interactive books ↗](https://raw.githubusercontent.com/BellaLee2007/living-yearbook/main/docs/living-yearbook-examples.zip)** · [中文说明](README.zh-CN.md) · [Install the skill](#install-the-skill) · [Zijing College showcase](https://zijing-yearbook-2026-pages.pages.dev/) · [MIT](LICENSE)

You might forget the date of the last ferry. You probably remember the tripod that took up an entire bench.

**Living Yearbook** turns stories, photos and event sheets into a bilingual website. Readers mark where they were, save the moments they love and take home a poster of their year.

Created by **Li Mohan** while building the 2026 yearbook for Zijing College, Tsinghua University. Includes an Agent Skill, editable websites and local publishing tools for schools, clubs, teams and communities.

## Four books to open

[![Clockwise from top left, The Lantern Club, Sun Prints, Last Lap and Side B. Screenshots from the four working examples.](docs/editions-en.jpg)](https://raw.githubusercontent.com/BellaLee2007/living-yearbook/main/docs/living-yearbook-examples.zip)

**Unzip the download and open `index.html`.** No login or installation required. All four communities, stories and statistics are fictional. Each edition includes its illustrations and editable English and Chinese copy.

| Edition | Something to try | Source |
|---|---|---|
| The Lantern Club | Unfold the letter. Search for 指南针 while reading in English. | [lantern](skills/living-yearbook/assets/sample/book.json) |
| Sun Prints | Change the cyanotype, then save the fern to meet the Light collector. | [herbarium](skills/living-yearbook/assets/examples/herbarium/book.json) |
| Side B | Change the record and find out how two knocks became a radio show’s opening cue. | [radio](skills/living-yearbook/assets/examples/radio/book.json) |
| Last Lap | Pass the baton. Find out how often the team dropped it in 86 laps. | [relay](skills/living-yearbook/assets/examples/relay/book.json) |

## From an opening letter to a keepsake

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/recap-en.jpg">
  <img alt="A tour through the letter, a year in numbers, monthly stories, personal marks, gallery, archive, reader recap and exported poster" src="docs/journey-en.gif" width="100%">
</picture>

**Stay on the same page.** Only months with stories appear. One extra swipe after the final frame advances to the next month. Read a story in place, mark it and close it to return to the same strip of pictures. Keyboard and button controls work too.

**Search across languages.** Search dates, titles and stories in either language. Marks survive the language switch. Skip straight to your journey from the header or follow the scenes with reduced motion.

### Same festival, different keepsakes

![The Lantern Club’s recap explains the Sky watcher match with selected stories and shows two attended events and one save.](docs/recap-en.jpg)

If everyone attended the festival, give it less weight. A ferry ride might be what sets your year apart from a friend who stayed at the observatory.

- **I was there, Like, Save and My favorite** have separate weights. Pick one favorite, change it or take it back.
- Configure **2–48 personas**. Readers see which stories shaped the match. Ties invite another choice. An empty history earns no label. Run 1,000 synthetic journeys to check distribution before release.
- Marks stay in the current browser by default. Clearing them requires confirmation and leaves guestbook withdrawal receipts intact. Clearing browser data or changing domains can lose local records.

![Four illustrated PNGs exported from the fictional books in portrait and story formats](docs/posters-en.jpg)

Export **3:4 or 9:16 PNGs**. A favorite comes first, up to seven stories appear and the totals cover the whole selection. Direct file previews create text-only posters. For illustrated exports, run `python -m http.server 8000 --bind 127.0.0.1` in the extracted folder and open [the local bookshelf](http://127.0.0.1:8000/).

## Built for the next editor, too

| Version | What it adds |
|---|---|
| [v0.1 · Bilingual builder](skills/living-yearbook/references/data.md) | Check dates, translations, approval flags, resolution and duplicate or similar photos. Export WebP copies and a public ZIP. |
| [v0.2 · Editorial intake](skills/living-yearbook/references/intake.md) | Read Excel or CSV with English or Chinese headers. Reconcile previews and recaps, review candidates privately and link event counts to stable IDs. |
| [v0.3 · Art direction](skills/living-yearbook/references/design.md) | Eight initial presets, now eleven. Choose a letter, editorial numbers, gallery, searchable archive and reader journey. |
| [v0.4 · Personalization](skills/living-yearbook/references/community.md) | Tune scoring, simulate matches and export posters. Generate an art brief and contact sheet for ten guide poses and each persona. Supply your own approved character art. |
| [v0.5 · Browser checks](skills/living-yearbook/references/qa.md) | Inspect screenshots in two languages at six widths from 320 to 1920 px. Check overflow, keyboard use, persistence, clearing and poster dimensions. |
| [v0.6 · Collaboration](skills/living-yearbook/references/community.md#optional-moderated-notes--v06) | [Split and reconcile team edits](skills/living-yearbook/references/intake.md#team-handoff--v06) with conflict detection. Optional text guestbook with nickname or anonymous posting, consent, premoderation, reports, hiding, deletion and author withdrawal. |
| [v0.7 · Editions and releases](skills/living-yearbook/references/maintenance.md) | Four editable examples. Verify snapshots, compare releases, restore a build and rehearse Cloudflare Pages or Netlify deployment. Start a fresh year with the ID, theme and basic chapters. |

## Install the skill

With Node.js installed, run this command and choose a compatible agent such as Codex.

```sh
npx skills add BellaLee2007/living-yearbook --skill living-yearbook
```

For a manual Codex installation, copy the complete [living-yearbook folder](skills/living-yearbook) into `~/.codex/skills/`. In a new session, try one of these requests.

> Use $living-yearbook to turn this year’s articles, pictures and team spreadsheets into a bilingual book. Merge previews and recaps and flag uncertain dates. Show me local versions inspired by Sun Prints and Last Lap.

> Use $living-yearbook to add only the December stories to our existing site. Check the visit count, affected albums and annual figures. Preserve links and saved memories. Show the changes before publishing.

<details>
<summary><b>Run the whole bookshelf with Python</b></summary>

Use Python 3.10+ in a virtual environment.

```sh
git clone https://github.com/BellaLee2007/living-yearbook.git
cd living-yearbook
python -m pip install -r skills/living-yearbook/scripts/requirements.txt
python skills/living-yearbook/scripts/gallery.py --out preview
python -m http.server 8000 --bind 127.0.0.1 --directory preview
```

Open [the local shelf](http://127.0.0.1:8000/). Stop the server with Ctrl+C. To edit a single book, run

```sh
python skills/living-yearbook/scripts/yearbook.py init my-book --example herbarium
python skills/living-yearbook/scripts/yearbook.py check my-book
python skills/living-yearbook/scripts/yearbook.py build my-book --out preview-mine
python skills/living-yearbook/scripts/yearbook.py package my-book --out release.zip
```

For a blank project omit `--example herbarium`, then fill in `book.json` and `media/` privately. Run `update` for a dry run. Each matching ID replaces an entire record, so back up before adding `--apply`. Build to a fresh output each time.

</details>

## Before publishing

- Static by default. For shared text notes, run the optional [Flask, Waitress and SQLite service](skills/living-yearbook/references/community.md) with individual reviewer permissions. The examples contain no seeded community posts or likes.
- The [Zijing College yearbook](https://zijing-yearbook-2026-pages.pages.dev/) is a separate production. Campus branding, mascot, portraits, rosters and server configuration stay outside this repo. WeChat and Xiumi require [authorized access or exports](skills/living-yearbook/references/collection.md). No scraper is bundled.
- Review visible text, images, rights and withdrawals before publishing. Upload only the built site. Back up private sources and the guestbook database separately from release snapshots. Check WeChat on a physical device.

Examples built with [Living Yearbook](skills/living-yearbook/SKILL.md), with design and review guidance from [Anthropic Frontend Design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) and [Vercel Web Design Guidelines](https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines). Neither is required to run the examples.

**Li Mohan** · [MIT](LICENSE) · [Automated checks](https://github.com/BellaLee2007/living-yearbook/actions) · Contributions with fictional fixtures welcome.
