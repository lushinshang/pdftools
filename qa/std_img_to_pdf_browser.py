"""
STD-IMG-005-01: 調整順序後轉 PDF，頁數與順序正確
STD-IMG-005-02: 依圖片尺寸版面，直式+橫式頁面各自符合比例
STD-IMG-005-03: 空清單時「下載圖片 PDF」停用
"""
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader


HTML_URL = (Path(__file__).parent.parent / "document-tools.html").resolve().as_uri()


def make_page(browser):
    page_errors = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    return page, page_errors


# ──────────────────────────────────────────────
# STD-IMG-005-01 調整順序 + 轉 PDF
# ──────────────────────────────────────────────
def test_img_005_01(browser):
    page, errors = make_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    # 載入 3 張不同顏色圖片（依序 red=1, green=2, blue=3）
    page.evaluate(
        """
        async () => {
          const colors = [
            { name: "img1-red.png", color: "#ff0000" },
            { name: "img2-green.png", color: "#00ff00" },
            { name: "img3-blue.png", color: "#0000ff" },
          ];
          const transfer = new DataTransfer();
          for (const { name, color } of colors) {
            const canvas = document.createElement("canvas");
            canvas.width = 100; canvas.height = 80;
            const ctx = canvas.getContext("2d");
            ctx.fillStyle = color;
            ctx.fillRect(0, 0, 100, 80);
            const blob = await new Promise((r) => canvas.toBlob(r, "image/png"));
            transfer.items.add(new File([blob], name, { type: "image/png" }));
          }
          const input = document.getElementById("image-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已加入 3 張圖片')"
    )

    # 把 img1-red.png（初始第一個）下移兩次（讓它排到最後：green, blue, red）
    # 每次都重新找 img1-red.png 對應的 item（DOM 重排後 first() 已改變）
    for _ in range(2):
        red_item = page.locator(".image-item").filter(
            has=page.locator(".image-item-name", has_text="img1-red.png")
        )
        down_btn = red_item.locator("button", has_text="下移")
        down_btn.click()
        page.wait_for_timeout(300)

    # 確認順序：green, blue, red
    names_after = page.evaluate(
        "() => [...document.querySelectorAll('.image-item-name')].map(e => e.textContent)"
    )
    assert names_after[0] == "img2-green.png", f"第 1 應是 green，得 {names_after[0]}"
    assert names_after[2] == "img1-red.png", f"第 3 應是 red，得 {names_after[2]}"

    # 設定 A4 直向 contain，然後轉 PDF
    page.select_option("#image-pdf-paper", "a4")
    page.select_option("#image-pdf-orientation", "portrait")
    page.select_option("#image-pdf-fit", "contain")

    with tempfile.TemporaryDirectory() as tmp:
        with page.expect_download() as dl_info:
            page.click("#images-to-pdf")
        pdf_path = Path(tmp) / dl_info.value.suggested_filename
        dl_info.value.save_as(pdf_path)
        reader = PdfReader(str(pdf_path))
        page_count = len(reader.pages)

    assert page_count == 3, f"PDF 應有 3 頁，得 {page_count}"

    page.close()
    return {
        "case": "STD-IMG-005-01",
        "status": "pass",
        "namesAfterReorder": names_after,
        "pdfPageCount": page_count,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-IMG-005-02 依圖片尺寸版面（直+橫）
# ──────────────────────────────────────────────
def test_img_005_02(browser):
    page, errors = make_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    # 載入 1 張直式（100×200）和 1 張橫式（200×100）
    page.evaluate(
        """
        async () => {
          async function make(name, w, h, color) {
            const canvas = document.createElement("canvas");
            canvas.width = w; canvas.height = h;
            const ctx = canvas.getContext("2d");
            ctx.fillStyle = color;
            ctx.fillRect(0, 0, w, h);
            const blob = await new Promise((r) => canvas.toBlob(r, "image/png"));
            return new File([blob], name, { type: "image/png" });
          }
          const transfer = new DataTransfer();
          transfer.items.add(await make("portrait.png", 100, 200, "#335577"));
          transfer.items.add(await make("landscape.png", 200, 100, "#775533"));
          const input = document.getElementById("image-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已加入 2 張圖片')"
    )

    page.select_option("#image-pdf-paper", "image")

    with tempfile.TemporaryDirectory() as tmp:
        with page.expect_download() as dl_info:
            page.click("#images-to-pdf")
        pdf_path = Path(tmp) / dl_info.value.suggested_filename
        dl_info.value.save_as(pdf_path)
        reader = PdfReader(str(pdf_path))
        assert len(reader.pages) == 2, f"PDF 應有 2 頁，得 {len(reader.pages)}"
        page0 = reader.pages[0]
        page1 = reader.pages[1]
        w0 = float(page0.mediabox.width)
        h0 = float(page0.mediabox.height)
        w1 = float(page1.mediabox.width)
        h1 = float(page1.mediabox.height)

    # 直式：h0 > w0
    assert h0 > w0, f"第 1 頁應為直式（h > w），得 w={w0} h={h0}"
    # 橫式：w1 > h1
    assert w1 > h1, f"第 2 頁應為橫式（w > h），得 w={w1} h={h1}"

    page.close()
    return {
        "case": "STD-IMG-005-02",
        "status": "pass",
        "page0": {"w": w0, "h": h0},
        "page1": {"w": w1, "h": h1},
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-IMG-005-03 空清單時按鈕停用
# ──────────────────────────────────────────────
def test_img_005_03(browser):
    page, errors = make_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    # 空清單 → images-to-pdf 應停用
    btn_disabled_initially = page.evaluate(
        "() => document.getElementById('images-to-pdf').disabled"
    )
    assert btn_disabled_initially, "空清單時 images-to-pdf 應停用"

    # 載入圖片後停用應解除
    page.evaluate(
        """
        async () => {
          const canvas = document.createElement("canvas");
          canvas.width = 32; canvas.height = 32;
          const ctx = canvas.getContext("2d");
          ctx.fillStyle = "#abcdef";
          ctx.fillRect(0, 0, 32, 32);
          const blob = await new Promise((r) => canvas.toBlob(r, "image/png"));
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
    btn_enabled = not page.evaluate(
        "() => document.getElementById('images-to-pdf').disabled"
    )
    assert btn_enabled, "載入圖片後 images-to-pdf 應可點擊"

    # 清除後恢復停用
    page.click("#clear-workspace")
    page.wait_for_timeout(200)
    btn_disabled_after_clear = page.evaluate(
        "() => document.getElementById('images-to-pdf').disabled"
    )
    assert btn_disabled_after_clear, "清除後 images-to-pdf 應再次停用"

    page.close()
    return {
        "case": "STD-IMG-005-03",
        "status": "pass",
        "disabledInitially": btn_disabled_initially,
        "enabledAfterLoad": btn_enabled,
        "disabledAfterClear": btn_disabled_after_clear,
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
    results["img_005_01"] = test_img_005_01(browser)
    results["img_005_02"] = test_img_005_02(browser)
    results["img_005_03"] = test_img_005_03(browser)
    browser.close()

print(results)
