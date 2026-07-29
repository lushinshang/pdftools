"""
STD-IMG-003-01: 單張下載 + 批次 ZIP 下載（3 張）
STD-IMG-003-02: 混合批次（1 損壞 + 3 正常）→ ZIP 只有 3 個
STD-IMG-003-03: 全部損壞 → 全部失敗訊息，不提供下載
"""
import tempfile
import zipfile
from pathlib import Path

from playwright.sync_api import sync_playwright


HTML_URL = (Path(__file__).parent.parent / "document-tools.html").resolve().as_uri()


def make_page(browser):
    page_errors = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    return page, page_errors


def add_n_canvas_images(page, n, format_="image/png"):
    """建立 n 張 canvas 圖片並載入。"""
    colors = ["#ff0000", "#00cc00", "#0000ff", "#ffaa00", "#aa00ff"]
    page.evaluate(
        f"""
        async () => {{
          const colors = {colors[:n]};
          const transfer = new DataTransfer();
          for (const [i, color] of colors.entries()) {{
            const canvas = document.createElement("canvas");
            canvas.width = 32; canvas.height = 32;
            const ctx = canvas.getContext("2d");
            ctx.fillStyle = color;
            ctx.fillRect(0, 0, 32, 32);
            const blob = await new Promise((r) => canvas.toBlob(r, "image/png"));
            transfer.items.add(new File([blob], `img${{i+1}}.png`, {{ type: "image/png" }}));
          }}
          const input = document.getElementById("image-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", {{ bubbles: true }}));
        }}
        """
    )
    page.wait_for_function(
        f"() => document.getElementById('status-text').textContent.includes('已加入 {n} 張圖片')"
    )


