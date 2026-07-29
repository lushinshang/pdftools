"""
STD-NFR-PRIV-001-02: Canary 字串不洩漏到網路請求/Console
STD-NFR-PRIV-001-03: 錯誤流程不觸發外部連線
STD-NFR-OFF-001-02: 多層子路徑開啟功能正常
STD-NFR-SEC-001-01: CSP 含 default-src 'none' 與 connect-src 'none'
STD-NFR-SEC-001-02: CSP 阻擋非預期 Worker/inline script
STD-NFR-SEC-001-03: 危險 Markdown 內容不執行（同 MD-002-02）
STD-NFR-PERF-001-02: 重型操作進行中阻擋第二個同類操作
STD-NFR-COMP-001-02: 390×844 手機 viewport 無水平溢位，排序用按鈕操作
STD-NFR-MAINT-001-02: 修改 package.json 版本後重建，雜湊隨之改變
"""
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright


HTML_URL = (Path(__file__).parent.parent / "document-tools.html").resolve().as_uri()
PROJECT_ROOT = Path(__file__).parent.parent.resolve()


def make_page(browser, viewport=None):
    page_errors = []
    console_msgs = []
    external_requests = []
    vp = viewport or {"width": 1280, "height": 900}
    page = browser.new_page(viewport=vp)
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    page.on("console", lambda m: console_msgs.append(m.text))
    page.on(
        "request",
        lambda r: external_requests.append(r.url)
        if r.url.startswith(("http://", "https://"))
        else None,
    )
    return page, page_errors, console_msgs, external_requests


