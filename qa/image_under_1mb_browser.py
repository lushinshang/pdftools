import json
import tempfile
import zipfile
from pathlib import Path

from playwright.sync_api import sync_playwright


html_url = (Path(__file__).parent.parent / "document-tools.html").resolve().as_uri()
page_errors = []
external_requests = []

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        headless=True,
        executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    )
    page = browser.new_page()
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.on(
        "request",
        lambda request: external_requests.append(request.url)
        if request.url.startswith(("http://", "https://"))
        else None,
    )
    try:
        page.goto(html_url)
        page.evaluate(
            """
            async () => {
              function canvasBlob(canvas, type, quality) {
                return new Promise((resolve, reject) => {
                  canvas.toBlob(
                    (blob) => blob ? resolve(blob) : reject(new Error(type)),
                    type,
                    quality
                  );
                });
              }

              const smallCanvas = document.createElement("canvas");
              smallCanvas.width = 64;
              smallCanvas.height = 64;
              const smallContext = smallCanvas.getContext("2d");
              smallContext.fillStyle = "rgba(255, 0, 0, 0.35)";
              smallContext.fillRect(0, 0, 64, 64);
              const smallBlob = await canvasBlob(smallCanvas, "image/png");

              const largeCanvas = document.createElement("canvas");
              largeCanvas.width = 1400;
              largeCanvas.height = 1400;
              const largeContext = largeCanvas.getContext("2d");
              const pixels = largeContext.createImageData(
                largeCanvas.width,
                largeCanvas.height
              );
              let seed = 2463534242;
              for (let index = 0; index < pixels.data.length; index += 4) {
                seed ^= seed << 13;
                seed ^= seed >>> 17;
                seed ^= seed << 5;
                pixels.data[index] = seed & 255;
                pixels.data[index + 1] = (seed >>> 8) & 255;
                pixels.data[index + 2] = (seed >>> 16) & 255;
                pixels.data[index + 3] = 255;
              }
              largeContext.putImageData(pixels, 0, 0);
              const largeBlob = await canvasBlob(largeCanvas, "image/png");
              if (largeBlob.size <= 1024 * 1024) {
                throw new Error(`大型測試 PNG 不足 1 MiB：${largeBlob.size}`);
              }

              const transfer = new DataTransfer();
              transfer.items.add(
                new File([smallBlob], "small-transparent.png", { type: "image/png" })
              );
              transfer.items.add(
                new File([largeBlob], "large-noise.png", { type: "image/png" })
              );
              const input = document.getElementById("image-file-input");
              input.files = transfer.files;
              input.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """
        )
        page.wait_for_function(
            """
            () => document.getElementById("status-text")
              .textContent.includes("已加入 2 張圖片")
            """
        )
        page.click("#compress-images-under-1mb")
        page.wait_for_function(
            """
            () => document.getElementById("status-text")
              .textContent.includes("1 MB 壓縮完成")
            """
        )
        result = page.evaluate(
            """
            () => ({
              status: document.getElementById("status-text").textContent,
              targetZipDisabled:
                document.getElementById("download-under-1mb-zip").disabled,
              itemCount:
                document.querySelectorAll("#image-list .image-item").length,
              targetRows: [...document.querySelectorAll("[data-target-status]")].map(
                (row) => ({
                  status: row.dataset.targetStatus,
                  bytes: Number(row.dataset.targetBytes || 0),
                  width: Number(row.dataset.targetWidth || 0),
                  height: Number(row.dataset.targetHeight || 0),
                  type: row.dataset.targetType || "",
                  text: row.textContent
                })
              )
            })
            """
        )
        if page_errors:
            raise RuntimeError(f"頁面錯誤：{'；'.join(page_errors)}")
        if external_requests:
            raise RuntimeError(f"外部請求：{'；'.join(external_requests)}")
        if result["targetZipDisabled"]:
            raise RuntimeError("已有達標結果但 ZIP 按鈕仍停用。")
        if result["itemCount"] != 2:
            raise RuntimeError(f"圖片數量錯誤：{result['itemCount']}")
        if len(result["targetRows"]) != 2:
            raise RuntimeError(f"結果摘要數量錯誤：{len(result['targetRows'])}")
        if any(row["status"] != "met" for row in result["targetRows"]):
            raise RuntimeError(f"存在未達標摘要：{result['targetRows']}")
        if any(row["bytes"] > 1024 * 1024 for row in result["targetRows"]):
            raise RuntimeError(f"摘要含超標大小：{result['targetRows']}")
        if "未重新編碼" not in result["targetRows"][0]["text"]:
            raise RuntimeError(f"小圖沒有標示保留原檔：{result['targetRows'][0]}")
        if "維持原始尺寸" not in result["targetRows"][1]["text"]:
            raise RuntimeError(f"大圖原尺寸已達標卻未正確標示：{result['targetRows'][1]}")

        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            with page.expect_download() as single_download_info:
                page.locator("[data-target-download]").first.click()
            single_download = single_download_info.value
            single_path = temporary_path / single_download.suggested_filename
            single_download.save_as(single_path)
            if single_path.stat().st_size > 1024 * 1024:
                raise RuntimeError(f"單張下載超過 1 MiB：{single_path.stat().st_size}")
            single_result = {
                "name": single_path.name,
                "size": single_path.stat().st_size,
            }

            with page.expect_download() as zip_download_info:
                page.click("#download-under-1mb-zip")
            zip_download = zip_download_info.value
            zip_path = temporary_path / zip_download.suggested_filename
            zip_download.save_as(zip_path)
            with zipfile.ZipFile(zip_path) as archive:
                zip_entries = archive.infolist()
                if len(zip_entries) != 2:
                    raise RuntimeError(f"ZIP 項目數錯誤：{len(zip_entries)}")
                if len({entry.filename for entry in zip_entries}) != len(zip_entries):
                    raise RuntimeError("ZIP 檔名沒有正確去重。")
                oversized_entries = [
                    entry.filename
                    for entry in zip_entries
                    if entry.file_size > 1024 * 1024
                ]
                if oversized_entries:
                    raise RuntimeError(f"ZIP 含超標圖片：{oversized_entries}")
                zip_result = [
                    {"name": entry.filename, "size": entry.file_size}
                    for entry in zip_entries
                ]

        page.evaluate(
            """
            async () => {
              function canvasBlob(canvas, type, quality) {
                return new Promise((resolve, reject) => {
                  canvas.toBlob(
                    (blob) => blob ? resolve(blob) : reject(new Error(type)),
                    type,
                    quality
                  );
                });
              }
              function createNoiseCanvas(width, height, transparentCorner = false) {
                const canvas = document.createElement("canvas");
                canvas.width = width;
                canvas.height = height;
                const context = canvas.getContext("2d");
                const pixels = context.createImageData(width, height);
                let seed = width * 1000003 + height;
                for (let index = 0; index < pixels.data.length; index += 4) {
                  seed ^= seed << 13;
                  seed ^= seed >>> 17;
                  seed ^= seed << 5;
                  const pixelIndex = index / 4;
                  const x = pixelIndex % width;
                  const y = Math.floor(pixelIndex / width);
                  pixels.data[index] = seed & 255;
                  pixels.data[index + 1] = (seed >>> 8) & 255;
                  pixels.data[index + 2] = (seed >>> 16) & 255;
                  pixels.data[index + 3] =
                    transparentCorner && x < 80 && y < 80 ? 0 : 255;
                }
                context.putImageData(pixels, 0, 0);
                return canvas;
              }

              const smallCanvas = document.createElement("canvas");
              smallCanvas.width = 120;
              smallCanvas.height = 80;
              const smallContext = smallCanvas.getContext("2d");
              const gradient = smallContext.createLinearGradient(0, 0, 120, 80);
              gradient.addColorStop(0, "#173a8f");
              gradient.addColorStop(1, "#f4c95d");
              smallContext.fillStyle = gradient;
              smallContext.fillRect(0, 0, 120, 80);
              const jpgBlob = await canvasBlob(smallCanvas, "image/jpeg", 0.85);
              const webpBlob = await canvasBlob(smallCanvas, "image/webp", 0.85);

              const transparentCanvas = createNoiseCanvas(1000, 1000, true);
              const transparentBlob = await canvasBlob(transparentCanvas, "image/png");
              if (transparentBlob.size <= 1024 * 1024) {
                throw new Error(`透明測試 PNG 不足 1 MiB：${transparentBlob.size}`);
              }

              const hugeCanvas = createNoiseCanvas(2600, 2600);
              const hugeBlob = await canvasBlob(hugeCanvas, "image/png");
              if (hugeBlob.size <= 1024 * 1024) {
                throw new Error(`縮圖測試 PNG 不足 1 MiB：${hugeBlob.size}`);
              }

              const background = document.getElementById("image-background");
              background.value = "#12ab34";
              background.dispatchEvent(new Event("change", { bubbles: true }));
              const originalToBlob = HTMLCanvasElement.prototype.toBlob;
              window.__downscaleOriginalToBlob = originalToBlob;
              HTMLCanvasElement.prototype.toBlob = function(callback, type, quality) {
                const canvas = this;
                originalToBlob.call(
                  canvas,
                  (blob) => {
                    if (canvas.width === 2600 && blob && blob.size <= 1024 * 1024) {
                      callback(
                        new Blob(
                          [blob, new Uint8Array(1024 * 1024)],
                          { type: blob.type }
                        )
                      );
                      return;
                    }
                    callback(blob);
                  },
                  type,
                  quality
                );
              };
              const transfer = new DataTransfer();
              transfer.items.add(
                new File([jpgBlob], "small-photo.jpg", { type: "image/jpeg" })
              );
              transfer.items.add(
                new File([webpBlob], "small-photo.webp", { type: "image/webp" })
              );
              transfer.items.add(
                new File(
                  [transparentBlob],
                  "transparent-large.png",
                  { type: "image/png" }
                )
              );
              transfer.items.add(
                new File([hugeBlob], "must-downscale.png", { type: "image/png" })
              );
              const input = document.getElementById("image-file-input");
              input.files = transfer.files;
              input.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """
        )
        page.wait_for_function(
            """
            () => document.getElementById("status-text")
              .textContent.includes("已加入 4 張圖片")
            """
        )
        page.click("#compress-images-under-1mb")
        page.wait_for_function(
            """
            () => document.getElementById("status-text")
              .textContent.includes("1 MB 壓縮完成：6 張達標")
            """,
            timeout=30000,
        )
        format_result = page.evaluate(
            """
            () => {
              const items = [...document.querySelectorAll("#image-list .image-item")];
              const rows = Object.fromEntries(items.map((item) => {
                const name = item.querySelector(".image-item-name").textContent;
                const row = item.querySelector("[data-target-status]");
                return [name, {
                  status: row.dataset.targetStatus,
                  bytes: Number(row.dataset.targetBytes),
                  width: Number(row.dataset.targetWidth),
                  height: Number(row.dataset.targetHeight),
                  type: row.dataset.targetType,
                  text: row.textContent
                }];
              }));
              const transparentItem = items.find(
                (item) =>
                  item.querySelector(".image-item-name").textContent ===
                  "transparent-large.png"
              );
              const image = transparentItem.querySelector("img");
              const canvas = document.createElement("canvas");
              canvas.width = image.naturalWidth;
              canvas.height = image.naturalHeight;
              const context = canvas.getContext("2d");
              context.drawImage(image, 0, 0);
              return {
                rows,
                transparentCorner: [...context.getImageData(10, 10, 1, 1).data]
              };
            }
            """
        )
        rows = format_result["rows"]
        if rows["small-photo.jpg"]["type"] != "image/jpeg":
            raise RuntimeError(f"JPG 原檔格式未保留：{rows['small-photo.jpg']}")
        if rows["small-photo.webp"]["type"] != "image/webp":
            raise RuntimeError(f"WebP 原檔格式未保留：{rows['small-photo.webp']}")
        if rows["transparent-large.png"]["type"] != "image/jpeg":
            raise RuntimeError(
                f"透明大型 PNG 未依目前格式輸出 JPG：{rows['transparent-large.png']}"
            )
        corner = format_result["transparentCorner"]
        if not (
            abs(corner[0] - 0x12) <= 20
            and abs(corner[1] - 0xAB) <= 20
            and abs(corner[2] - 0x34) <= 20
        ):
            raise RuntimeError(f"透明區域沒有使用設定背景色：{corner}")
        if rows["must-downscale.png"]["width"] >= 2600:
            raise RuntimeError(
                f"應縮圖的大型圖片仍維持原寬：{rows['must-downscale.png']}"
            )
        if any(row["bytes"] > 1024 * 1024 for row in rows.values()):
            raise RuntimeError(f"格式情境含超標結果：{rows}")

        page.evaluate(
            """
            () => {
              HTMLCanvasElement.prototype.toBlob = window.__downscaleOriginalToBlob;
              document.getElementById("workspace-image")
                .dispatchEvent(new CustomEvent("workspace:clear"));
            }
            """
        )
        clear_result = page.evaluate(
            """
            () => ({
              itemCount: document.querySelectorAll("#image-list .image-item").length,
              compressDisabled:
                document.getElementById("compress-images-under-1mb").disabled,
              targetZipDisabled:
                document.getElementById("download-under-1mb-zip").disabled
            })
            """
        )
        if clear_result != {
            "itemCount": 0,
            "compressDisabled": True,
            "targetZipDisabled": True,
        }:
            raise RuntimeError(f"清除工作區狀態錯誤：{clear_result}")

        page.evaluate(
            """
            async () => {
              function canvasBlob(canvas, type) {
                return new Promise((resolve, reject) => {
                  canvas.toBlob(
                    (blob) => blob ? resolve(blob) : reject(new Error(type)),
                    type
                  );
                });
              }
              function noiseCanvas(size) {
                const canvas = document.createElement("canvas");
                canvas.width = size;
                canvas.height = size;
                const context = canvas.getContext("2d");
                const pixels = context.createImageData(size, size);
                let seed = 987654321;
                for (let index = 0; index < pixels.data.length; index += 4) {
                  seed ^= seed << 13;
                  seed ^= seed >>> 17;
                  seed ^= seed << 5;
                  pixels.data[index] = seed & 255;
                  pixels.data[index + 1] = (seed >>> 8) & 255;
                  pixels.data[index + 2] = (seed >>> 16) & 255;
                  pixels.data[index + 3] = 255;
                }
                context.putImageData(pixels, 0, 0);
                return canvas;
              }
              const successCanvas = document.createElement("canvas");
              successCanvas.width = 32;
              successCanvas.height = 32;
              successCanvas.getContext("2d").fillRect(0, 0, 32, 32);
              const successBlob = await canvasBlob(successCanvas, "image/png");
              const failureBlob = await canvasBlob(noiseCanvas(777), "image/png");
              if (failureBlob.size <= 1024 * 1024) {
                throw new Error(`失敗測試 PNG 不足 1 MiB：${failureBlob.size}`);
              }
              const originalToBlob = HTMLCanvasElement.prototype.toBlob;
              window.__originalCanvasToBlob = originalToBlob;
              HTMLCanvasElement.prototype.toBlob = function(callback, type, quality) {
                if (this.width === 777) {
                  callback(null);
                  return;
                }
                originalToBlob.call(this, callback, type, quality);
              };
              const transfer = new DataTransfer();
              transfer.items.add(
                new File([successBlob], "batch-success.png", { type: "image/png" })
              );
              transfer.items.add(
                new File([failureBlob], "batch-failure.png", { type: "image/png" })
              );
              const input = document.getElementById("image-file-input");
              input.files = transfer.files;
              input.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """
        )
        page.wait_for_function(
            """
            () => document.getElementById("status-text")
              .textContent.includes("已加入 2 張圖片")
            """
        )
        page.click("#compress-images-under-1mb")
        page.wait_for_function(
            """
            () => document.getElementById("status-text")
              .textContent.includes("1 張達標，1 張未達標或失敗")
            """
        )
        mixed_result = page.evaluate(
            """
            () => ({
              status: document.getElementById("status-text").textContent,
              rows: [...document.querySelectorAll("[data-target-status]")].map(
                (row) => ({
                  status: row.dataset.targetStatus,
                  text: row.textContent
                })
              )
            })
            """
        )
        if sorted(row["status"] for row in mixed_result["rows"]) != ["error", "met"]:
            raise RuntimeError(f"批次成功／失敗摘要錯誤：{mixed_result}")
        if not any("瀏覽器無法產生指定格式" in row["text"] for row in mixed_result["rows"]):
            raise RuntimeError(f"批次失敗原因不明確：{mixed_result}")
        page.evaluate(
            """
            () => {
              HTMLCanvasElement.prototype.toBlob = window.__originalCanvasToBlob;
              document.getElementById("workspace-image")
                .dispatchEvent(new CustomEvent("workspace:clear"));
            }
            """
        )

        page.evaluate(
            """
            () => {
              const transfer = new DataTransfer();
              transfer.items.add(
                new File(
                  [new Uint8Array([1, 2, 3, 4])],
                  "broken.png",
                  { type: "image/png" }
                )
              );
              const input = document.getElementById("image-file-input");
              input.files = transfer.files;
              input.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """
        )
        page.wait_for_function(
            """
            () => document.getElementById("status-text")
              .textContent.includes("broken.png 無法讀取")
            """
        )
        broken_status = page.locator("#status-text").text_content()
        if "已加入 0 張圖片" not in broken_status:
            raise RuntimeError(f"損壞圖片狀態缺少載入數量：{broken_status}")
        if "。。" in broken_status:
            raise RuntimeError(f"損壞圖片訊息出現重複標點：{broken_status}")
        if page.locator("#image-list .image-item").count() != 0:
            raise RuntimeError("損壞圖片不應加入清單。")

        if page_errors:
            raise RuntimeError(f"頁面錯誤：{'；'.join(page_errors)}")
        if external_requests:
            raise RuntimeError(f"外部請求：{'；'.join(external_requests)}")
        print(
            json.dumps(
                {
                    **result,
                    "singleDownload": single_result,
                    "zipEntries": zip_result,
                    "formatAndDownscale": format_result,
                    "clearWorkspace": clear_result,
                    "mixedBatch": mixed_result,
                    "brokenImageStatus": broken_status,
                    "pageErrors": page_errors,
                    "externalRequests": external_requests,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    finally:
        browser.close()
