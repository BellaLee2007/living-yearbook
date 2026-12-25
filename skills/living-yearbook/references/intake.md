# The private review desk

Use a new output each time. Run the following from scripts/ with paths to a private project. Install requirements.txt first.

    python editor.py review BOOK events.csv visits.xlsx --out review.xlsx
    python editor.py patch BOOK review.xlsx --out delta.json
    python yearbook.py update BOOK delta.json
    python yearbook.py update BOOK delta.json --apply

Use the first sheet of each XLSX or a UTF-8 CSV with a header. No formulas. The supported headers, in order, are

    id,date,title_zh,title_en,body_zh,body_en,source,image,alt_zh,alt_en,team,kind,published,venue,group
    活动编号,活动日期,中文标题,英文标题,中文正文,英文正文,来源,图片,中文图注,英文图注,部门,类型,发布日期,地点,班级

Any subset with a title and source can enter review. Use ISO dates. Enter one source revision per line. Give known events the same stable event id, distinct from an article's editor ID. Without an id the date, group, venue and normalized title drive matching. If evidence is thin, source and publication date are also considered. IDs generated from changed text can change, so copy an existing stable ID when updating.

Review lists candidates and Sources preserves input rows for comparison. A recap takes priority over a preview. Resolve conflicts and verify translations, image permissions and dates before marking yes. Every candidate starts unapproved. Copy images into BOOK/media yourself. A blank image on an existing record preserves its previous cover. Unchecked rows leave published records unchanged. Use the standard update flow for withdrawals. The workbook is private. Never deploy it.

An approved number may include eventIds, a list of distinct approved event IDs. With this field the value must count those events exactly. Omit it for independent statistics such as people or institutions. Record their source separately.
