"""Browser regression runner for local Living Yearbook builds, with private evidence."""
import argparse
import functools
import json
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

SIZES = [(320,568),(390,844),(430,932),(768,1024),(1366,768),(1920,1080)]


class Static(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def inspect(page, base, folder, width, height, locale, sample):
    label = f"{width}-{locale}"
    issues = []
    page.on("pageerror", lambda err: issues.append(str(err)))
    page.on("response",lambda r: issues.append(str(r.status)+" "+r.url) if r.status>=400 else None)
    page.set_default_timeout(6000)
    page.goto(base)
    page.locator("h1").wait_for()
    page.evaluate("document.fonts.ready")
    page.locator("#hero").scroll_into_view_if_needed()
    check(page.locator("html").get_attribute("lang")==locale,"wrong initial locale")
    check(page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),"horizontal page overflow")
    page.screenshot(path=folder/(label+"-cover.png"), animations="disabled")
    page.locator("#lang").click()
    check(page.locator("html").get_attribute("lang")!=locale,"language switch failed")
    page.locator("#lang").click()
    if page.locator("#turn").is_visible():
        before = page.locator("#hero img").get_attribute("src")
        page.locator("#turn").click()
        photo = page.locator("#hero img")
        check(photo.get_attribute("src") != before, "cover did not change")
        photo.evaluate("el=>el.decode()")
        page.screenshot(path=folder/(label+"-alternate.png"), animations="disabled")
    months = page.locator("#months button")
    count = months.count()
    check(count>0, "no populated month")
    months.last.click()
    check(months.last.get_attribute("aria-pressed")=="true","last month unreachable")
    months.first.click()
    page.locator("#rail").scroll_into_view_if_needed()
    card = page.locator("#rail .card").first
    card.focus()
    page.keyboard.press("Enter")
    page.locator("dialog[open]").wait_for()
    check(page.locator("#story").inner_text().strip(),"empty story")
    if page.locator("dialog img").count():
        page.locator("dialog img").evaluate("(n)=>n.decode()")
    page.screenshot(path=folder/(label+"-story.png"), animations="disabled")
    if page.locator("#mine").is_visible():
        page.locator("article button").first.click()
        page.keyboard.press("Escape")
        page.reload()
        page.locator("#kept button").first.wait_for()
        if sample:
            check(page.locator("#identity h3").count()==1, "missing match")
        page.locator("#mine").scroll_into_view_if_needed()
        page.screenshot(path=folder/(label+"-recap.png"), animations="disabled")
        for ratio, expected in [("3:4",1440),("9:16",1920)]:
            page.locator("#ratio").select_option(label=ratio)
            page.locator("#poster").click()
            preview = page.locator("dialog .poster")
            preview.wait_for()
            check(preview.evaluate("async n=>{await n.decode();return [n.naturalWidth,n.naturalHeight]}")==[1080,expected],
                  "poster dimensions do not match "+ratio)
            if sample and ratio=="9:16":
                with page.expect_download() as download:
                    page.locator("dialog a[download]").click()
                check(download.value.failure() is None,"PNG download failed")
            page.keyboard.press("Escape")
        page.once("dialog",lambda d:d.accept())
        page.locator("#erase").click()
        check(page.locator("#kept button").count()==0,"marks not cleared")
    else:
        page.keyboard.press("Escape")
    if sample:
        check(count==4,"unexpected sample month count")
        page.locator("#find").fill("指南针")
        check(page.locator("#matches button").count()==1,"bilingual search failed")
        page.locator("#find").fill("")
        page.locator("#months button").first.click()
        if width < 500:
            page.locator("#forward").click()
            page.wait_for_function("document.querySelector('#months button').getAttribute('aria-pressed')==='false' || document.querySelector('#forward').textContent.match(/下月|Next month/)")
        if months.first.get_attribute("aria-pressed")=="true":
            page.locator("#forward").click()
        check(months.nth(1).get_attribute("aria-pressed")=="true","month boundary")
    for picture in page.locator("#gallery img").all():
        picture.scroll_into_view_if_needed()
        picture.evaluate("n=>n.decode()")
    check(page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),"overflow after interaction")
    page.screenshot(path=folder/(label+"-page.png"), full_page=True, animations="disabled")
    check(not issues, str(issues))


def run(site, out, sample):
    if not (site/"index.html").is_file() or out.exists() or site.resolve() in out.resolve().parents:
        raise ValueError("Select a built site and a new private report directory outside it")
    out.mkdir(parents=True)
    server = ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Static,directory=str(site)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/"
    results = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for width,height in SIZES:
                for locale in ("zh","en"):
                    reduced = locale=="zh"
                    context = browser.new_context(viewport=dict(width=width,height=height),
                        locale=locale, is_mobile=width<500, has_touch=width<500,
                        reduced_motion="reduce" if reduced else "no-preference")
                    page = context.new_page()
                    row = dict(width=width,height=height,locale=locale,reduced=reduced)
                    try:
                        inspect(page,url,out,width,height,locale,sample)
                        row["status"]="passed"
                    except Exception as exc:
                        row.update(status="failed",reason=str(exc))
                        page.screenshot(path=out/f"{width}-{locale}-failed.png")
                    finally:
                        context.close()
                    results.append(row)
                    print(row,flush=True)
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        (out/"report.json").write_text(json.dumps(results,indent=2),encoding="utf8")
    return all(r["status"]=="passed" for r in results)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--sample",action="store_true",help="extra tests for the Lantern Club fixture")
    args=parser.parse_args()
    raise SystemExit(0 if run(args.site,args.out,args.sample) else 1)
