"""
STD-IMG-001-01: PNG→JPG→WebP 轉換鏈，magic bytes 驗證
STD-IMG-001-02: 偽裝 BMP 的 .png 拒絕載入
STD-IMG-001-03: 0-byte .png 顯示解碼失敗
"""
import struct
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright


HTML_URL = (Path(__file__).parent.parent / "document-tools.html").resolve().as_uri()


def make_minimal_bmp_bytes():
    """建立 1×1 24-bit BMP 的最小合法內容。"""
    file_size = 54 + 3  # header + 1 pixel (padded to 4 bytes actually, but enough to show BM magic)
    # BMP file header (14 bytes)
    header = b"BM"
    header += struct.pack("<I", file_size)  # file size
    header += struct.pack("<HH", 0, 0)      # reserved
    header += struct.pack("<I", 54)         # pixel data offset
    # DIB header (40 bytes)
    dib = struct.pack("<I", 40)             # header size
    dib += struct.pack("<ii", 1, 1)         # width, height
    dib += struct.pack("<HH", 1, 24)        # planes, bpp
    dib += struct.pack("<I", 0)             # compression (none)
    dib += struct.pack("<I", 4)             # image size (padded row = 4 bytes)
    dib += struct.pack("<ii", 2835, 2835)   # ppm x, y
    dib += struct.pack("<II", 0, 0)         # colors used, important
    # 1 pixel: blue (RGB) + 1 pad byte
    pixel_data = b"\xff\x00\x00\x00"
    return header + dib + pixel_data


def get_blob_magic(page, item_locator, n=4):
    """點擊個別 item 的下載按鈕，攔截下載並回傳前 n bytes。"""
    download_btn = item_locator.locator("button", has_text="下載轉換結果")
    with tempfile.TemporaryDirectory() as tmp:
        with page.expect_download() as dl_info:
            download_btn.click()
        dl_path = Path(tmp) / dl_info.value.suggested_filename
        dl_info.value.save_as(dl_path)
        magic = list(dl_path.read_bytes()[:n])
        name = dl_path.name
    return magic, name


