# Browser review

Build a private preview with the bundled kit. In a dedicated environment with Python 3.10+ run

    python -m pip install playwright
    python -m playwright install chromium
    python scripts/visual_qa.py PATH_TO_BUILT_SITE --out PRIVATE_REPORT

For an unchanged Lantern Club demo add --sample. It checks cross-month navigation, bilingual search and the PNG download. The general pass uses the starter's DOM contract. Adapt the checks for custom templates. Never serve a directory containing the original sources. Each run starts a loopback server, creates clean browser contexts, reports sizes and errors to report.json and retains screenshots. Review screenshots privately before sharing. Run this on a static build with no external dependencies.

The matrix exercises both languages at six widths and reduced motion on the Chinese pass. Emulation is not WeChat. On a real phone verify the additional horizontal pull after the final photo, vertical scroll escape, soft keyboard, long-press PNG saving and permission-denied storage. Record unsupported environments explicitly.

Inspect the visual evidence yourself. Check visible faces, horizon and headline crops, type scale, whitespace, unresolved text and practical target sizes. Review the longest title in both languages. Compare two shots around chapter changes to check rhythm and continuity. Keep a short list of issues with a reproduction step, affected sizes, correction and test outcome.
