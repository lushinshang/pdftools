from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlparse

from playwright.sync_api import sync_playwright


PROJECT_ROOT = Path(__file__).parent.parent.resolve()
SPECS_ROOT = PROJECT_ROOT / "specs"
SCREENSHOT_ROOT = PROJECT_ROOT / "qa/stp"
DOCUMENT_NAMES = ("prd.html", "srs.html", "sdd.html", "stp.html", "std.html", "str.html")
OFFICIAL_REFERENCE_HOSTS = {
    "www.iso.org",
    "www.nist.gov",
    "owasp.org",
    "genai.owasp.org",
    "github.com",
    "attack.mitre.org",
    "atlas.mitre.org",
}
REQUIRED_STP_IDS = {
    "control", "scope", "references", "governance", "environment", "strategy",
    "ai-strategy", "criteria", "cases", "traceability",
    "stp-ai-config-001", "stp-ai-rag-001", "stp-ai-quality-001",
    "stp-ai-consist-001", "stp-ai-sec-001", "stp-ai-priv-001",
    "stp-ai-safety-001", "stp-ai-resilience-001",
    "tc-ai-prompt-injection-001", "tc-ai-data-leakage-001",
    "tc-ai-failover-001", "tc-current-markdown-001",
    "tc-current-pdf-range-001", "tc-current-privacy-001",
}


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
    stp = parsed["stp.html"]
    if "default-src 'none'" not in stp["csp"] or "connect-src 'none'" not in stp["csp"]:
        raise RuntimeError(f"STP CSP 不完整：{stp['csp']}")
    missing = sorted(REQUIRED_STP_IDS - stp["ids"])
    if missing:
        raise RuntimeError(f"STP 缺少必要 ID：{missing}")
    if "/Users/" in stp["text"] or "\\Users\\" in stp["text"]:
        raise RuntimeError("STP 可見來源含本機絕對路徑。")
    return parsed


def check_links(parsed):
    broken = []
    remote_links = []
    for href in parsed["stp.html"]["links"]:
        if href.startswith(("http://", "https://")):
            host = urlparse(href).hostname
            remote_links.append(href)
            if host not in OFFICIAL_REFERENCE_HOSTS:
                broken.append(f"非核准官方參考網域：{href}")
            continue
        target, separator, fragment = href.partition("#")
        target_name = target or "stp.html"
        if target_name not in parsed:
            broken.append(f"文件不存在：{href}")
            continue
        if separator and fragment and unquote(fragment) not in parsed[target_name]["ids"]:
            broken.append(f"anchor 不存在：{href}")
    if broken:
        raise RuntimeError("STP 連結錯誤：" + "；".join(broken))
    return remote_links


