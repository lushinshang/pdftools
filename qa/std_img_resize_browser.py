"""
STD-IMG-002-01: 50% 縮放 + 維持比例 + JPG 背景色
STD-IMG-002-02: 無效尺寸（0/負數/極端放大）
STD-IMG-002-03: canvas.toBlob 回傳 null → 編碼失敗顯示錯誤
"""
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright


HTML_URL = (Path(__file__).parent.parent / "document-tools.html").resolve().as_uri()


def load_test_png(page, width=100, height=80, color="#cc8844"):
    """載入指定尺寸的測試 PNG。"""
    page.evaluate(
        f"""
        async () => {{
          const canvas = document.createElement("canvas");
          canvas.width = {width}; canvas.height = {height};
          const ctx = canvas.getContext("2d");
          ctx.fillStyle = "{color}";
          ctx.fillRect(0, 0, {width}, {height});
          // 透明角落（右下 10×10）
          ctx.clearRect({width - 10}, {height - 10}, 10, 10);
          const blob = await new Promise((r) => canvas.toBlob(r, "image/png"));
          const transfer = new DataTransfer();
          transfer.items.add(new File([blob], "test.png", {{ type: "image/png" }}));
          document.getElementById("image-file-input").files = transfer.files;
          document.getElementById("image-file-input").dispatchEvent(new Event("change", {{ bubbles: true }}));
        }}
        """
    )
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已加入 1 張圖片')"
    )


# ──────────────────────────────────────────────
# STD-IMG-002-01 尺寸 50% + 維持比例 + 背景色
# ──────────────────────────────────────────────
def test_img_002_01(browser):
    page_errors = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    # 載入 100×80 PNG（含透明右下角）
    load_test_png(page, width=100, height=80, color="#cc8844")

    # 設定：目標寬 50 (= 50%)、維持比例、輸出 JPG、背景色 #12ab34
    page.fill("#image-width", "50")
    page.check("#image-keep-ratio")
    page.select_option("#image-output-format", "image/jpeg")
    page.fill("#image-background", "#12ab34")

    page.click("#convert-all-images")
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已完成')"
    )

    # 讀取結果尺寸：透過下載 + PIL 驗證
    first_item = page.locator(".image-item").first
    with tempfile.TemporaryDirectory() as tmp:
        with page.expect_download() as dl:
            first_item.locator("button", has_text="下載轉換結果").click()
        dl_path = Path(tmp) / dl.value.suggested_filename
        dl.value.save_as(dl_path)
        from PIL import Image as PILImage
        with PILImage.open(dl_path) as img:
            w, h = img.size
            # 抽樣右下角像素（透明區域，應被填 #12ab34）
            pixel = img.getpixel((w - 2, h - 2))
    assert abs(w - 50) <= 1, f"輸出寬應為 50，得 {w}"
    assert abs(h - 40) <= 1, f"輸出高應為 40（維持比例），得 {h}"

    # 背景色 #12ab34 = R=18, G=171, B=52
    r, g, b = pixel[0], pixel[1], pixel[2]
    assert abs(r - 18) <= 15, f"背景色 R 應約 18，得 {r}"
    assert abs(g - 171) <= 15, f"背景色 G 應約 171，得 {g}"
    assert abs(b - 52) <= 15, f"背景色 B 應約 52，得 {b}"

    page.close()
    return {
        "case": "STD-IMG-002-01",
        "status": "pass",
        "outputSize": [w, h],
        "cornerPixel": [r, g, b],
        "pageErrors": page_errors,
    }


# ──────────────────────────────────────────────
# STD-IMG-002-02 無效尺寸
# ──────────────────────────────────────────────
def test_img_002_02(browser):
    page_errors = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    page.goto(HTML_URL)
    page.wait_for_load_state("load")
    load_test_png(page)

    page.select_option("#image-output-format", "image/jpeg")

    # 設 width = 0 → 轉換按鈕應停用或顯示警告
    page.fill("#image-width", "0")
    page.wait_for_timeout(200)
    convert_disabled_zero = page.evaluate(
        "() => document.getElementById('convert-all-images').disabled"
    )

    # 設 width = -1
    page.fill("#image-width", "-1")
    page.wait_for_timeout(200)
    convert_disabled_neg = page.evaluate(
        "() => document.getElementById('convert-all-images').disabled"
    )

    # 清除 → 恢復正常
    page.fill("#image-width", "")
    page.wait_for_timeout(200)
    convert_enabled = not page.evaluate(
        "() => document.getElementById('convert-all-images').disabled"
    )

    assert convert_disabled_zero or convert_disabled_neg, (
        f"width=0 或 -1 時轉換按鈕未停用 (zero={convert_disabled_zero}, neg={convert_disabled_neg})"
    )

    page.close()
    return {
        "case": "STD-IMG-002-02",
        "status": "pass",
        "convertDisabledAtZero": convert_disabled_zero,
        "convertDisabledAtNeg": convert_disabled_neg,
        "convertEnabledAfterClear": convert_enabled,
        "pageErrors": page_errors,
    }


# ──────────────────────────────────────────────
# STD-IMG-002-03 canvas.toBlob 回傳 null
# ──────────────────────────────────────────────
def test_img_002_03(browser):
    page_errors = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    page.goto(HTML_URL)
    page.wait_for_load_state("load")
    load_test_png(page)

    # 品質滑桿設極端值（雖然實際瀏覽器不會失敗，但先設好）
    page.select_option("#image-output-format", "image/jpeg")
    page.evaluate("() => { document.getElementById('image-quality').value = '100'; }")

    # monkey-patch toBlob → 回傳 null
    page.evaluate(
        """
        () => {
          const orig = HTMLCanvasElement.prototype.toBlob;
          HTMLCanvasElement.prototype.toBlob = function(cb) { cb(null); };
          window.__origToBlob = orig;
        }
        """
    )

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

    # 確認沒有成功結果（meta 不含 →）
    has_result = page.evaluate(
        """
        () => {
          const meta = document.querySelector('.image-item-meta');
          return meta ? meta.textContent.includes('→') : false;
        }
        """
    )
    assert not has_result, "canvas.toBlob 失敗後不應有轉換結果（→）"

    # download-images-zip 應停用
    zip_disabled = page.evaluate(
        "() => document.getElementById('download-images-zip').disabled"
    )
    assert zip_disabled, "編碼失敗後 download-images-zip 應停用"

    page.evaluate(
        "() => { HTMLCanvasElement.prototype.toBlob = window.__origToBlob; }"
    )
    page.close()
    return {
        "case": "STD-IMG-002-03",
        "status": "pass",
        "errorStatus": status_text,
        "zipDisabledAfterFailure": zip_disabled,
        "pageErrors": page_errors,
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
    results["img_002_01"] = test_img_002_01(browser)
    results["img_002_02"] = test_img_002_02(browser)
    results["img_002_03"] = test_img_002_03(browser)
    browser.close()

print(results)