# ──────────────────────────────────────────────
# STD-IMG-003-01 單張 + ZIP 下載
# ──────────────────────────────────────────────
def test_img_003_01(browser):
    page, errors = make_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")
    add_n_canvas_images(page, 3)

    page.select_option("#image-output-format", "image/jpeg")
    page.click("#convert-all-images")
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已完成 3 張')"
    )

    # 單張下載（第 1 個 item 的「轉換並下載」按鈕已變「下載轉換結果」）
    first_item = page.locator(".image-item").first
    single_download_btn = first_item.locator("button", has_text="下載轉換結果")
    with tempfile.TemporaryDirectory() as tmp:
        with page.expect_download() as dl_info:
            single_download_btn.click()
        single_path = Path(tmp) / dl_info.value.suggested_filename
        dl_info.value.save_as(single_path)
        single_name = single_path.name
        single_magic = single_path.read_bytes()[:3]

    assert single_name.endswith(".jpg"), f"單張下載副檔名應為 .jpg，得 {single_name}"
    assert single_magic == b"\xFF\xD8\xFF", f"單張 JPG magic 錯誤：{list(single_magic)}"

    # ZIP 下載
    with tempfile.TemporaryDirectory() as tmp:
        with page.expect_download() as dl_info:
            page.click("#download-images-zip")
        zip_path = Path(tmp) / dl_info.value.suggested_filename
        dl_info.value.save_as(zip_path)
        with zipfile.ZipFile(zip_path) as zf:
            zip_names = zf.namelist()
            zip_count = len(zip_names)

    assert zip_count == 3, f"ZIP 應有 3 個檔案，得 {zip_count}"
    assert all(n.endswith(".jpg") for n in zip_names), f"ZIP 內副檔名應全為 .jpg：{zip_names}"

    page.close()
    return {
        "case": "STD-IMG-003-01",
        "status": "pass",
        "singleFileName": single_name,
        "zipFileCount": zip_count,
        "zipNames": zip_names,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-IMG-003-02 混合批次（1 損壞 + 3 正常）
# ──────────────────────────────────────────────
def test_img_003_02(browser):
    page, errors = make_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    # 注入 4 個檔案：1 個 0-byte (corrupt) + 3 個正常
    page.evaluate(
        """
        async () => {
          async function makeGoodPng(name, color) {
            const canvas = document.createElement("canvas");
            canvas.width = 32; canvas.height = 32;
            const ctx = canvas.getContext("2d");
            ctx.fillStyle = color;
            ctx.fillRect(0, 0, 32, 32);
            const blob = await new Promise((r) => canvas.toBlob(r, "image/png"));
            return new File([blob], name, { type: "image/png" });
          }
          const transfer = new DataTransfer();
          // 先加損壞檔（0 byte PNG）
          transfer.items.add(new File([], "corrupt.png", { type: "image/png" }));
          transfer.items.add(await makeGoodPng("good1.png", "#ff0000"));
          transfer.items.add(await makeGoodPng("good2.png", "#00ff00"));
          transfer.items.add(await makeGoodPng("good3.png", "#0000ff"));
          const input = document.getElementById("image-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    # 等待狀態更新（3 個成功，1 個失敗）
    page.wait_for_function(
        """
        () => {
          const t = document.getElementById('status-text').textContent;
          return t.includes('已加入') && (t.includes('無法讀取') || t.includes('3 張'));
        }
        """,
        timeout=10000,
    )

    status_after_load = page.locator("#status-text").text_content()
    item_count = page.evaluate(
        "() => document.querySelectorAll('.image-item').length"
    )
    assert item_count == 3, f"應只有 3 個成功 item，得 {item_count}"

    # 轉換並打包 ZIP
    page.select_option("#image-output-format", "image/jpeg")
    page.click("#convert-all-images")
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已完成 3 張')"
    )

    with tempfile.TemporaryDirectory() as tmp:
        with page.expect_download() as dl_info:
            page.click("#download-images-zip")
        zip_path = Path(tmp) / dl_info.value.suggested_filename
        dl_info.value.save_as(zip_path)
        with zipfile.ZipFile(zip_path) as zf:
            zip_count = len(zf.namelist())

    assert zip_count == 3, f"ZIP 應只有 3 個成功檔案，得 {zip_count}"

    page.close()
    return {
        "case": "STD-IMG-003-02",
        "status": "pass",
        "loadStatus": status_after_load,
        "successItemCount": item_count,
        "zipFileCount": zip_count,
        "pageErrors": errors,
    }


# ──────────────────────────────────────────────
# STD-IMG-003-03 全部損壞 → 無下載
# ──────────────────────────────────────────────
def test_img_003_03(browser):
    page, errors = make_page(browser)
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    # 注入 4 個 0-byte 偽裝 PNG
    page.evaluate(
        """
        () => {
          const transfer = new DataTransfer();
          for (let i = 1; i <= 4; i++) {
            transfer.items.add(new File([], `corrupt${i}.png`, { type: "image/png" }));
          }
          const input = document.getElementById("image-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    page.wait_for_function(
        """
        () => {
          const t = document.getElementById('status-text').textContent;
          return t.includes('已加入 0') || t.includes('無法讀取');
        }
        """,
        timeout=8000,
    )

    status_text = page.locator("#status-text").text_content()
    item_count = page.evaluate(
        "() => document.querySelectorAll('.image-item').length"
    )
    convert_disabled = page.evaluate(
        "() => document.getElementById('convert-all-images').disabled"
    )
    zip_disabled = page.evaluate(
        "() => document.getElementById('download-images-zip').disabled"
    )

    assert item_count == 0, f"全損壞後清單應為空，得 {item_count}"
    assert convert_disabled, "全損壞後轉換按鈕應停用"
    assert zip_disabled, "全損壞後 ZIP 按鈕應停用"

    page.close()
    return {
        "case": "STD-IMG-003-03",
        "status": "pass",
        "statusText": status_text,
        "itemCount": item_count,
        "convertDisabled": convert_disabled,
        "zipDisabled": zip_disabled,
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
    results["img_003_01"] = test_img_003_01(browser)
    results["img_003_02"] = test_img_003_02(browser)
    results["img_003_03"] = test_img_003_03(browser)
    browser.close()

print(results)
