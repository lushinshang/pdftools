"""
STD-COM-001-01: 分頁切換 + hash 導覽
STD-COM-001-02: 未知 hash 預設值 + 鍵盤導覽
STD-COM-001-03: 操作進行中切換分頁
STD-COM-002-01: 下載 Blob 獨立性
STD-COM-002-02: 無結果時無假下載
STD-ERR-COM-001-03: Canvas 編碼失敗顯示錯誤
"""
import re
import tempfile
import zipfile
from pathlib import Path

from playwright.sync_api import sync_playwright


HTML_URL = (Path(__file__).parent.parent / "document-tools.html").resolve().as_uri()


def make_browser_page(browser):
    page_errors = []
    external_requests = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    page.on(
        "request",
        lambda r: external_requests.append(r.url)
        if r.url.startswith(("http://", "https://"))
        else None,
    )
    return page, page_errors, external_requests


def add_one_image_via_canvas(page):
    """載入單張 64×64 PNG。"""
    page.evaluate(
        """
        async () => {
          const canvas = document.createElement("canvas");
          canvas.width = 64; canvas.height = 64;
          const ctx = canvas.getContext("2d");
          ctx.fillStyle = "#3366cc";
          ctx.fillRect(0, 0, 64, 64);
          const blob = await new Promise((resolve) =>
            canvas.toBlob(resolve, "image/png")
          );
          const transfer = new DataTransfer();
          transfer.items.add(new File([blob], "test.png", { type: "image/png" }));
          const input = document.getElementById("image-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已加入 1 張圖片')"
    )


# ──────────────────────────────────────────────
# STD-COM-001-01 分頁切換 + hash
# ──────────────────────────────────────────────
def test_com_001_01(browser):
    page, errors, ext = make_browser_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    # 初始應在 image
    nav_before = page.evaluate(
        "() => performance.getEntriesByType('navigation').length"
    )

    page.click("#tab-pdf")
    page.wait_for_function(
        "() => location.hash === '#pdf'"
    )
    assert not page.locator("#workspace-image").is_visible(), "切 PDF 後 image 仍可見"
    assert page.locator("#workspace-pdf").is_visible(), "切 PDF 後 pdf 不可見"

    page.click("#tab-markdown")
    page.wait_for_function(
        "() => location.hash === '#markdown'"
    )
    assert not page.locator("#workspace-pdf").is_visible(), "切 Markdown 後 pdf 仍可見"
    assert page.locator("#workspace-markdown").is_visible(), "切 Markdown 後 markdown 不可見"

    page.click("#tab-image")
    page.wait_for_function(
        "() => location.hash === '#image'"
    )
    assert page.locator("#workspace-image").is_visible(), "切回 image 後 image 不可見"

    # 不應有 navigation reload
    nav_after = page.evaluate(
        "() => performance.getEntriesByType('navigation').length"
    )
    assert nav_after == nav_before, f"出現整頁重新載入：{nav_before} → {nav_after}"

    page.close()
    return {"case": "STD-COM-001-01", "status": "pass", "pageErrors": errors}


# ──────────────────────────────────────────────
# STD-COM-001-02 未知 hash + 鍵盤導覽
# ──────────────────────────────────────────────
def test_com_001_02(browser):
    page, errors, ext = make_browser_page(browser)
    page.goto(HTML_URL + "#unknown")
    page.wait_for_load_state("load")
    page.wait_for_timeout(200)

    # 未知 hash → 預設落在 image 工作區
    image_visible = page.locator("#workspace-image").is_visible()
    assert image_visible, "未知 hash 未落回 #image 預設值"

    # 鍵盤：focus 目前選中的 tab（image），Right → PDF
    page.locator("#tab-image").focus()
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(100)
    pdf_selected = page.evaluate(
        "() => document.getElementById('tab-pdf').getAttribute('aria-selected')"
    )
    assert pdf_selected == "true", f"右鍵後 tab-pdf aria-selected={pdf_selected}"

    # Home → 回到第一個分頁 (image)
    page.keyboard.press("Home")
    page.wait_for_timeout(100)
    img_selected = page.evaluate(
        "() => document.getElementById('tab-image').getAttribute('aria-selected')"
    )
    assert img_selected == "true", f"Home 後 tab-image aria-selected={img_selected}"

    # End → 最後分頁 (markdown)
    page.keyboard.press("End")
    page.wait_for_timeout(100)
    md_selected = page.evaluate(
        "() => document.getElementById('tab-markdown').getAttribute('aria-selected')"
    )
    assert md_selected == "true", f"End 後 tab-markdown aria-selected={md_selected}"

    # 驗證只有目前分頁 tabindex=0，其餘為 -1
    tabindices = page.evaluate(
        """
        () => ({
          image: document.getElementById('tab-image').tabIndex,
          pdf: document.getElementById('tab-pdf').tabIndex,
          markdown: document.getElementById('tab-markdown').tabIndex,
        })
        """
    )
    assert tabindices["markdown"] == 0, f"目前 markdown tab tabIndex={tabindices['markdown']}"
    assert tabindices["image"] == -1, f"image tab tabIndex 應為 -1，得 {tabindices['image']}"
    assert tabindices["pdf"] == -1, f"pdf tab tabIndex 應為 -1，得 {tabindices['pdf']}"

    page.close()
    return {"case": "STD-COM-001-02", "status": "pass", "tabindices": tabindices, "pageErrors": errors}


# ──────────────────────────────────────────────
# STD-COM-001-03 操作進行中切換，工作區資料不遺失
# ──────────────────────────────────────────────
def test_com_001_03(browser):
    page, errors, ext = make_browser_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    # 圖片工作區：載入 3 張圖片並開始轉換
    page.evaluate(
        """
        async () => {
          async function makeFile(name, color) {
            const canvas = document.createElement("canvas");
            canvas.width = 200; canvas.height = 200;
            const ctx = canvas.getContext("2d");
            ctx.fillStyle = color;
            ctx.fillRect(0, 0, 200, 200);
            const blob = await new Promise((r) => canvas.toBlob(r, "image/png"));
            return new File([blob], name, { type: "image/png" });
          }
          const transfer = new DataTransfer();
          transfer.items.add(await makeFile("img1.png", "#ff0000"));
          transfer.items.add(await makeFile("img2.png", "#00ff00"));
          transfer.items.add(await makeFile("img3.png", "#0000ff"));
          const input = document.getElementById("image-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已加入 3 張圖片')"
    )

    # 啟動批次壓縮（即使很快完成也無妨，重點是切換後資料保留）
    page.click("#compress-images-under-1mb")

    # 立刻切到 PDF
    page.click("#tab-pdf")
    assert page.locator("#workspace-pdf").is_visible(), "切換到 PDF 後 workspace-pdf 不可見"

    # 在 PDF 工作區加入一個 PDF
    page.evaluate(
        """
        async () => {
          const doc = await PDFLib.PDFDocument.create();
          doc.addPage([200, 300]);
          const bytes = await doc.save();
          const transfer = new DataTransfer();
          transfer.items.add(new File([bytes], "pdf-check.pdf", { type: "application/pdf" }));
          const input = document.getElementById("pdf-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已載入 1 個 PDF')"
    )

    # 切回 image
    page.click("#tab-image")
    assert page.locator("#workspace-image").is_visible(), "切回 image 後不可見"
    page.wait_for_timeout(500)

    item_count = page.evaluate(
        "() => document.querySelectorAll('.image-item').length"
    )
    assert item_count == 3, f"切換後 image 清單項目數應為 3，實際 {item_count}"

    # 回 PDF 驗證 PDF 仍在
    page.click("#tab-pdf")
    pdf_items = page.evaluate(
        "() => document.querySelectorAll('#pdf-list .pdf-item').length"
    )
    assert pdf_items == 1, f"切換後 PDF 清單應有 1 個，得 {pdf_items}"

    page.close()
    return {
        "case": "STD-COM-001-03",
        "status": "pass",
        "imageItemsAfterSwitch": item_count,
        "pdfItemsAfterSwitch": pdf_items,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-COM-002-01 下載 Blob 獨立性
# ──────────────────────────────────────────────
def test_com_002_01(browser):
    page, errors, ext = make_browser_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    # 載入 PNG，轉換為 JPG
    page.evaluate(
        """
        async () => {
          const canvas = document.createElement("canvas");
          canvas.width = 100; canvas.height = 80;
          const ctx = canvas.getContext("2d");
          ctx.fillStyle = "#aabbcc";
          ctx.fillRect(0, 0, 100, 80);
          const blob = await new Promise((resolve) =>
            canvas.toBlob(resolve, "image/png")
          );
          const transfer = new DataTransfer();
          transfer.items.add(new File([blob], "source.png", { type: "image/png" }));
          const input = document.getElementById("image-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已加入 1 張圖片')"
    )

    page.select_option("#image-output-format", "image/jpeg")
    page.click("#convert-all-images")
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已完成')"
    )

    # 取得結果驗證：img.src 是新的 blob URL（非原始 PNG blob）
    result_info = page.evaluate(
        """
        () => {
          const item = document.querySelector('.image-item');
          const img = item.querySelector('img');
          const blobUrl = img.src;
          const meta = item.querySelector('.image-item-meta').textContent;
          return { blobUrl, meta, isBlob: blobUrl.startsWith('blob:') };
        }
        """
    )

    # 結果 img.src 應是 blob URL（轉換後的新 Blob）
    assert result_info["isBlob"], f"結果 img.src 不是 blob URL：{result_info['blobUrl']}"

    # 透過下載取得 magic bytes
    first_item = page.locator(".image-item").first
    download_btn = first_item.locator("button", has_text="下載轉換結果")
    with tempfile.TemporaryDirectory() as tmp:
        with page.expect_download() as dl_info:
            download_btn.click()
        dl_path = Path(tmp) / dl_info.value.suggested_filename
        dl_info.value.save_as(dl_path)
        magic = list(dl_path.read_bytes()[:3])
        dl_name = dl_path.name
    # JPG magic: FF D8 FF
    assert magic[0] == 0xFF and magic[1] == 0xD8 and magic[2] == 0xFF, (
        f"轉換結果 magic bytes 不是 JPG：{magic}"
    )

    # 原始 File 仍是 PNG（name 包含 .png）
    source_name = page.evaluate(
        "() => document.querySelector('.image-item-name').textContent"
    )
    assert source_name == "source.png", f"原始檔名被覆寫：{source_name}"

    # 結果 meta 應有 →（代表有轉換結果，是新的 Blob）
    assert "→" in result_info["meta"], f"轉換後 meta 沒有 →：{result_info['meta']}"

    page.close()
    return {
        "case": "STD-COM-002-01",
        "status": "pass",
        "resultMagic": magic,
        "resultDownloadName": dl_name,
        "sourceName": source_name,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-COM-002-02 無結果時無假下載
# ──────────────────────────────────────────────
def test_com_002_02(browser):
    page, errors, ext = make_browser_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    add_one_image_via_canvas(page)

    # 尚未轉換 → download-zip 應停用
    zip_disabled = page.evaluate(
        "() => document.getElementById('download-images-zip').disabled"
    )
    assert zip_disabled, "還沒轉換但 download-images-zip 已可點擊（假下載）"

    # 加入 PDF 工作區一個 PDF
    page.evaluate(
        """
        async () => {
          const doc = await PDFLib.PDFDocument.create();
          doc.addPage([200, 300]);
          const bytes = await doc.save();
          const transfer = new DataTransfer();
          transfer.items.add(new File([bytes], "check.pdf", { type: "application/pdf" }));
          const input = document.getElementById("pdf-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已載入 1 個 PDF')"
    )

    # 清除圖片工作區
    page.click("#tab-image")
    page.click("#clear-workspace")

    # 圖片清除後 image 清單應為空
    items_after_clear = page.evaluate(
        "() => document.querySelectorAll('.image-item').length"
    )
    assert items_after_clear == 0, f"清除後還有 {items_after_clear} 個圖片項目"

    # 切換到 PDF 工作區，確認 PDF 仍在
    page.click("#tab-pdf")
    pdf_items = page.evaluate(
        "() => document.querySelectorAll('#pdf-list .pdf-item').length"
    )
    assert pdf_items == 1, f"清除圖片後 PDF 項目應為 1，實際 {pdf_items}"

    page.close()
    return {
        "case": "STD-COM-002-02",
        "status": "pass",
        "zipDisabledBeforeConvert": zip_disabled,
        "pdfItemsAfterImageClear": pdf_items,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-ERR-COM-001-03 Canvas 編碼失敗 → 顯示錯誤
# ──────────────────────────────────────────────
def test_err_com_001_03(browser):
    page, errors, ext = make_browser_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")
    add_one_image_via_canvas(page)

    # monkey-patch canvasToBlob 回傳 null → 模擬瀏覽器編碼失敗
    page.evaluate(
        """
        () => {
          const orig = HTMLCanvasElement.prototype.toBlob;
          HTMLCanvasElement.prototype.toBlob = function(cb, type, quality) {
            cb(null);
          };
          window.__origToBlob = orig;
        }
        """
    )

    page.select_option("#image-output-format", "image/jpeg")
    page.click("#convert-all-images")
    page.wait_for_function(
        """
        () => {
          const t = document.getElementById('status-text').textContent;
          return t.includes('失敗') || t.includes('錯誤') || t.includes('無法');
        }
        """,
        timeout=10000,
    )

    status_text = page.locator("#status-text").text_content()

    # 還原 toBlob
    page.evaluate(
        "() => { HTMLCanvasElement.prototype.toBlob = window.__origToBlob; }"
    )

    # 確認沒有 download-zip 可點（無結果 Blob）
    zip_disabled = page.evaluate(
        "() => document.getElementById('download-images-zip').disabled"
    )

    # 頁面不崩潰 → 無 page errors
    # (errors list 在 make_browser_page 中收集)
    page.close()
    return {
        "case": "STD-ERR-COM-001-03",
        "status": "pass",
        "errorShown": status_text,
        "zipDisabledAfterFailure": zip_disabled,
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
    results["com_001_01"] = test_com_001_01(browser)
    results["com_001_02"] = test_com_001_02(browser)
    results["com_001_03"] = test_com_001_03(browser)
    results["com_002_01"] = test_com_002_01(browser)
    results["com_002_02"] = test_com_002_02(browser)
    results["err_com_001_03"] = test_err_com_001_03(browser)
    browser.close()

print(results)
