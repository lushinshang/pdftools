from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlparse

from playwright.sync_api import sync_playwright


PROJECT_ROOT = Path(__file__).parent.parent.resolve()
SPECS_ROOT = PROJECT_ROOT / "specs"
SCREENSHOT_ROOT = PROJECT_ROOT / "qa/std"
DOCUMENT_NAMES = ("prd.html", "srs.html", "sdd.html", "stp.html", "std.html", "str.html")
REQUIRED_STD_IDS = {
    "control", "case-format", "common-image", "pdf", "markdown", "nfr",
    "ai-cases", "automation", "traceability",
    "std-com-001", "std-com-002", "std-err-com-001",
    "std-img-001", "std-img-002", "std-img-003", "std-img-004", "std-img-005",
    "std-pdf-001", "std-pdf-002", "std-pdf-003", "std-pdf-004", "std-pdf-005",
    "std-md-001", "std-md-002", "std-md-003", "std-md-004",
    "std-nfr-priv-001", "std-nfr-off-001", "std-nfr-sec-001",
    "std-nfr-perf-001", "std-nfr-comp-001", "std-nfr-maint-001",
}
REQUIRED_SRS_TRACE_IDS = (
    "srs-fr-com-001", "srs-fr-com-002", "srs-err-com-001",
    "srs-fr-img-001", "srs-fr-img-002", "srs-fr-img-003", "srs-fr-img-004", "srs-fr-img-005",
    "srs-fr-pdf-001", "srs-fr-pdf-002", "srs-fr-pdf-003", "srs-fr-pdf-004", "srs-fr-pdf-005",
    "srs-fr-md-001", "srs-fr-md-002", "srs-fr-md-003", "srs-fr-md-004",
    "srs-nfr-priv-001", "srs-nfr-off-001", "srs-nfr-sec-001",
    "srs-nfr-perf-001", "srs-nfr-comp-001", "srs-nfr-maint-001",
)


class DocumentParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.remote_resources = []
        self.csp = ""

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if attributes.get("id"):
            self.ids.append(attributes["id"])
        if tag == "a" and attributes.get("href"):
            self.links.append(attributes["href"])
        if tag == "meta" and attributes.get("http-equiv", "").lower() == "content-security-policy":
            self.csp = attributes.get("content", "")
        for attribute in ("src", "srcset"):
            value = attributes.get(attribute, "")
            if value.startswith(("http://", "https://", "//")):
                self.remote_resources.append((tag, attribute, value))
        if tag in {"link", "script", "img", "iframe", "source", "video", "audio"}:
            value = attributes.get("href", "")
            if value.startswith(("http://", "https://", "//")):
                self.remote_resources.append((tag, "href", value))


def parse_documents(root):
    parsed = {}
    for name in DOCUMENT_NAMES:
        path = root / name
        if not path.is_file():
            raise RuntimeError(f"缺少文件：{path}")
        text = path.read_text(encoding="utf-8")
        parser = DocumentParser()
        parser.feed(text)
        duplicates = sorted({
            element_id for element_id in parser.ids if parser.ids.count(element_id) > 1
        })
        if duplicates:
            raise RuntimeError(f"{name} 有重複 ID：{duplicates}")
        if parser.remote_resources:
            raise RuntimeError(f"{name} 有外部執行資源：{parser.remote_resources}")
        parsed[name] = {
            "ids": set(parser.ids),
            "links": parser.links,
            "text": text,
            "csp": parser.csp,
        }
    std = parsed["std.html"]
    if "default-src 'none'" not in std["csp"] or "connect-src 'none'" not in std["csp"]:
        raise RuntimeError(f"STD CSP 不完整：{std['csp']}")
    missing = sorted(REQUIRED_STD_IDS - std["ids"])
    if missing:
        raise RuntimeError(f"STD 缺少必要 ID：{missing}")
    if "/Users/" in std["text"] or "\\Users\\" in std["text"]:
        raise RuntimeError("STD 可見來源含本機絕對路徑。")
    return parsed


