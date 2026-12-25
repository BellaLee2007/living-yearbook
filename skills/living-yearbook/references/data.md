# Local project contract · version 1

Read [the complete fictional book](../assets/sample/book.json) for a working example. All paths passed to the CLI are relative to your shell's current directory. Python 3.10+ and Pillow are required only to build.

    python <skill>/scripts/yearbook.py init book
    python <skill>/scripts/yearbook.py check book
    python <skill>/scripts/yearbook.py update book delta.json
    python <skill>/scripts/yearbook.py update book delta.json --apply
    python <skill>/scripts/yearbook.py build book --out preview-v2
    python <skill>/scripts/yearbook.py package book --out release-v2.zip

Edit book/book.json and place images in book/media/. Use a fresh output outside the source. The commands never deploy. The empty init project needs real data before check succeeds.

| Field | Rule |
|---|---|
| id | Stable lower-case ASCII letters, digits and hyphens, 1–64 characters, starts with a letter or digit. Use opaque, non-personal keys. |
| year | Four-digit integer. Keep year and book id stable for local marks. |
| title, letter | Public bilingual objects with exactly en and zh nonempty strings. |
| events | Array of event records. At least one must be approved. |
| numbers | Optional array of editorial numbers. No automatic recomputation from article counts. |

Each event needs an id and an explicit boolean approved. A true row requires date (YYYY-MM-DD in the book year), bilingual title and body, and a private source reference string. Add image and bilingual alt together. Use simple filenames such as shelter-01.jpg with ASCII letters, digits, hyphens and underscores. Only JPEG, WebP and PNG are accepted. The builder re-encodes stills to RGB WebP. Prepare the intended crop and flatten transparency first.

For each number provide id, approved, a nonnegative integer value, bilingual caption and a private source string giving the evidence and counting rule. Keep unknowns unapproved. Draft rows can contain only id and approved set to false. Only approved entries and explicit public fields ship. Source references stay private, but anything pasted into public fields will be visible. Review the release visually.

An update patch is an object containing events and/or numbers arrays. Each row **replaces the entire record by id** or creates it. Omitted IDs survive. A patch with {"events":[{"id":"spring","approved":false}]} replaces the record with a minimal draft. Preserve the rest of the row to keep private data. Back up before applying. The command previews changed IDs by default. A failing validation leaves book.json untouched. Use a newly built release to reflect edits.

For custom design, copy assets/site to another directory and pass --kit that-directory. Its index.html must contain one /*BOOK*/ marker in the data script. Only index.html, app.js, style.css and referenced media ship. Extend the contract and tests together for additional modules or languages.

## Optional fields

- [Design](design.md) covers theme and modules. Omit modules for letter, numbers and journey. The timeline is always present. The letter must be filled even when disabled. A hidden chapter is not a privacy boundary for its events.
- [Intake](intake.md) covers private team assignments, workbook import and numbers[].eventIds. Only link a figure to event IDs if it counts events.
- [Personalization](community.md) covers personality.types, weights, commonWeight, events[].traits, events[].common, guide and image approvals. The exported client includes scoring rules. Keep personal data out of them. The wall needs a separate server.
- [Maintenance](maintenance.md) covers snapshots, dry runs and yearly rollover. Template extensions must keep the JSON data script, persona.js and the optional wall.js. The latter two are folded into app.js.
