from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlparse

from playwright.sync_api import sync_playwright


PROJECT_ROOT = Path(__file__).parent.parent.resolve()
SPECS_ROOT = PROJECT_ROOT / "specs"
SCREENSHOT_ROOT = PROJECT_ROOT / "qa/spec-docs"
DOCUMENT_NAMES = ("prd.html", "srs.html", "sdd.html")


class DocumentParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.remote_resources = []
        self.csp = ""

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        element_id = attributes.get("id")
        if element_id:
            self.ids.append(element_id)
        href = attributes.get("href")
        if tag == "a" and href:
            self.links.append(href)
        if tag == "meta" and attributes.get("http-equiv", "").lower() == "content-security-policy":
            self.csp = attributes.get("content", "")
        for attribute in ("src", "srcset", "href"):
            value = attributes.get(attribute, "")
            if value.startswith(("http://", "https://", "//")):
                self.remote_resources.append((tag, attribute, value))


def parse_documents(root):
    parsed = {}
    for name in DOCUMENT_NAMES:
        document_path = root / name
        if not document_path.is_file():
            raise RuntimeError(f"缺少規格文件：{document_path}")
        parser = DocumentParser()
        parser.feed(document_path.read_text(encoding="utf-8"))
        duplicates = sorted({
            element_id for element_id in parser.ids if parser.ids.count(element_id) > 1
        })
        if duplicates:
            raise RuntimeError(f"{name} 有重複 ID：{duplicates}")
        if parser.remote_resources:
            raise RuntimeError(f"{name} 有外部資源：{parser.remote_resources}")
        if "default-src 'none'" not in parser.csp or "connect-src 'none'" not in parser.csp:
            raise RuntimeError(f"{name} 的 CSP 不完整：{parser.csp}")
        parsed[name] = {
            "ids": set(parser.ids),
            "links": parser.links,
            "text": document_path.read_text(encoding="utf-8"),
        }
    return parsed


def check_links(parsed):
    broken = []
    for source_name, document in parsed.items():
        for href in document["links"]:
            if href.startswith(("#", "prd.html", "srs.html", "sdd.html")):
                if href.startswith("#"):
                    target_name, fragment = source_name, href[1:]
                else:
                    target, separator, fragment = href.partition("#")
                    target_name = target
                    if target_name not in parsed:
                        broken.append(f"{source_name} → {href}（文件不存在）")
                        continue
                    if not separator:
                        continue
                if fragment and unquote(fragment) not in parsed[target_name]["ids"]:
                    broken.append(f"{source_name} → {href}（anchor 不存在）")
    if broken:
        raise RuntimeError("失效連結：" + "；".join(broken))


def check_traceability(parsed):
    matrix_text = (
        PROJECT_ROOT / "sdd/archive/2026-07-29-create-linked-spec-docs/requirements-map.md"
    ).read_text(encoding="utf-8")
    rows = re.findall(
        r"^\| (PRD-(?:FR|NFR)-\S+) [^|]*\| "
        r"(SRS-(?:FR|NFR|ERR)-\S+) \| ([^|]+) \| (TEST-\S+) \|",
        matrix_text,
        flags=re.MULTILINE,
    )
    if len(rows) != 23:
        raise RuntimeError(f"主追溯矩陣應為 23 列，實際為 {len(rows)}。")
    missing = []
    for prd_id, srs_id, sdd_cell, test_id in rows:
        prd_anchor = prd_id.lower()
        srs_anchor = srs_id.lower()
        sdd_ids = re.findall(r"SDD-[A-Z0-9-]+", sdd_cell)
        if prd_anchor not in parsed["prd.html"]["ids"]:
            missing.append(prd_id)
        if srs_anchor not in parsed["srs.html"]["ids"]:
            missing.append(srs_id)
        if f'srs.html#{srs_anchor}' not in parsed["prd.html"]["text"]:
            missing.append(f"{prd_id}→{srs_id}")
        if f'prd.html#{prd_anchor}' not in parsed["srs.html"]["text"]:
            missing.append(f"{srs_id}→{prd_id}")
        for sdd_id in sdd_ids:
            sdd_anchor = sdd_id.lower()
            if sdd_anchor not in parsed["sdd.html"]["ids"]:
                missing.append(sdd_id)
        for name in DOCUMENT_NAMES:
            if test_id not in parsed[name]["text"]:
                missing.append(f"{name}:{test_id}")
    if missing:
        raise RuntimeError(f"追溯缺漏：{missing}")
    return len(rows)


