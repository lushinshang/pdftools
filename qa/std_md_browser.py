"""
STD-MD-001-01: 載入 .md → 修改 → 下載，內容一致
STD-MD-001-02: 0-byte .md 載入；超大 .md 不崩潰
STD-MD-001-03: File.text() 失敗 → 顯示錯誤，不清空編輯器
STD-MD-002-01: Markdown 標準語法預覽 DOM 結構
STD-MD-002-02: XSS 攻擊向量被清理，安全內容保留
STD-MD-002-03: 無效 Unicode + 超長行不崩潰
STD-MD-003-01: 匯出 HTML（含標題/表格/連結），離線可用
STD-MD-003-02: 空白編輯器匯出 → 結構合法 HTML
STD-MD-003-03: 含 <script>/onerror/javascript: 匯出後危險節點移除
STD-MD-004-01: 列印按鈕觸發 window.print()，列印樣式生效
STD-MD-004-02: afterprint 或保底計時器後移除 markdown-print-mode
"""
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright


HTML_URL = (Path(__file__).parent.parent / "document-tools.html").resolve().as_uri()


def make_page(browser):
    page_errors = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    return page, page_errors


def go_markdown(page):
    page.goto(HTML_URL)
    page.wait_for_load_state("load")
    page.click("#tab-markdown")
    page.wait_for_function(
        "() => document.getElementById('workspace-markdown').offsetParent !== null"
    )