def check_content(parsed):
    text = parsed["stp.html"]["text"]
    trace_rows = len(re.findall(r'<tr><td><a href="prd\.html#prd-', text))
    if trace_rows != 23:
        raise RuntimeError(f"STP 現行需求追溯應為 23 列，實際 {trace_rows}。")
    required_terms = (
        "現行產品是純前端、單一離線 HTML",
        "ISO/IEC TR 29119-11",
        "NIST AI RMF 1.0",
        "OWASP Top 10 for LLM Applications",
        "MITRE ATLAS",
        "Temperature 0",
        "Top-P 1",
        "Golden Dataset",
        "Context relevance",
        "Groundedness／Faithfulness",
        "Answer relevance",
        "Prompt Injection",
        "敏感資料與跨租戶洩漏",
        "TTFT",
        "Rate Limiting",
        "Failover",
        "點估計 ≥ 95%",
        "觀察值 100%",
        "95% 信賴區間",
    )
    missing_terms = [term for term in required_terms if term not in text]
    if missing_terms:
        raise RuntimeError(f"STP 缺少必要內容：{missing_terms}")
    for case_id in (
        "tc-ai-prompt-injection-001",
        "tc-ai-data-leakage-001",
        "tc-ai-failover-001",
    ):
        case = re.search(
            rf'<article class="card" id="{case_id}".*?</article>',
            text,
            flags=re.DOTALL,
        )
        if not case:
            raise RuntimeError(f"缺少 AI 案例：{case_id}")
        for field in ("前置條件", "輸入資料", "測試步驟", "預期結果", "證據", "追溯"):
            if field not in case.group(0):
                raise RuntimeError(f"{case_id} 缺少欄位：{field}")
    return trace_rows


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
    page.goto((root / "stp.html").resolve().as_uri())
    page.wait_for_load_state("load")
    if page.locator('nav[aria-label="規格文件導覽"]').count() != 1:
        raise RuntimeError("STP 缺少文件導覽。")
    if page.locator('.doc-links a[aria-current="page"]').inner_text() != "STP 測試計畫":
        raise RuntimeError("STP 目前文件標記錯誤。")
    page.click('a[href="#stp-ai-sec-001"]')
    page.wait_for_url(re.compile(r"stp\.html#stp-ai-sec-001$"))
    if not page.locator("#stp-ai-sec-001").is_visible():
        raise RuntimeError("STP 內部 AI 安全連結未到達。")
    page.click('a[href="prd.html#prd-fr-md-002"]')
    page.wait_for_url(re.compile(r"prd\.html#prd-fr-md-002$"))
    if not page.locator("#prd-fr-md-002").is_visible():
        raise RuntimeError("STP → PRD 連結未到達。")
    page.goto((root / "stp.html").resolve().as_uri() + "#traceability")
    page.click('a[href="srs.html#srs-fr-pdf-004"]')
    page.wait_for_url(re.compile(r"srs\.html#srs-fr-pdf-004$"))
    if not page.locator("#srs-fr-pdf-004").is_visible():
        raise RuntimeError("STP → SRS 連結未到達。")
    page.goto((root / "stp.html").resolve().as_uri() + "#traceability")
    page.click('a[href="sdd.html#sdd-cmp-pdf-compress-001"]')
    page.wait_for_url(re.compile(r"sdd\.html#sdd-cmp-pdf-compress-001$"))
    if not page.locator("#sdd-cmp-pdf-compress-001").is_visible():
        raise RuntimeError("STP → SDD 連結未到達。")
    page.goto((root / "stp.html").resolve().as_uri())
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
        "ai": "#stp-ai-sec-001",
        "case": "#tc-ai-prompt-injection-001",
    }
    for suffix, viewport in (
        ("desktop", {"width": 1440, "height": 1000}),
        ("mobile", {"width": 390, "height": 844}),
    ):
        page = browser.new_page(viewport=viewport, device_scale_factor=1)
        page.goto((SPECS_ROOT / "stp.html").as_uri())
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
            raise RuntimeError(f"STP {suffix} 有非預期全頁水平溢位：{metrics}")
        if not metrics["headingVisible"] or metrics["currentNavCount"] != 1:
            raise RuntimeError(f"STP {suffix} 標題或文件導覽錯誤：{metrics}")
        if suffix == "mobile" and (
            metrics["docNavHeight"] > 110 or metrics["sectionNavHeight"] > 64
        ):
            raise RuntimeError(f"STP 手機導覽過高：{metrics}")
        top_path = SCREENSHOT_ROOT / f"stp-{suffix}.png"
        page.screenshot(path=top_path)
        captures.append(top_path.name)
        for focus_name, selector in focus_anchors.items():
            page.locator(selector).scroll_into_view_if_needed()
            focus_path = SCREENSHOT_ROOT / f"stp-{suffix}-{focus_name}.png"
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
official_links = check_links(parsed)
trace_rows = check_content(parsed)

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
    "document": "stp.html",
    "traceRows": trace_rows,
    "officialReferenceLinks": len(official_links),
    "directFileResources": direct_resources,
    "nestedSubpathResources": nested_resources,
    "duplicateIds": 0,
    "brokenLinks": 0,
    "externalRequests": 0,
    "pageErrors": 0,
    "screenshots": screenshots,
})