def exercise_browser(browser, root):
    page_errors = []
    external_requests = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.on(
        "request",
        lambda request: external_requests.append(request.url)
        if request.url.startswith(("http://", "https://"))
        else None,
    )
    page.goto((root / "prd.html").resolve().as_uri())
    if page.locator('nav[aria-label="規格文件導覽"]').count() != 1:
        raise RuntimeError("PRD 缺少文件導覽。")
    page.click('a[href="srs.html#srs-fr-pdf-004"]')
    page.wait_for_url(re.compile(r"srs\.html#srs-fr-pdf-004$"))
    if not page.locator("#srs-fr-pdf-004").is_visible():
        raise RuntimeError("PRD → SRS PDF 壓縮連結未到達可見需求。")
    page.click('a[href="sdd.html#sdd-cmp-pdf-compress-001"]')
    page.wait_for_url(re.compile(r"sdd\.html#sdd-cmp-pdf-compress-001$"))
    if not page.locator("#sdd-cmp-pdf-compress-001").is_visible():
        raise RuntimeError("SRS → SDD PDF 壓縮連結未到達可見設計。")
    page.click('a[href="srs.html#srs-fr-pdf-004"]')
    page.wait_for_url(re.compile(r"srs\.html#srs-fr-pdf-004$"))
    page.click('nav[aria-label="規格文件導覽"] a[href="prd.html"]')
    page.wait_for_url(re.compile(r"prd\.html$"))
    body_text = page.locator("body").inner_text()
    if "/Users/" in body_text or "\\Users\\" in body_text:
        raise RuntimeError("使用者可見內容包含本機絕對路徑。")
    resource_entries = page.evaluate(
        "() => performance.getEntriesByType('resource').map((entry) => entry.name)"
    )
    page.close()
    if page_errors:
        raise RuntimeError(f"頁面錯誤：{page_errors}")
    if external_requests:
        raise RuntimeError(f"外部請求：{external_requests}")
    return resource_entries


def capture_visuals(browser):
    SCREENSHOT_ROOT.mkdir(parents=True, exist_ok=True)
    captures = []
    focus_anchors = {
        "prd.html": "#prd-fr-pdf-004",
        "srs.html": "#srs-fr-pdf-004",
        "sdd.html": "#sdd-cmp-pdf-compress-001",
    }
    for name in DOCUMENT_NAMES:
        stem = Path(name).stem
        for suffix, viewport in (
            ("desktop", {"width": 1440, "height": 1000}),
            ("mobile", {"width": 390, "height": 844}),
        ):
            page = browser.new_page(viewport=viewport, device_scale_factor=1)
            page.goto((SPECS_ROOT / name).as_uri())
            page.wait_for_load_state("load")
            metrics = page.evaluate(
                """
                () => {
                  const documentNav = document.querySelector(".doc-nav");
                  const sectionNav = document.querySelector(".section-nav");
                  const main = document.querySelector("main");
                  return {
                    viewportWidth: document.documentElement.clientWidth,
                    bodyScrollWidth: document.body.scrollWidth,
                    documentScrollWidth: document.documentElement.scrollWidth,
                    documentNavHeight: Math.round(documentNav.getBoundingClientRect().height),
                    sectionNavHeight: Math.round(sectionNav.getBoundingClientRect().height),
                    mainWidth: Math.round(main.getBoundingClientRect().width),
                    headingVisible: document.querySelector("h1").getClientRects().length > 0,
                    currentNavCount:
                      document.querySelectorAll('.doc-links a[aria-current="page"]').length,
                  };
                }
                """
            )
            if (
                metrics["bodyScrollWidth"] > metrics["viewportWidth"] + 1
                or metrics["documentScrollWidth"] > metrics["viewportWidth"] + 1
            ):
                raise RuntimeError(f"{name} {suffix} 有非預期水平溢位：{metrics}")
            if not metrics["headingVisible"] or metrics["currentNavCount"] != 1:
                raise RuntimeError(f"{name} {suffix} 的標題或文件導覽錯誤：{metrics}")
            if suffix == "mobile" and (
                metrics["documentNavHeight"] > 110 or metrics["sectionNavHeight"] > 62
            ):
                raise RuntimeError(f"{name} 手機導覽過高：{metrics}")
            screenshot_path = SCREENSHOT_ROOT / f"{stem}-{suffix}.png"
            page.screenshot(path=screenshot_path)
            focus_locator = page.locator(focus_anchors[name])
            focus_locator.scroll_into_view_if_needed()
            focus_path = SCREENSHOT_ROOT / f"{stem}-{suffix}-content.png"
            page.screenshot(path=focus_path)
            captures.append({
                "file": screenshot_path.name,
                "contentFile": focus_path.name,
                "width": viewport["width"],
                "pageHeight": page.evaluate("() => document.documentElement.scrollHeight"),
                "documentNavHeight": metrics["documentNavHeight"],
                "sectionNavHeight": metrics["sectionNavHeight"],
            })
            page.close()
    return captures


parsed_documents = parse_documents(SPECS_ROOT)
check_links(parsed_documents)
trace_rows = check_traceability(parsed_documents)

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        headless=True,
        executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    )
    direct_resources = exercise_browser(browser, SPECS_ROOT)
    visual_captures = capture_visuals(browser)
    with TemporaryDirectory() as temporary_directory:
        nested_root = (
            Path(temporary_directory)
            / "example-user"
            / "repository-name"
            / "docs"
            / "specs"
        )
        shutil.copytree(SPECS_ROOT, nested_root)
        nested_resources = exercise_browser(browser, nested_root)
    browser.close()

print({
    "documents": list(DOCUMENT_NAMES),
    "traceRows": trace_rows,
    "directFileResources": direct_resources,
    "nestedSubpathResources": nested_resources,
    "duplicateIds": 0,
    "brokenLinks": 0,
    "externalRequests": 0,
    "pageErrors": 0,
    "screenshots": visual_captures,
})
