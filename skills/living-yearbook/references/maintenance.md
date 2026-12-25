# Update and release

## Delta review

Record the cutoff and compare source revisions. Preserve stable IDs, routes, storage keys, approved translations, hand-edited covers and existing permissions. On a legacy site with index-based links, append to the end of the complete runtime event array, including any entries appended at startup. Sort a view for display. Keep a previous build and a mapping test for existing marks.

For a kit project, duplicate the source directory or use version control. Add approved media to media/ and create a patch outside the output directory. Run update without --apply to review changed IDs. Verify the changes before applying. Refresh editorial numbers by their own counting rules. Rebuild into a fresh folder and compare the list of files to the previous release. Do not replace a custom site with the starter.

## Release checklist

1. Validate source files. Recheck dates, aggregate definitions, image ownership, title translations and consent. Inspect the final ZIP list. A static site publishes everything shipped to it, including strings that the UI hides.
2. Open the built site offline and over local HTTP. Exercise mark, save, reload, clear, return from a detail, last-month navigation and a long bilingual title. Test a clean browser profile and one with prior marks. Check for console errors and missing assets.
3. Confirm the intended public destination and authority to publish. Keep API credentials, raw exports, review queues and project notes out of source control and output. Verify the intended branch and hosting configuration before uploading.
4. Static hosting can use the generated files directly. For GitHub Pages use relative assets. For Cloudflare Pages a typical authorized direct deployment is npx wrangler pages deploy <directory> --project-name <project> --branch <production-branch>. Deploy a static build to a static project. Preserve existing workers, secrets and bindings when an application has a backend.
5. Check the production URL and latest changed asset, then verify a visible change in a browser. Check any read-only feed without posting. If the public build is wrong, stop, compare versions and use the retained release or host rollback with appropriate authorization.

An authorized emergency takedown should also consider caches, historic deployments and public Git history. Removing a card from the UI alone leaves its assets accessible.
