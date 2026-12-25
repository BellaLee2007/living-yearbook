# Personal memories and shared contributions

The bundled site stores attendance and saved stories under a per-book, per-year key in the current browser. It also works in memory if storage is denied. Clearing browser data or moving domains can lose the marks. No account, analytics, submission endpoint or public database is included.

## Optional extensions

- Generate a recap from explicit marks. Deduplicate multiple articles about the same event before weighting. Count active months from actual activity. Let a reader opt into choosing a favorite. Avoid inferring identity from a visit.
- For playful personas, expose weights in project configuration. Downweight ubiquitous events, cap repeated likes, handle ties and sparse histories, and explain the match with selected evidence. Test two people who attended the same festival but saved very different smaller events. A playful label is not a psychological assessment.
- For portraits, collect permission by field and audience. Public viewing of a school site does not confer permission to redistribute the faces or roster. Provide an owner, expiry and removal route. Show origins only at an authorized level of aggregation. Distances or routes can be presented without disputed border geometry.
- For a poster, preview the chosen excerpt and crops. Use local images, wait for fonts to load and check long strings on both 9:16 and 3:4 outputs. Sharing is a separate action.

## Real multiplayer features

If shared notes, public counts or photo submissions are requested, build and test a server component for the chosen platform. Never simulate activity. Make the posting audience and anonymity limits clear. Keep unauthenticated content pending. Validate text and file sizes, re-encode uploads, enforce rate limits, protect moderation with individual roles, and keep secrets server-side. Include reporting, deletion and consent withdrawal. Use an opaque receipt or authenticated account for withdrawals. Do not place pending data in public bundles.

Verify with isolated test accounts that pending items are invisible, approval makes an item visible in a second session, and removal actually revokes access including cached media. Keep a separate database for staging and never seed the production wall with examples.

## Personality configuration · v0.4

See the sample book for a working definition. Define 2–48 types with unique id, bilingual name and description. Add traits to events. Each marked event splits its weight equally among its listed types. Defaults are 5 for there, 4 for saved, 1 for liked, 12 for favorite. Only one favorite is active. common events get a 0.2 multiplier. All four weights and commonWeight can be changed. The result explains its two strongest events. A tie requests a favorite and no evidence results in no label. Run node scripts/simulate.cjs BOOK/book.json to check 1,000 reproducible synthetic selections. This is a diagnostic, never an audience statistic.

Use python scripts/yearbook.py art-kit BOOK --out art to make a prompt manifest and offline contact sheet for ten guide poses and all types. Provide your authorized reference to your image tool, place the named images next to preview.html and refresh. For use on the site, copy reviewed images into media. On a type set image plus artApproved true. For the header set guide with image, bilingual alt and approved true. The starter displays one guide pose. Other actions are for customized scenes. Type names and descriptions are public. No private identities belong in this file.

Posters use the reader's favorite first, then the remaining selection in date order. 3:4 and 9:16 are available. Use HTTP to include photos. A file URL produces a text-only poster to avoid browser canvas restrictions.
