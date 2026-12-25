![Living Yearbook — Every year deserves more than a PDF.](docs/cover.jpg)

# Living Yearbook

[中文说明](README.zh-CN.md) · [Live showcase](https://zijing-yearbook-2026-pages.pages.dev/) · [Skill](skills/living-yearbook/SKILL.md) · [Data guide](skills/living-yearbook/references/data.md) · [MIT](LICENSE)

**Turn a year of articles, photographs and field notes into a book people can explore together.** Living Yearbook is an Agent Skill with a working bilingual website starter. Created by **Li Mohan** while building the 2026 digital yearbook for Zijing College, Tsinghua University.

**v0.6** · [Moderation and personalities](skills/living-yearbook/references/community.md) · [Themes](skills/living-yearbook/references/design.md) · [Browser QA](skills/living-yearbook/references/qa.md)

**v0.2** · [Review and reconcile spreadsheets](skills/living-yearbook/references/intake.md).

## Install the skill

With Node.js and a compatible agent such as Codex, run

```sh
npx skills add BellaLee2007/living-yearbook --skill living-yearbook
```

Choose your agent in the installer. For a manual Codex install, copy the entire [living-yearbook folder](skills/living-yearbook) into your user skills directory, typically `~/.codex/skills/`. Start a new session and try

> Use $living-yearbook to create a bilingual yearbook from the photos and notes in this folder. Group previews and recaps by event, flag uncertain dates, and build a local preview. Keep private material out of the release.

Already have a site? Ask for a targeted update.

> Use $living-yearbook to add the December stories to our existing site. Check which annual figures change and keep the links and saved memories working. Show me the changes before publishing.

## Take the example for a spin

![Six illustrated entries from the fictional Lantern Club's field journal](docs/logbook.gif)

**The Lantern Club** is a fictional astronomy society. Open its letter, browse six illustrated nights, switch between English and Chinese, mark a memory and make a 3:4 poster. No login, hosted database or API key is needed.

To run it directly without an agent, use Python 3.10+ in a virtual environment.

```sh
git clone https://github.com/BellaLee2007/living-yearbook.git
cd living-yearbook
python -m pip install -r skills/living-yearbook/scripts/requirements.txt
python skills/living-yearbook/scripts/yearbook.py init my-book --sample
python skills/living-yearbook/scripts/yearbook.py check my-book
python skills/living-yearbook/scripts/yearbook.py build my-book --out preview
```

Open **`preview/index.html`**. To test persistence over HTTP, run `python -m http.server 8000 --bind 127.0.0.1 --directory preview` and visit [localhost](http://127.0.0.1:8000). File URL storage varies by browser.

## Make your own

1. Run `init` with a new folder and omit `--sample`. Work in a private directory. Fill in `book.json` and place approved images in `media/`. See the [example book](skills/living-yearbook/assets/sample/book.json).
2. Keep a consistent ID for each story. Record its actual date, bilingual text, provenance and approval. Two reports may describe one night. Two visits to the same place may be months apart.
3. Run `check` and review any duplicate or low-resolution warnings. Use `update` for a dry run of later additions. Add `--apply` only after reviewing the changed IDs.
4. Build to a fresh output. Customize the HTML, CSS and JS in a copy of [the starter](skills/living-yearbook/assets/site) using `--kit`. To export the sample as a ZIP, run

```sh
python skills/living-yearbook/scripts/yearbook.py package my-book --out release.zip
```

## What ships

| Included | How it works |
|---|---|
| [Editorial workflow](skills/living-yearbook/references/collection.md) | The agent organizes authorized material, reconciles dates and identifies gaps. |
| [Visual guidance](skills/living-yearbook/references/design.md) | Shape the narrative, transitions, typography, voice and mobile interactions around a specific community. |
| [Local builder](skills/living-yearbook/references/data.md) | Validates structured input, checks exact and similar images, exports WebP copies, and builds static files or a ZIP. |
| [Memory journey](skills/living-yearbook/references/community.md) | The starter keeps attendance and saves in the current browser. Posters list up to seven marked stories and summarize the full selection. |
| [Updates and releases](skills/living-yearbook/references/maintenance.md) | Preserve IDs and personal marks, review changes, test a release and deploy to the host you choose. |

The [Zijing College showcase](https://zijing-yearbook-2026-pages.pages.dev/) is a separate custom production. Its mascot, portraits, private archives, campus branding and server configuration are outside this repository. WeChat and Xiumi access requires authorized tools or user exports. Shared notes require the optional moderation service.

## Privacy and contributions

Review public text and visible image content yourself. Approved entries, the book title and the letter are public. Source notes and draft records stay in your working folder. Publish only the built output. Never commit rosters, credentials or private exports.

Contributions are welcome. Use fictional fixtures, include a reproducible example and run `python -m pip install -r skills/living-yearbook/scripts/wall-requirements.txt`, then `python -m unittest discover -s tests -v` and `node --check skills/living-yearbook/assets/site/app.js`. For interaction changes, include a small-screen check.

**Li Mohan** · [MIT License](LICENSE) · Rights to external materials remain with their owners.