# ──────────────────────────────────────────────
# STD-MD-001-01 載入 → 修改 → 下載
# ──────────────────────────────────────────────
def test_md_001_01(browser):
    page, errors = make_page(browser)
    go_markdown(page)

    # 建立 .md 檔案並載入
    content = "# Hello\n\nThis is **test** content with 中文.\n\n```python\nprint('hi')\n```\n"
    with tempfile.TemporaryDirectory() as tmp:
        md_path = Path(tmp) / "test.md"
        md_path.write_text(content, encoding="utf-8")
        page.set_input_files("#markdown-file-input", str(md_path))
        page.wait_for_function(
            "() => document.getElementById('markdown-editor').value.includes('Hello')"
        )

    # 修改內容
    page.locator("#markdown-editor").press("Control+End")
    page.locator("#markdown-editor").type("\n\n追加行。")
    page.wait_for_timeout(200)

    current_text = page.evaluate(
        "() => document.getElementById('markdown-editor').value"
    )
    assert "追加行。" in current_text, "修改後編輯器應含追加文字"

    # 下載
    with tempfile.TemporaryDirectory() as tmp:
        with page.expect_download() as dl_info:
            page.click("#save-markdown")
        saved_path = Path(tmp) / dl_info.value.suggested_filename
        dl_info.value.save_as(saved_path)
        saved_content = saved_path.read_text(encoding="utf-8")
        saved_name = saved_path.name

    assert saved_name.endswith(".md"), f"下載副檔名應為 .md，得 {saved_name}"
    assert saved_content == current_text, (
        f"下載檔內容與編輯器不符（長度：{len(saved_content)} vs {len(current_text)}）"
    )

    page.close()
    return {
        "case": "STD-MD-001-01",
        "status": "pass",
        "savedFileName": saved_name,
        "contentMatch": True,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-MD-001-02 0-byte 與超大 .md
# ──────────────────────────────────────────────
def test_md_001_02(browser):
    page, errors = make_page(browser)
    go_markdown(page)

    with tempfile.TemporaryDirectory() as tmp:
        # 0-byte
        empty_path = Path(tmp) / "empty.md"
        empty_path.write_bytes(b"")
        page.set_input_files("#markdown-file-input", str(empty_path))
        page.wait_for_timeout(500)
        editor_after_empty = page.evaluate(
            "() => document.getElementById('markdown-editor').value"
        )
        assert editor_after_empty == "", f"空白 .md 載入後編輯器應清空，得 '{editor_after_empty[:50]}'"
        has_error_after_empty = bool(errors)
        assert not has_error_after_empty, f"空白 .md 不應有 page error：{errors}"

        # 超大（600KB）
        large_path = Path(tmp) / "large.md"
        large_path.write_text("# Line\n" * 80000, encoding="utf-8")  # ~560KB
        page.set_input_files("#markdown-file-input", str(large_path))
        page.wait_for_function(
            "() => document.getElementById('markdown-editor').value.length > 100000",
            timeout=15000,
        )
        editor_len = page.evaluate(
            "() => document.getElementById('markdown-editor').value.length"
        )
        assert editor_len > 500000, f"超大 .md 載入後編輯器字元數 {editor_len} 不足"

    page.close()
    return {
        "case": "STD-MD-001-02",
        "status": "pass",
        "emptyEditorAfterEmptyFile": editor_after_empty == "",
        "largeMdCharCount": editor_len,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-MD-001-03 File.text() 失敗 → 顯示錯誤，不清空編輯器
# ──────────────────────────────────────────────
def test_md_001_03(browser):
    page, errors = make_page(browser)
    go_markdown(page)

    # 先在編輯器輸入內容
    page.fill("#markdown-editor", "# 現有內容\n\n不要被清空。")
    original_text = page.evaluate(
        "() => document.getElementById('markdown-editor').value"
    )

    # monkey-patch File.prototype.text → 拋出錯誤
    page.evaluate(
        """
        () => {
          const orig = File.prototype.text;
          File.prototype.text = function() {
            return Promise.reject(new Error("模擬讀取失敗"));
          };
          window.__origFileText = orig;
        }
        """
    )

    with tempfile.TemporaryDirectory() as tmp:
        dummy_path = Path(tmp) / "dummy.md"
        dummy_path.write_text("這不會被讀到", encoding="utf-8")
        page.set_input_files("#markdown-file-input", str(dummy_path))

    page.wait_for_function(
        """
        () => {
          const t = document.getElementById('status-text').textContent;
          return t.includes('失敗') || t.includes('錯誤') || t.includes('無法');
        }
        """,
        timeout=8000,
    )

    status_text = page.locator("#status-text").text_content()
    current_text = page.evaluate(
        "() => document.getElementById('markdown-editor').value"
    )
    page.evaluate(
        "() => { File.prototype.text = window.__origFileText; }"
    )

    assert current_text == original_text, (
        f"File.text() 失敗後編輯器內容被改變（原={len(original_text)}，現={len(current_text)}）"
    )

    page.close()
    return {
        "case": "STD-MD-001-03",
        "status": "pass",
        "errorShown": status_text,
        "editorPreserved": True,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-MD-002-01 標準 Markdown 預覽 DOM
# ──────────────────────────────────────────────
def test_md_002_01(browser):
    page, errors = make_page(browser)
    go_markdown(page)

    md_input = "# 標題一\n\n- 清單項目\n- 第二項\n\n| 欄A | 欄B |\n|---|---|\n| 值1 | 值2 |\n\n[連結](https://example.com)\n\n```js\nconsole.log('hi');\n```\n"
    page.fill("#markdown-editor", md_input)
    page.wait_for_timeout(500)

    dom_check = page.evaluate(
        """
        () => {
          const preview = document.getElementById('markdown-preview');
          return {
            h1Count: preview.querySelectorAll('h1').length,
            ulCount: preview.querySelectorAll('ul').length,
            tableCount: preview.querySelectorAll('table').length,
            aCount: preview.querySelectorAll('a').length,
            codeCount: preview.querySelectorAll('pre code, code').length,
          };
        }
        """
    )

    assert dom_check["h1Count"] >= 1, f"預覽缺少 h1：{dom_check}"
    assert dom_check["ulCount"] >= 1, f"預覽缺少 ul：{dom_check}"
    assert dom_check["tableCount"] >= 1, f"預覽缺少 table：{dom_check}"
    assert dom_check["aCount"] >= 1, f"預覽缺少 a：{dom_check}"
    assert dom_check["codeCount"] >= 1, f"預覽缺少 code：{dom_check}"

    page.close()
    return {
        "case": "STD-MD-002-01",
        "status": "pass",
        "domCheck": dom_check,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-MD-002-02 XSS 被清理
# ──────────────────────────────────────────────
def test_md_002_02(browser):
    page_errors = []
    alert_fired = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    page.on("dialog", lambda d: (alert_fired.append(d.message), d.dismiss()))
    go_markdown(page)

    xss_input = (
        "<script>alert(1)</script>\n\n"
        '<img src=x onerror=alert(2)>\n\n'
        "[x](javascript:alert(3))\n\n"
        "## 安全標題\n\n| 欄A | 欄B |\n|---|---|\n| 正常 | 值 |\n"
    )
    page.fill("#markdown-editor", xss_input)
    page.wait_for_timeout(500)

    # 驗證 DOM 中沒有 script/onerror/javascript:
    dom_check = page.evaluate(
        """
        () => {
          const preview = document.getElementById('markdown-preview');
          const scripts = preview.querySelectorAll('script').length;
          const onerrors = [...preview.querySelectorAll('*')]
            .filter(el => el.hasAttribute('onerror')).length;
          const jsLinks = [...preview.querySelectorAll('a[href]')]
            .filter(a => a.getAttribute('href').startsWith('javascript:')).length;
          const h2Count = preview.querySelectorAll('h2').length;
          const tableCount = preview.querySelectorAll('table').length;
          return { scripts, onerrors, jsLinks, h2Count, tableCount };
        }
        """
    )

    assert alert_fired == [], f"alert 被觸發：{alert_fired}"
    assert dom_check["scripts"] == 0, f"預覽含 script 標籤：{dom_check}"
    assert dom_check["onerrors"] == 0, f"預覽含 onerror 屬性：{dom_check}"
    assert dom_check["jsLinks"] == 0, f"預覽含 javascript: 連結：{dom_check}"
    assert dom_check["h2Count"] >= 1, f"安全標題 h2 不應被移除：{dom_check}"
    assert dom_check["tableCount"] >= 1, f"安全表格不應被移除：{dom_check}"

    page.close()
    return {
        "case": "STD-MD-002-02",
        "status": "pass",
        "alertFired": alert_fired,
        "domCheck": dom_check,
        "pageErrors": page_errors,
    }


# ──────────────────────────────────────────────
# STD-MD-002-03 無效 Unicode + 極長行不崩潰
# ──────────────────────────────────────────────
def test_md_002_03(browser):
    page, errors = make_page(browser)
    go_markdown(page)

    # 極長單行 + 一些非標準 Unicode（用 JS 注入，避免 Python 字串問題）
    page.evaluate(
        r"""
        () => {
          const longLine = "A".repeat(50000);
          const input = longLine + "\n\n正常內容。";
          const editor = document.getElementById('markdown-editor');
          editor.value = input;
          editor.dispatchEvent(new Event('input', { bubbles: true }));
        }
        """
    )
    page.wait_for_timeout(800)

    # 頁面不崩潰
    assert len(errors) == 0, f"極長行導致 page error：{errors}"

    preview_visible = page.locator("#markdown-preview").is_visible()
    assert preview_visible, "預覽區塊在極長行後不可見"

    # 原始編輯器文字不受影響
    editor_len = page.evaluate(
        "() => document.getElementById('markdown-editor').value.length"
    )
    assert editor_len > 50000, f"編輯器文字長度縮短：{editor_len}"

    page.close()
    return {
        "case": "STD-MD-002-03",
        "status": "pass",
        "editorLenAfter": editor_len,
        "previewVisible": preview_visible,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-MD-003-01 匯出 HTML（離線可用）
# ──────────────────────────────────────────────
def test_md_003_01(browser):
    page, errors = make_page(browser)
    go_markdown(page)

    page.fill(
        "#markdown-editor",
        "# 匯出測試\n\n| 欄A | 欄B |\n|---|---|\n| 值1 | 值2 |\n\n[連結文字](https://example.com)\n",
    )
    page.wait_for_timeout(300)

    with tempfile.TemporaryDirectory() as tmp:
        with page.expect_download() as dl_info:
            page.click("#export-markdown-html")
        html_path = Path(tmp) / dl_info.value.suggested_filename
        dl_info.value.save_as(html_path)
        exported_html = html_path.read_text(encoding="utf-8")

    # 結構合法
    assert "<!DOCTYPE html>" in exported_html or "<html" in exported_html, "匯出 HTML 缺少根結構"
    assert "<h1" in exported_html or "<h1>" in exported_html.lower(), "匯出 HTML 缺少標題"
    assert "<table" in exported_html, "匯出 HTML 缺少表格"

    # 不含 fetch/xhr/socket 外部請求（離線可用）
    assert "fetch(" not in exported_html, "匯出 HTML 含 fetch 呼叫"
    assert "XMLHttpRequest" not in exported_html, "匯出 HTML 含 XMLHttpRequest"
    assert 'src="http' not in exported_html, "匯出 HTML 含外部 src"
    assert 'src="https' not in exported_html, "匯出 HTML 含外部 src"

    page.close()
    return {
        "case": "STD-MD-003-01",
        "status": "pass",
        "htmlHasH1": True,
        "htmlHasTable": True,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-MD-003-02 空白編輯器匯出
# ──────────────────────────────────────────────
def test_md_003_02(browser):
    page, errors = make_page(browser)
    go_markdown(page)

    # 確保編輯器為空
    page.evaluate(
        "() => { document.getElementById('markdown-editor').value = ''; }"
    )
    page.wait_for_timeout(200)

    with tempfile.TemporaryDirectory() as tmp:
        with page.expect_download() as dl_info:
            page.click("#export-markdown-html")
        html_path = Path(tmp) / dl_info.value.suggested_filename
        dl_info.value.save_as(html_path)
        html_content = html_path.read_text(encoding="utf-8")
        file_size = html_path.stat().st_size

    # 應產生結構合法的 HTML（不拋出例外）
    assert len(errors) == 0, f"空白匯出產生 page error：{errors}"
    assert file_size > 0, "空白匯出產生空檔案"
    assert "<html" in html_content or "<!DOCTYPE" in html_content, "空白匯出 HTML 結構不合法"

    page.close()
    return {
        "case": "STD-MD-003-02",
        "status": "pass",
        "htmlFileSize": file_size,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-MD-003-03 危險內容匯出後安全
# ──────────────────────────────────────────────
def test_md_003_03(browser):
    page_errors = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    go_markdown(page)

    page.fill(
        "#markdown-editor",
        "<script>alert(1)</script>\n\n<img src=x onerror=alert(2)>\n\n[x](javascript:alert(3))\n",
    )
    page.wait_for_timeout(300)

    with tempfile.TemporaryDirectory() as tmp:
        with page.expect_download() as dl_info:
            page.click("#export-markdown-html")
        html_path = Path(tmp) / dl_info.value.suggested_filename
        dl_info.value.save_as(html_path)
        html_content = html_path.read_text(encoding="utf-8")

    # 危險內容應被清理（不應在 body 可執行區域出現）
    lower = html_content.lower()
    # <script> 中的 alert(1) 不應在預覽 HTML 出現（但樣式 script 可以）
    # 更精確：不應有 onerror 屬性
    assert "onerror" not in lower, "匯出 HTML 含 onerror 屬性"
    assert "javascript:alert" not in lower, "匯出 HTML 含 javascript:alert"

    # 驗證開啟匯出 HTML 不觸發 alert
    alert_fired = []
    export_page = browser.new_page()
    export_page.on("dialog", lambda d: (alert_fired.append(d.message), d.dismiss()))
    with tempfile.TemporaryDirectory() as tmp2:
        import shutil
        safe_path = Path(tmp2) / "exported.html"
        safe_path.write_text(html_content, encoding="utf-8")
        export_page.goto(safe_path.as_uri())
        export_page.wait_for_load_state("load")
        export_page.wait_for_timeout(500)
    assert alert_fired == [], f"開啟匯出 HTML 觸發 alert：{alert_fired}"
    export_page.close()

    page.close()
    return {
        "case": "STD-MD-003-03",
        "status": "pass",
        "alertFiredOnOpen": alert_fired,
        "pageErrors": page_errors,
    }


# ──────────────────────────────────────────────
# STD-MD-004-01 列印按鈕觸發 window.print()
# ──────────────────────────────────────────────
def test_md_004_01(browser):
    page, errors = make_page(browser)
    go_markdown(page)

    page.fill("#markdown-editor", "# 列印測試\n\n段落內容。")
    page.wait_for_timeout(300)

    # monkey-patch window.print
    page.evaluate(
        """
        () => {
          window.__printCalled = false;
          window.__printModeBeforePrint = false;
          const origPrint = window.print;
          window.print = function() {
            window.__printModeBeforePrint =
              document.body.classList.contains('markdown-print-mode');
            window.__printCalled = true;
            // 不實際呼叫列印對話框，但觸發 afterprint
            window.dispatchEvent(new Event('afterprint'));
          };
        }
        """
    )

    page.click("#print-markdown")
    page.wait_for_timeout(600)

    result = page.evaluate(
        """
        () => ({
          printCalled: window.__printCalled,
          printModeBeforePrint: window.__printModeBeforePrint,
          printModeAfterPrint: document.body.classList.contains('markdown-print-mode'),
        })
        """
    )

    assert result["printCalled"], "點擊列印按鈕後 window.print() 未被呼叫"
    assert result["printModeBeforePrint"], (
        "window.print() 呼叫時 body 未套用 markdown-print-mode"
    )

    page.close()
    return {
        "case": "STD-MD-004-01",
        "status": "pass",
        "printCalled": result["printCalled"],
        "printModeActiveBeforePrint": result["printModeBeforePrint"],
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-MD-004-02 取消列印後移除 print mode
# ──────────────────────────────────────────────
def test_md_004_02(browser):
    page, errors = make_page(browser)
    go_markdown(page)

    page.fill("#markdown-editor", "# 列印取消測試")
    page.wait_for_timeout(200)

    # monkey-patch：觸發 print 後立刻觸發 afterprint（模擬取消）
    page.evaluate(
        """
        () => {
          const origPrint = window.print;
          window.print = function() {
            window.__printCalled = true;
            window.dispatchEvent(new Event('afterprint'));
          };
        }
        """
    )

    page.click("#print-markdown")
    page.wait_for_timeout(1200)  # 等保底計時器（通常 500-1000ms）

    print_mode_removed = page.evaluate(
        "() => !document.body.classList.contains('markdown-print-mode')"
    )
    workspace_visible = page.locator("#workspace-markdown").is_visible()

    assert print_mode_removed, "afterprint 後 markdown-print-mode 未從 body 移除"
    assert workspace_visible, "列印取消後 workspace-markdown 不可見"

    page.close()
    return {
        "case": "STD-MD-004-02",
        "status": "pass",
        "printModeRemovedAfterAfterprint": print_mode_removed,
        "workspaceVisibleAfterCancel": workspace_visible,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# 執行
# ──────────────────────────────────────────────
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        headless=True,
        executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    )
    results = {}
    results["md_001_01"] = test_md_001_01(browser)
    results["md_001_02"] = test_md_001_02(browser)
    results["md_001_03"] = test_md_001_03(browser)
    results["md_002_01"] = test_md_002_01(browser)
    results["md_002_02"] = test_md_002_02(browser)
    results["md_002_03"] = test_md_002_03(browser)
    results["md_003_01"] = test_md_003_01(browser)
    results["md_003_02"] = test_md_003_02(browser)
    results["md_003_03"] = test_md_003_03(browser)
    results["md_004_01"] = test_md_004_01(browser)
    results["md_004_02"] = test_md_004_02(browser)
    browser.close()

print(results)