# ──────────────────────────────────────────────
# STD-IMG-001-01 格式轉換鏈 + magic bytes
# ──────────────────────────────────────────────
def test_img_001_01(browser):
    page_errors = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    # 載入 PNG (64×64)
    page.evaluate(
        """
        async () => {
          const canvas = document.createElement("canvas");
          canvas.width = 64; canvas.height = 64;
          const ctx = canvas.getContext("2d");
          ctx.fillStyle = "#55aa22";
          ctx.fillRect(0, 0, 64, 64);
          const blob = await new Promise((r) => canvas.toBlob(r, "image/png"));
          const transfer = new DataTransfer();
          transfer.items.add(new File([blob], "original.png", { type: "image/png" }));
          document.getElementById("image-file-input").files = transfer.files;
          document.getElementById("image-file-input").dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已加入 1 張圖片')"
    )

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)

        # PNG → JPG
        page.select_option("#image-output-format", "image/jpeg")
        page.click("#convert-all-images")
        page.wait_for_function(
            "() => document.getElementById('status-text').textContent.includes('已完成')"
        )
        first_item = page.locator(".image-item").first
        with page.expect_download() as dl:
            first_item.locator("button", has_text="下載轉換結果").click()
        jpg_path = tmp_path / dl.value.suggested_filename
        dl.value.save_as(jpg_path)
        jpg_magic = list(jpg_path.read_bytes()[:3])
        assert jpg_magic == [0xFF, 0xD8, 0xFF], f"JPG magic 錯誤：{jpg_magic}"
        assert jpg_path.suffix.lower() == ".jpg", f"JPG 副檔名錯誤：{jpg_path.name}"

        # PNG → WebP（同一張 PNG 再轉）
        page.select_option("#image-output-format", "image/webp")
        page.click("#convert-all-images")
        page.wait_for_function(
            "() => document.getElementById('status-text').textContent.includes('已完成')"
        )
        with page.expect_download() as dl:
            first_item.locator("button", has_text="下載轉換結果").click()
        webp_path = tmp_path / dl.value.suggested_filename
        dl.value.save_as(webp_path)
        webp_bytes = webp_path.read_bytes()
        webp_magic = list(webp_bytes[:12])
        riff_ok = webp_bytes[:4] == b"RIFF"
        webp_ok = webp_bytes[8:12] == b"WEBP"
        assert riff_ok and webp_ok, f"WebP magic 錯誤：{webp_magic}"
        assert webp_path.suffix.lower() == ".webp", f"WebP 副檔名錯誤：{webp_path.name}"

        # 把 WebP 結果重新上傳，轉回 PNG
        page.set_input_files("#image-file-input", str(webp_path))
        page.wait_for_function(
            "() => document.getElementById('status-text').textContent.includes('已加入')"
        )
        page.wait_for_function(
            "() => document.querySelectorAll('.image-item').length >= 2"
        )

        page.select_option("#image-output-format", "image/png")
        page.click("#convert-all-images")
        page.wait_for_function(
            "() => document.getElementById('status-text').textContent.includes('已完成')"
        )
        second_item = page.locator(".image-item").nth(1)
        with page.expect_download() as dl:
            second_item.locator("button", has_text="下載轉換結果").click()
        png_path = tmp_path / dl.value.suggested_filename
        dl.value.save_as(png_path)
        png_magic = list(png_path.read_bytes()[:4])
        assert png_magic == [0x89, 0x50, 0x4E, 0x47], f"PNG magic 錯誤：{png_magic}"
        assert png_path.suffix.lower() == ".png", f"PNG 副檔名錯誤：{png_path.name}"

    # 取得 JPG 尺寸（應與原圖相同）
    jpg_meta = page.evaluate(
        "() => document.querySelector('.image-item-meta').textContent"
    )
    assert "64 × 64" in jpg_meta, f"JPG 尺寸不符：{jpg_meta}"

    page.close()
    return {
        "case": "STD-IMG-001-01",
        "status": "pass",
        "jpgMagic": jpg_magic,
        "webpMagic": webp_magic[:12],
        "pngMagic": png_magic,
        "jpgFileName": jpg_path.name,
        "webpFileName": webp_path.name,
        "pngFileName": png_path.name,
        "pageErrors": page_errors,
    }


# ──────────────────────────────────────────────
# STD-IMG-001-02 偽裝 BMP 的 .png 拒絕
# ──────────────────────────────────────────────
def test_img_001_02(browser):
    page_errors = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    page.goto(HTML_URL)
    page.wait_for_load_state("load")

    bmp_bytes = make_minimal_bmp_bytes()
    bmp_b64 = __import__("base64").b64encode(bmp_bytes).decode()

    page.evaluate(
        f"""
        async () => {{
          const b64 = "{bmp_b64}";
          const binary = atob(b64);
          const bytes = new Uint8Array(binary.length);
          for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
          const blob = new Blob([bytes], {{ type: "image/png" }});
          const file = new File([blob], "disguised.png", {{ type: "image/png" }});
          const transfer = new DataTransfer();
          transfer.items.add(file);
          const input = document.getElementById("image-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", {{ bubbles: true }}));
        }}
        """
    )
    # 等待狀態文字更新（addImageFiles 是 async，最多等 8 秒）
    page.wait_for_timeout(3000)

    status_text = page.locator("#status-text").text_content()
    items = page.evaluate(
        "() => document.querySelectorAll('.image-item').length"
    )
    # F-001 修正後：document-tools.html 在解碼前先驗證 magic bytes，
    # BMP 偽裝 PNG 必須被拒絕，不得建立任何 imageEntries 項目。
    assert items == 0, f"BMP 偽裝 PNG 未被拒絕，itemCount={items}, status='{status_text}'"
    assert "無法讀取" in status_text or "已加入 0" in status_text, (
        f"狀態文字未顯示拒絕原因：status='{status_text}'"
    )

    page.close()
    return {
        "case": "STD-IMG-001-02",
        "status": "pass",
        "rejectionStatus": status_text,
        "itemCount": items,
        "pageErrors": page_errors,
    }


# ──────────────────────────────────────────────
# STD-IMG-001-03 0-byte .png
# ──────────────────────────────────────────────
def test_img_001_03(browser):
    page_errors = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: page_errors.append(str(e)))

    with tempfile.TemporaryDirectory() as tmp:
        zero_path = Path(tmp) / "empty.png"
        zero_path.write_bytes(b"")
        page.goto(HTML_URL)
        page.wait_for_load_state("load")
        page.set_input_files("#image-file-input", str(zero_path))
        page.wait_for_function(
            """
            () => {
              const t = document.getElementById('status-text').textContent;
              return t.includes('無法讀取') || t.includes('已加入 0');
            }
            """,
            timeout=8000,
        )

    status_text = page.locator("#status-text").text_content()
    items = page.evaluate(
        "() => document.querySelectorAll('.image-item').length"
    )
    assert items == 0, f"0-byte PNG 被接受，item_count={items}"

    page.close()
    return {
        "case": "STD-IMG-001-03",
        "status": "pass",
        "rejectionStatus": status_text,
        "itemCount": items,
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
    results["img_001_01"] = test_img_001_01(browser)
    results["img_001_02"] = test_img_001_02(browser)
    results["img_001_03"] = test_img_001_03(browser)
    browser.close()

print(results)