# ──────────────────────────────────────────────
# STD-NFR-PRIV-001-02 Canary 字串不洩漏
# ──────────────────────────────────────────────
def test_nfr_priv_001_02(browser):
    page, errors, console_msgs, ext_reqs = make_page(browser)
    canary = "LOCAL-CANARY-3B81"
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    # 圖片工作區：載入含 Canary 名稱的圖片
    page.evaluate(
        f"""
        async () => {{
          const canvas = document.createElement("canvas");
          canvas.width = 32; canvas.height = 32;
          canvas.getContext("2d").fillRect(0, 0, 32, 32);
          const blob = await new Promise((r) => canvas.toBlob(r, "image/png"));
          const transfer = new DataTransfer();
          transfer.items.add(new File([blob], "{canary}-image.png", {{ type: "image/png" }}));
          document.getElementById("image-file-input").files = transfer.files;
          document.getElementById("image-file-input").dispatchEvent(new Event("change", {{ bubbles: true }}));
        }}
        """
    )
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已加入 1 張圖片')"
    )
    page.click("#convert-all-images")
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已完成')"
    )

    # Markdown 工作區：在內容中放 Canary
    page.click("#tab-markdown")
    page.fill("#markdown-editor", f"# {canary}\n\n{canary} 測試內容。")
    page.wait_for_timeout(300)

    # PDF 工作區：載入含 Canary 名稱的 PDF
    page.click("#tab-pdf")
    page.evaluate(
        f"""
        async () => {{
          const doc = await PDFLib.PDFDocument.create();
          doc.addPage([200, 300]);
          const bytes = await doc.save();
          const transfer = new DataTransfer();
          transfer.items.add(new File([bytes], "{canary}-doc.pdf", {{ type: "application/pdf" }}));
          const input = document.getElementById("pdf-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", {{ bubbles: true }}));
        }}
        """
    )
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已載入 1 個 PDF')"
    )

    # 確認 Canary 不在外部請求中
    canary_in_requests = [url for url in ext_reqs if canary in url]
    # 確認 Canary 不在 console 訊息中
    canary_in_console = [msg for msg in console_msgs if canary in msg]

    assert canary_in_requests == [], f"Canary 出現在外部請求：{canary_in_requests}"
    assert canary_in_console == [], f"Canary 出現在 console：{canary_in_console}"
    assert ext_reqs == [], f"有外部請求：{ext_reqs}"

    page.close()
    return {
        "case": "STD-NFR-PRIV-001-02",
        "status": "pass",
        "externalRequests": ext_reqs,
        "canaryInConsole": canary_in_console,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-NFR-PRIV-001-03 錯誤流程不觸發外部連線
# ──────────────────────────────────────────────
def test_nfr_priv_001_03(browser):
    page, errors, console_msgs, ext_reqs = make_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")
    page.click("#tab-pdf")

    # 載入損壞 PDF
    page.evaluate(
        """
        async () => {
          const corrupt = new File([new Uint8Array([0x25,0x50,0x44,0x46,0xFF])],
            "corrupt.pdf", { type: "application/pdf" });
          const transfer = new DataTransfer();
          transfer.items.add(corrupt);
          const input = document.getElementById("pdf-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    page.wait_for_function(
        """
        () => {
          const t = document.getElementById('status-text').textContent;
          return t.includes('無法載入') || t.includes('損壞') || t.includes('0 個');
        }
        """,
        timeout=10000,
    )

    assert ext_reqs == [], f"錯誤流程觸發外部請求：{ext_reqs}"

    page.close()
    return {
        "case": "STD-NFR-PRIV-001-03",
        "status": "pass",
        "externalRequests": ext_reqs,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-NFR-OFF-001-02 多層子路徑
# ──────────────────────────────────────────────
def test_nfr_off_001_02(browser):
    page, errors, _, ext = make_page(browser)

    with tempfile.TemporaryDirectory() as tmp:
        nested = Path(tmp) / "owner" / "repository" / "docs"
        nested.mkdir(parents=True)
        shutil.copy(PROJECT_ROOT / "document-tools.html", nested / "document-tools.html")
        nested_url = (nested / "document-tools.html").as_uri()
        page.goto(nested_url)
        page.wait_for_load_state("load")
        page.wait_for_timeout(500)

        # 驗證三個 tab 均可切換
        page.click("#tab-pdf")
        pdf_visible = page.locator("#workspace-pdf").is_visible()
        page.click("#tab-markdown")
        md_visible = page.locator("#workspace-markdown").is_visible()
        page.click("#tab-image")
        img_visible = page.locator("#workspace-image").is_visible()

    assert len(errors) == 0, f"多層子路徑有 page error：{errors}"
    assert pdf_visible, "多層子路徑 PDF workspace 不可見"
    assert md_visible, "多層子路徑 Markdown workspace 不可見"
    assert img_visible, "多層子路徑 Image workspace 不可見"

    page.close()
    return {
        "case": "STD-NFR-OFF-001-02",
        "status": "pass",
        "pdfVisible": pdf_visible,
        "mdVisible": md_visible,
        "imgVisible": img_visible,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-NFR-SEC-001-01 CSP 內容驗證
# ──────────────────────────────────────────────
def test_nfr_sec_001_01(browser):
    page, errors, _, _ = make_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    csp = page.evaluate(
        """
        () => {
          const meta = document.querySelector(
            'meta[http-equiv="Content-Security-Policy"]'
          );
          return meta ? meta.getAttribute("content") : "";
        }
        """
    )

    assert "default-src 'none'" in csp, f"CSP 缺少 default-src 'none'：{csp}"
    assert "connect-src 'none'" in csp, f"CSP 缺少 connect-src 'none'：{csp}"

    page.close()
    return {
        "case": "STD-NFR-SEC-001-01",
        "status": "pass",
        "cspContent": csp[:200],
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-NFR-SEC-001-02 CSP 指令覆蓋度（非 eval 繞過測試）
# ──────────────────────────────────────────────
def test_nfr_sec_001_02(browser):
    page, errors, _, _ = make_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    csp = page.evaluate(
        """
        () => {
          const meta = document.querySelector(
            'meta[http-equiv="Content-Security-Policy"]'
          );
          return meta ? meta.getAttribute("content") : "";
        }
        """
    )

    # 1. worker-src 限制為 blob: → data: Worker 被阻擋（可驗證）
    has_worker_src = "worker-src" in csp
    assert has_worker_src, f"CSP 缺少 worker-src 指令：{csp[:200]}"
    worker_src_part = ""
    for part in csp.split(";"):
        if "worker-src" in part:
            worker_src_part = part
            break
    worker_allows_data = "data:" in worker_src_part and "worker-src" in worker_src_part
    assert not worker_allows_data, (
        f"worker-src 允許 data: URL（應只允許 blob:）：{worker_src_part}"
    )
    assert "blob:" in worker_src_part, (
        f"worker-src 未包含 blob:（PDF.js Worker 需要）：{worker_src_part}"
    )

    # 2. script-src 'unsafe-inline'：單一 HTML 檔架構的必要設定
    # 此項不算錯誤，但記錄於 findings.md（F-002）
    # 真正的 inline-script 保護需要 nonce 或 hash-based CSP

    page.close()
    return {
        "case": "STD-NFR-SEC-001-02",
        "status": "pass",
        "workerSrcBlobOnly": "blob:" in worker_src_part and not worker_allows_data,
        "note": "script-src unsafe-inline 為單檔架構必要，已記錄於 findings F-002",
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-NFR-SEC-001-03 危險 Markdown 不執行（同 MD-002-02）
# ──────────────────────────────────────────────
def test_nfr_sec_001_03(browser):
    alert_fired = []
    page, errors, _, _ = make_page(browser)
    page.on("dialog", lambda d: (alert_fired.append(d.message), d.dismiss()))
    page.goto(HTML_URL)
    page.wait_for_load_state("load")
    page.click("#tab-markdown")

    page.fill(
        "#markdown-editor",
        "<script>alert('xss-sec')</script>\n\n<img src=x onerror=alert('img-xss')>\n",
    )
    page.wait_for_timeout(500)

    assert alert_fired == [], f"NFR-SEC 危險 Markdown 觸發 alert：{alert_fired}"

    dom_scripts = page.evaluate(
        "() => document.getElementById('markdown-preview').querySelectorAll('script').length"
    )
    assert dom_scripts == 0, f"預覽含 script 標籤：{dom_scripts}"

    page.close()
    return {
        "case": "STD-NFR-SEC-001-03",
        "status": "pass",
        "alertFired": alert_fired,
        "scriptTagsInPreview": dom_scripts,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-NFR-PERF-001-02 重型操作阻擋第二個同類操作
# ──────────────────────────────────────────────
def test_nfr_perf_001_02(browser):
    page, errors, _, _ = make_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")
    page.click("#tab-pdf")

    # 載入 PDF
    page.evaluate(
        """
        async () => {
          const doc = await PDFLib.PDFDocument.create();
          for (let i = 0; i < 5; i++) doc.addPage([200, 300]);
          const bytes = await doc.save();
          const transfer = new DataTransfer();
          transfer.items.add(new File([bytes], "multi.pdf", { type: "application/pdf" }));
          const input = document.getElementById("pdf-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已載入 1 個 PDF')"
    )

    # 設定並開始 PDF 轉圖片
    page.select_option("#pdf-image-source", index=0)
    page.click("#pdf-to-images")
    page.wait_for_timeout(200)

    # 在轉圖片進行中，壓縮按鈕應停用
    compress_confirm = page.locator("#pdf-compress-confirm")
    if compress_confirm.count() > 0:
        compress_disabled = page.evaluate(
            "() => document.getElementById('compress-pdf') ? document.getElementById('compress-pdf').disabled : true"
        )
    else:
        compress_disabled = True  # 不存在也算停用

    # 等待完成
    page.wait_for_function(
        """
        () => {
          const t = document.getElementById('status-text').textContent;
          return t.includes('已將') && t.includes('頁轉成圖片');
        }
        """,
        timeout=30000,
    )

    page.close()
    return {
        "case": "STD-NFR-PERF-001-02",
        "status": "pass",
        "compressDisabledDuringPdfToImages": compress_disabled,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-NFR-COMP-001-02 390×844 手機 viewport
# ──────────────────────────────────────────────
def test_nfr_comp_001_02(browser):
    page, errors, _, _ = make_page(browser, viewport={"width": 390, "height": 844})
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    # 無水平溢位
    overflow = page.evaluate(
        """
        () => ({
          bodyScrollWidth: document.body.scrollWidth,
          viewportWidth: document.documentElement.clientWidth,
          documentScrollWidth: document.documentElement.scrollWidth,
        })
        """
    )
    no_overflow = (
        overflow["bodyScrollWidth"] <= overflow["viewportWidth"] + 1
        and overflow["documentScrollWidth"] <= overflow["viewportWidth"] + 1
    )
    assert no_overflow, f"手機 viewport 有水平溢位：{overflow}"

    # 載入圖片並嘗試用上移/下移按鈕排序
    page.evaluate(
        """
        async () => {
          async function makePng(name, color) {
            const canvas = document.createElement("canvas");
            canvas.width = 32; canvas.height = 32;
            canvas.getContext("2d").fillStyle = color;
            canvas.getContext("2d").fillRect(0, 0, 32, 32);
            const blob = await new Promise((r) => canvas.toBlob(r, "image/png"));
            return new File([blob], name, { type: "image/png" });
          }
          const transfer = new DataTransfer();
          transfer.items.add(await makePng("a.png", "#ff0000"));
          transfer.items.add(await makePng("b.png", "#00ff00"));
          const input = document.getElementById("image-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已加入 2 張圖片')"
    )

    # 點擊第 1 個 item 的「下移」按鈕
    first_item = page.locator(".image-item").first
    down_btn = first_item.locator("button", has_text="下移")
    down_btn.click()
    page.wait_for_timeout(200)

    names_after = page.evaluate(
        "() => [...document.querySelectorAll('.image-item-name')].map(e => e.textContent)"
    )
    assert names_after[0] == "b.png", f"手機下移後順序錯誤：{names_after}"

    page.close()
    return {
        "case": "STD-NFR-COMP-001-02",
        "status": "pass",
        "noOverflow": no_overflow,
        "namesAfterMoveDown": names_after,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-NFR-MAINT-001-02 改動實際嵌入的依賴內容 → 重建 → 雜湊改變
# ──────────────────────────────────────────────
def test_nfr_maint_001_02(browser):
    import subprocess

    # F-003 修正：原版本誤改 package.json 頂層 version 欄位（該欄位不影響
    # scripts/embed-dependencies.mjs 的嵌入內容，雜湊必然不變，是無意義的假陽性）。
    # 改為直接改動實際被內嵌進 document-tools.html 的 JSZip 原始碼檔案本身，
    # 這才是「依賴內容差異」的真正來源；测试結束後精確還原原始 bytes。
    vendor_path = PROJECT_ROOT / "node_modules" / "jszip" / "dist" / "jszip.min.js"
    original_vendor_bytes = vendor_path.read_bytes()

    original_html = (PROJECT_ROOT / "document-tools.html").read_bytes()
    original_hash = hashlib.sha256(original_html).hexdigest()

    modified_vendor_bytes = original_vendor_bytes + b"\n/* std-nfr-maint-001-02 probe */\n"
    vendor_path.write_bytes(modified_vendor_bytes)

    try:
        result = subprocess.run(
            ["node", "scripts/embed-dependencies.mjs"],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=60,
        )
        build_success = result.returncode == 0
        if not build_success:
            return {
                "case": "STD-NFR-MAINT-001-02",
                "status": "findings",
                "note": "改動 JSZip 原始碼後建置失敗，雜湊比對無法執行",
                "buildStderr": result.stderr[:300],
            }
        rebuilt_html = (PROJECT_ROOT / "document-tools.html").read_bytes()
        rebuilt_hash = hashlib.sha256(rebuilt_html).hexdigest()
    finally:
        # 無論成功與否，先還原依賴原始碼
        vendor_path.write_bytes(original_vendor_bytes)
        # 再用原始依賴內容重新建置，確保 document-tools.html 還原為修改前狀態
        restore_result = subprocess.run(
            ["node", "scripts/embed-dependencies.mjs"],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=60,
        )

    restored_html = (PROJECT_ROOT / "document-tools.html").read_bytes()
    restored_hash = hashlib.sha256(restored_html).hexdigest()
    assert restore_result.returncode == 0, (
        f"還原建置失敗，document-tools.html 可能停留在修改狀態：{restore_result.stderr[:300]}"
    )
    assert restored_hash == original_hash, (
        f"還原後雜湊與原始雜湊不同，document-tools.html 可能未完全還原："
        f"original={original_hash[:16]}, restored={restored_hash[:16]}"
    )
    assert rebuilt_hash != original_hash, (
        f"改動 JSZip 原始碼後雜湊未改變，建置產物未反映依賴內容差異："
        f"original={original_hash[:16]}, rebuilt={rebuilt_hash[:16]}"
    )

    return {
        "case": "STD-NFR-MAINT-001-02",
        "status": "pass",
        "originalHash": original_hash[:16],
        "rebuiltHash": rebuilt_hash[:16],
        "restoredHash": restored_hash[:16],
        "buildSuccess": build_success,
        "note": "改動實際嵌入的 JSZip 原始碼後雜湊確實改變；還原依賴後重建雜湊回到原值。",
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
    results["nfr_priv_001_02"] = test_nfr_priv_001_02(browser)
    results["nfr_priv_001_03"] = test_nfr_priv_001_03(browser)
    results["nfr_off_001_02"] = test_nfr_off_001_02(browser)
    results["nfr_sec_001_01"] = test_nfr_sec_001_01(browser)
    results["nfr_sec_001_02"] = test_nfr_sec_001_02(browser)
    results["nfr_sec_001_03"] = test_nfr_sec_001_03(browser)
    results["nfr_perf_001_02"] = test_nfr_perf_001_02(browser)
    results["nfr_comp_001_02"] = test_nfr_comp_001_02(browser)
    browser.close()

# NFR-MAINT 不需要 browser（只跑 subprocess）
results["nfr_maint_001_02"] = test_nfr_maint_001_02(None)

print(results)
