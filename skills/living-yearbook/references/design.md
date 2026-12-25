# Design a walk through the year

Start with one scene that could only belong to this community. A night observatory might open with a field notebook and a lamp. A choir might use a marked score and the sweep of a conductor's hand. Choose another motif when the evidence changes.

## Storyboard

Sketch the shared object, reader action and outgoing transition for each scene. For example, a letter opens onto a date, the date aligns to a filmstrip, and a saved frame becomes part of the closing poster. Keep a direct route for readers who skip motion. A welcome should include returning members as well as newcomers.

Give a number a reason to matter. Put one verified quantity beside a vivid sentence and an optional breakdown. Contrast an energetic counting scene with a quiet stretch of reading. Vary scale, lighting and rhythm. Avoid a grid of equally weighted counters, disconnected slides and mechanical summaries of how many posts were collected.

On a seasonal rail, distinguish vertical page scroll from horizontal browsing. A deliberate additional pull at the right boundary may advance one month. Land on the first card. Preserve the last month, guard inertia and provide a labelled button. Keep the reader's position when closing a story. Never require a hover, a precise drag or sound to read the content.

## Voice and localization

Prefer “At 6:10 the first ferry left with three sketchbooks on board” to vague praise when the source supports that detail. Keep official-account prose plain. Remove editor names, CMS jargon and export timestamps from the narrative unless they are meaningful credits. Use a reviewed bilingual glossary, preserve diacritics and check headline wraps. Use the original language plus a labelled summary when a full translation is unavailable.

## Browser review

Check 360–390 px, tablet and wide layouts. Look for heads clipped by masks, occluded navigation, broken image aspect ratios, a hidden last card, short chapters skipped by momentum and unexpected page jumps. Review with keyboard, focus indicators, zoom and reduced motion. Keep sound off until requested. If using WebGL, budget texture memory and provide a static alternative on constrained devices and embedded browsers.

The starter's signature choices are editorial serif type, illustrations, a fold-out letter, full-width narrative numbers and a chronological rail. Change these in a project copy of the kit. No mascot, color or chapter count is mandatory.

## Starter controls · v0.3

Build two contrasting examples with build BOOK --theme scrapbook --out paper and build BOOK --theme cinematic --out film. Compare them using identical content. Set theme in book.json to keep the choice. Available presets include editorial, scrapbook, cinematic, wrapped, storybook, museum, minimal, experimental, cyanotype, sleeve and sprint. These are starting points sharing a common accessible DOM. Inspect a real portrait before deciding on the hero crop.

Set modules to an array containing any of letter, numbers, album, archive, journey and optionally wall with its server. The order is fixed by the template. The cover and timeline are always present. Only months with entries appear. The archive searches both languages. All approved event text and images remain public regardless of module visibility. Remove publication approval to exclude an event.

## Four runnable examples

Run python scripts/yearbook.py init BOOK --example NAME from the skill folder. Use a fresh BOOK path. All names below are fictional fixtures. Never mix their data into a public edition.

| NAME | Opening | Try |
|---|---|---|
| lantern | An arched window and a field journal | Search for 指南针 in English and compare the two ferry stories. |
| herbarium | A cyanotype herbarium | Change the print, open the letter and save a fern. |
| relay | A screen-printed track poster | Pass the baton, then mark a favorite. |
| radio | A vinyl sleeve | Change the record and find a night host through Two knocks. |

Each is editable. For cyanotype, sprint and sleeve the first approved event needs an image and at least two illustrated events enable a cover control. Choose a neutral theme or customize the cover labels for unrelated subjects. Use bilingual copy of comparable visual weight, test all controls without motion and review both poster sizes over HTTP. For a new release use the maintained [workflow](maintenance.md).

Build the whole fictional bookshelf with python scripts/gallery.py --out books or use --out books.zip. For illustrated exports serve only the generated folder over loopback HTTP.