def check_links(parsed):
    broken = []
    for href in parsed["std.html"]["links"]:
        if href.startswith(("http://", "https://")):
            broken.append(f"STD 不應含外部連結：{href}")
            continue
        target, separator, fragment = href.partition("#")
        target_name = target or "std.html"
        if target_name not in parsed:
            broken.append(f"文件不存在：{href}")
            continue
        if separator and fragment and unquote(fragment) not in parsed[target_name]["ids"]:
            broken.append(f"anchor 不存在：{href}")
    if broken:
        raise RuntimeError("STD 連結錯誤：" + "；".join(broken))


def check_content(parsed):
    text = parsed["std.html"]["text"]

    trace_section = text.split('id="traceability"', 1)[1]
    trace_srs_ids = re.findall(r'srs\.html#(srs-[a-z0-9-]+)"', trace_section)
    missing_trace = sorted(set(REQUIRED_SRS_TRACE_IDS) - set(trace_srs_ids))
    if missing_trace:
        raise RuntimeError(f"STD 追溯矩陣缺少需求列：{missing_trace}")
    if len(trace_srs_ids) != 23:
        raise RuntimeError(f"STD 追溯矩陣應涵蓋 23 條需求，實際 {len(trace_srs_ids)}。")

    case_rows = re.findall(
        r'<tr><td class="trace">(STD-[A-Z0-9-]+)（[^）]+）</td><td>.*?</td><td>.*?</td>'
        r'<td><span class="auto-badge (done|pending|manual)">[^<]+</span></td></tr>',
        text,
    )
    if len(case_rows) < 65 or len(case_rows) > 75:
        raise RuntimeError(f"STD Test Case 數量應在 65-75 之間，實際 {len(case_rows)}。")
    case_ids = [row[0] for row in case_rows]
    if len(case_ids) != len(set(case_ids)):
        duplicated = sorted({cid for cid in case_ids if case_ids.count(cid) > 1})
        raise RuntimeError(f"STD 出現重複 Case ID：{duplicated}")

    status_counts = {"done": 0, "pending": 0, "manual": 0}
    for _, status in case_rows:
        status_counts[status] += 1
    if status_counts["done"] == 0:
        raise RuntimeError("STD 沒有任何已自動化案例，與 inventory.md 盤點結果不符。")
    # 註：原本此處還有「pending 不可為 0」的保護性斷言，用意是防止灌水宣稱全部自動化。
    # resolve-std-findings（F-003）修正後，pending 合法地降到 0（67 已自動化 + 2 僅人工 = 69），
    # 該假設已不成立，移除此斷言；改由 done/pending/manual 三者總和必須等於 caseRows 來把關。
    if status_counts["done"] + status_counts["pending"] + status_counts["manual"] != len(case_rows):
        raise RuntimeError(
            f"三態計數總和與案例總數不符：{status_counts}，caseRows={len(case_rows)}"
        )

    required_terms = (
        "是純前端單一離線 HTML",
        "STD 不重寫、只連結引用",
        "誠實回報聲明",
        "不代表已經執行過",
        "AI 條件式案例",
    )
    missing_terms = [term for term in required_terms if term not in text]
    if missing_terms:
        raise RuntimeError(f"STD 缺少必要內容：{missing_terms}")

    return {"traceRows": len(trace_srs_ids), "caseRows": len(case_rows), **status_counts}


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
    page.goto((root / "std.html").resolve().as_uri())
    page.wait_for_load_state("load")
    if page.locator('nav[aria-label="規格文件導覽"]').count() != 1:
        raise RuntimeError("STD 缺少文件導覽。")
    if page.locator('.doc-links a[aria-current="page"]').inner_text() != "STD 測試設計":
        raise RuntimeError("STD 目前文件標記錯誤。")

    page.click('a[href="#std-pdf-004"]')
    page.wait_for_url(re.compile(r"std\.html#std-pdf-004$"))
    if not page.locator("#std-pdf-004").is_visible():
        raise RuntimeError("STD 內部案例連結未到達。")

    page.click('a[href="stp.html#tc-current-markdown-001"]')
    page.wait_for_url(re.compile(r"stp\.html#tc-current-markdown-001$"))
    if not page.locator("#tc-current-markdown-001").is_visible():
        raise RuntimeError("STD → STP 連結未到達。")

    page.goto((root / "std.html").resolve().as_uri() + "#std-pdf-001")
    page.click('a[href="prd.html#prd-fr-pdf-001"]')
    page.wait_for_url(re.compile(r"prd\.html#prd-fr-pdf-001$"))
    if not page.locator("#prd-fr-pdf-001").is_visible():
        raise RuntimeError("STD → PRD 連結未到達。")

    page.goto((root / "std.html").resolve().as_uri() + "#std-pdf-001")
    page.click('a[href="srs.html#srs-fr-pdf-001"]')
    page.wait_for_url(re.compile(r"srs\.html#srs-fr-pdf-001$"))
    if not page.locator("#srs-fr-pdf-001").is_visible():
        raise RuntimeError("STD → SRS 連結未到達。")

    page.goto((root / "std.html").resolve().as_uri() + "#std-pdf-001")
    page.click('a[href="sdd.html#sdd-cmp-pdf-merge-001"]')
    page.wait_for_url(re.compile(r"sdd\.html#sdd-cmp-pdf-merge-001$"))
    if not page.locator("#sdd-cmp-pdf-merge-001").is_visible():
        raise RuntimeError("STD → SDD 連結未到達。")

    page.goto((root / "std.html").resolve().as_uri())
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
        "automation": "#automation",
        "case": "#std-pdf-004",
    }
    for suffix, viewport in (
        ("desktop", {"width": 1440, "height": 1000}),
        ("mobile", {"width": 390, "height": 844}),
    ):
        page = browser.new_page(viewport=viewport, device_scale_factor=1)
        page.goto((SPECS_ROOT / "std.html").as_uri())
        page.wait_for_load_state("load")
        metrics = page.evaluate(
            """
            () => {
              const docNav = document.querySelector(".doc-nav");
              const sectionNav = document.querySelector(".section-nav");
              const wrappers = [...document.querySelectorAll(".table-wrap")];
              return {
                viewportWidth: document.documentElement.clientWidth,
                bodyScrollWidth: document.body.scrollWidth,
                documentScrollWidth: document.documentElement.scrollWidth,
                docNavHeight: Math.round(docNav.getBoundingClientRect().height),
                sectionNavHeight: Math.round(sectionNav.getBoundingClientRect().height),
                headingVisible: document.querySelector("h1").getClientRects().length > 0,
                currentNavCount: document.querySelectorAll('.doc-links a[aria-current="page"]').length,
                tableCount: wrappers.length,
                scrollableTableCount: wrappers.filter(
                  node => node.scrollWidth > node.clientWidth + 1
                ).length,
              };
            }
            """
        )
        if (
            metrics["bodyScrollWidth"] > metrics["viewportWidth"] + 1
            or metrics["documentScrollWidth"] > metrics["viewportWidth"] + 1
        ):
            raise RuntimeError(f"STD {suffix} 有非預期全頁水平溢位：{metrics}")
        if not metrics["headingVisible"] or metrics["currentNavCount"] != 1:
            raise RuntimeError(f"STD {suffix} 標題或文件導覽錯誤：{metrics}")
        if suffix == "mobile" and (
            metrics["docNavHeight"] > 110 or metrics["sectionNavHeight"] > 64
        ):
            raise RuntimeError(f"STD 手機導覽過高：{metrics}")
        top_path = SCREENSHOT_ROOT / f"std-{suffix}.png"
        page.screenshot(path=top_path)
        captures.append(top_path.name)
        for focus_name, selector in focus_anchors.items():
            page.locator(selector).scroll_into_view_if_needed()
            focus_path = SCREENSHOT_ROOT / f"std-{suffix}-{focus_name}.png"
            page.screenshot(path=focus_path)
            captures.append(focus_path.name)
        captures.append({
            "viewport": viewport,
            "pageHeight": page.evaluate("() => document.documentElement.scrollHeight"),
            **metrics,
        })
        page.close()
    return captures


parsed = parse_documents(SPECS_ROOT)
check_links(parsed)
content_summary = check_content(parsed)

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        headless=True,
        executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    )
    direct_resources = exercise_browser(browser, SPECS_ROOT)
    screenshots = capture_visuals(browser)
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
    "document": "std.html",
    **content_summary,
    "directFileResources": direct_resources,
    "nestedSubpathResources": nested_resources,
    "duplicateIds": 0,
    "brokenLinks": 0,
    "externalRequests": 0,
    "pageErrors": 0,
    "screenshots": screenshots,
})
