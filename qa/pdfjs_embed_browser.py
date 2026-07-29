import tempfile
import zipfile
from io import BytesIO
from pathlib import Path

from playwright.sync_api import sync_playwright
from PIL import Image
from pypdf import PdfReader, PdfWriter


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
    page.goto(html_url)
    result = page.evaluate(
        """
        async () => {
          const workerTemplate = document.getElementById("pdfjs-worker-base64");
          if (!workerTemplate) throw new Error("找不到內嵌 PDF.js Worker。");
          const binary = atob(workerTemplate.content.textContent.trim());
          const bytes = new Uint8Array(binary.length);
          for (let index = 0; index < binary.length; index += 1) {
            bytes[index] = binary.charCodeAt(index);
          }
          const workerUrl = URL.createObjectURL(
            new Blob([bytes], { type: "text/javascript" })
          );
          const worker = new Worker(workerUrl);
          pdfjsLib.GlobalWorkerOptions.workerPort = worker;
          try {
            const source = await PDFLib.PDFDocument.create();
            const sourcePage = source.addPage([200, 100]);
            sourcePage.setRotation(PDFLib.degrees(90));
            const loadingTask = pdfjsLib.getDocument({ data: await source.save() });
            const documentProxy = await loadingTask.promise;
            const pageProxy = await documentProxy.getPage(1);
            const viewport = pageProxy.getViewport({ scale: 1 });
            const jpegCanvas = document.createElement("canvas");
            jpegCanvas.width = Math.ceil(viewport.width);
            jpegCanvas.height = Math.ceil(viewport.height);
            const jpegContext = jpegCanvas.getContext("2d", { alpha: false });
            jpegContext.fillStyle = "#ffffff";
            jpegContext.fillRect(0, 0, jpegCanvas.width, jpegCanvas.height);
            await pageProxy.render({
              canvasContext: jpegContext,
              viewport,
              background: "#ffffff"
            }).promise;
            const jpegBlob = await new Promise((resolve) => {
              jpegCanvas.toBlob(resolve, "image/jpeg", 0.9);
            });
            const corner = [...jpegContext.getImageData(0, 0, 1, 1).data];
            const pngCanvas = document.createElement("canvas");
            pngCanvas.width = Math.ceil(viewport.width);
            pngCanvas.height = Math.ceil(viewport.height);
            await pageProxy.render({
              canvasContext: pngCanvas.getContext("2d"),
              viewport
            }).promise;
            const pngBlob = await new Promise((resolve) => {
              pngCanvas.toBlob(resolve, "image/png");
            });
            pageProxy.cleanup();
            const pageCount = documentProxy.numPages;
            await loadingTask.destroy();
            return {
              version: pdfjsLib.version,
              pages: pageCount,
              width: viewport.width,
              height: viewport.height,
              workerBytes: bytes.length,
              jpegType: jpegBlob.type,
              pngType: pngBlob.type,
              whiteCorner: corner
            };
          } finally {
            pdfjsLib.GlobalWorkerOptions.workerPort = null;
            worker.terminate();
            URL.revokeObjectURL(workerUrl);
          }
        }
        """
    )
    page.evaluate(
        """
        async () => {
          const source = await PDFLib.PDFDocument.create();
          source.addPage([200, 100]);
          source.addPage([200, 100]);
          source.addPage([200, 100]);
          const transfer = new DataTransfer();
          transfer.items.add(
            new File([await source.save()], "three-pages.pdf", {
              type: "application/pdf"
            })
          );
          const input = document.getElementById("pdf-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    page.wait_for_function(
        """
        () => document.getElementById("status-text")
          .textContent.includes("已載入 1 個 PDF")
        """
    )
    page.click("#tab-pdf")
    ui_result = page.evaluate(
        """
        () => {
          const pages = document.getElementById("pdf-image-pages");
          const format = document.getElementById("pdf-image-format");
          const quality = document.getElementById("pdf-image-quality");
          const snapshot = () => ({
            buttonDisabled: document.getElementById("pdf-to-images").disabled,
            validation: document.getElementById("pdf-image-validation").textContent,
            invalid: pages.getAttribute("aria-invalid"),
            qualityHidden: document.getElementById("pdf-image-quality-field").hidden,
            qualityValue: document.getElementById("pdf-image-quality-value").textContent
          });
          const states = { blank: snapshot() };
          pages.value = "4";
          pages.dispatchEvent(new Event("input", { bubbles: true }));
          states.over = snapshot();
          pages.value = "3-1";
          pages.dispatchEvent(new Event("input", { bubbles: true }));
          states.reverse = snapshot();
          pages.value = "1-2,3";
          pages.dispatchEvent(new Event("input", { bubbles: true }));
          states.selected = snapshot();
          format.value = "image/png";
          format.dispatchEvent(new Event("change", { bubbles: true }));
          states.png = snapshot();
          format.value = "image/jpeg";
          format.dispatchEvent(new Event("change", { bubbles: true }));
          quality.value = "82";
          quality.dispatchEvent(new Event("input", { bubbles: true }));
          states.jpeg = snapshot();
          return {
            states,
            sourceOptions: document.getElementById("pdf-image-source").options.length,
            scale: document.getElementById("pdf-image-scale").value
          };
        }
        """
    )
    page.evaluate(
        """
        () => {
          const state = window.__pdfResourceQa = {
            activeUrls: new Set(),
            activeWorkers: 0,
            statuses: []
          };
          const createObjectURL = URL.createObjectURL.bind(URL);
          const revokeObjectURL = URL.revokeObjectURL.bind(URL);
          URL.createObjectURL = (value) => {
            const url = createObjectURL(value);
            state.activeUrls.add(url);
            return url;
          };
          URL.revokeObjectURL = (url) => {
            state.activeUrls.delete(url);
            return revokeObjectURL(url);
          };
          const NativeWorker = Worker;
          function TrackingWorker(...args) {
            const worker = new NativeWorker(...args);
            state.activeWorkers += 1;
            const terminate = worker.terminate.bind(worker);
            let active = true;
            worker.terminate = () => {
              if (active) {
                active = false;
                state.activeWorkers -= 1;
              }
              return terminate();
            };
            return worker;
          }
          TrackingWorker.prototype = NativeWorker.prototype;
          Object.setPrototypeOf(TrackingWorker, NativeWorker);
          window.Worker = TrackingWorker;
          const status = document.getElementById("status-text");
          new MutationObserver(() => state.statuses.push(status.textContent))
            .observe(status, { childList: true, subtree: true });
        }
        """
    )

    with tempfile.TemporaryDirectory() as temporary_directory:
        temporary_path = Path(temporary_directory)
        page.evaluate(
            """
            () => {
              const pages = document.getElementById("pdf-image-pages");
              pages.value = "2";
              pages.dispatchEvent(new Event("input", { bubbles: true }));
              const format = document.getElementById("pdf-image-format");
              format.value = "image/png";
              format.dispatchEvent(new Event("change", { bubbles: true }));
              const scale = document.getElementById("pdf-image-scale");
              scale.value = "1";
              scale.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """
        )
        with page.expect_download() as png_download_info:
            page.click("#pdf-to-images")
        png_download = png_download_info.value
        png_path = temporary_path / png_download.suggested_filename
        png_download.save_as(png_path)
        page.wait_for_function(
            """
            () => document.getElementById("status-text")
              .textContent.includes("已將 1 頁轉成圖片")
            """
        )
        if png_path.name != "three-pages-page-002.png":
            raise RuntimeError(f"單頁檔名錯誤：{png_path.name}")
        if png_path.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
            raise RuntimeError("單頁輸出不是有效 PNG。")

        page.evaluate(
            """
            () => {
              window.__pdfResourceQa.statuses.length = 0;
              const pages = document.getElementById("pdf-image-pages");
              pages.value = "";
              pages.dispatchEvent(new Event("input", { bubbles: true }));
              const format = document.getElementById("pdf-image-format");
              format.value = "image/jpeg";
              format.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """
        )
        with page.expect_download() as zip_download_info:
            page.click("#pdf-to-images")
        zip_download = zip_download_info.value
        zip_path = temporary_path / zip_download.suggested_filename
        zip_download.save_as(zip_path)
        page.wait_for_function(
            """
            () => document.getElementById("status-text")
              .textContent.includes("已將 3 頁轉成圖片並打包 ZIP")
            """
        )
        with zipfile.ZipFile(zip_path) as archive:
            zip_names = archive.namelist()
            expected_names = [
                "001-three-pages-page-001.jpg",
                "002-three-pages-page-002.jpg",
                "003-three-pages-page-003.jpg",
            ]
            if zip_names != expected_names:
                raise RuntimeError(f"ZIP 檔名或順序錯誤：{zip_names}")
            for name in zip_names:
                image_bytes = archive.read(name)
                if image_bytes[:2] != b"\xff\xd8" or image_bytes[-2:] != b"\xff\xd9":
                    raise RuntimeError(f"ZIP 項目不是有效 JPG：{name}")
                with Image.open(BytesIO(image_bytes)) as image:
                    if image.getpixel((0, 0))[:3] != (255, 255, 255):
                        raise RuntimeError(f"JPG 背景不是白色：{name}")

        corrupt_path = temporary_path / "corrupt.pdf"
        corrupt_path.write_bytes(b"%PDF-1.7\nthis is not a complete PDF")
        page.set_input_files("#pdf-file-input", corrupt_path)
        page.wait_for_function(
            """
            () => document.getElementById("status-text")
              .textContent.includes("corrupt.pdf")
            """
        )
        corrupt_result = page.evaluate(
            """
            () => ({
              status: document.getElementById("status-text").textContent,
              itemCount: document.querySelectorAll("#pdf-list .pdf-item").length
            })
            """
        )
        if corrupt_result["itemCount"] != 1 or "損壞" not in corrupt_result["status"]:
            raise RuntimeError(f"損壞 PDF 處理錯誤：{corrupt_result}")

        encrypted_path = temporary_path / "encrypted.pdf"
        encrypted_writer = PdfWriter()
        encrypted_writer.add_blank_page(width=200, height=100)
        encrypted_writer.encrypt("test-password")
        with encrypted_path.open("wb") as encrypted_file:
            encrypted_writer.write(encrypted_file)
        page.set_input_files("#pdf-file-input", encrypted_path)
        page.wait_for_function(
            """
            () => document.getElementById("status-text")
              .textContent.includes("encrypted.pdf")
            """
        )
        encrypted_result = page.evaluate(
            """
            () => ({
              status: document.getElementById("status-text").textContent,
              itemCount: document.querySelectorAll("#pdf-list .pdf-item").length
            })
            """
        )
        if (
            encrypted_result["itemCount"] != 1
            or "加密或受密碼保護" not in encrypted_result["status"]
        ):
            raise RuntimeError(f"加密 PDF 處理錯誤：{encrypted_result}")

        page.evaluate(
            """
            async () => {
              const source = await PDFLib.PDFDocument.create();
              const rotatedPage = source.addPage([200, 100]);
              rotatedPage.setRotation(PDFLib.degrees(90));
              const transfer = new DataTransfer();
              transfer.items.add(
                new File([await source.save()], "rotated.pdf", {
                  type: "application/pdf"
                })
              );
              const input = document.getElementById("pdf-file-input");
              input.files = transfer.files;
              input.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """
        )
        page.wait_for_function(
            """
            () => document.querySelectorAll("#pdf-list .pdf-item").length === 2
            """
        )
        page.evaluate(
            """
            () => {
              const source = document.getElementById("pdf-image-source");
              source.value = source.options[source.options.length - 1].value;
              source.dispatchEvent(new Event("change", { bubbles: true }));
              const pages = document.getElementById("pdf-image-pages");
              pages.value = "1";
              pages.dispatchEvent(new Event("input", { bubbles: true }));
              const format = document.getElementById("pdf-image-format");
              format.value = "image/png";
              format.dispatchEvent(new Event("change", { bubbles: true }));
              const scale = document.getElementById("pdf-image-scale");
              scale.value = "1";
              scale.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """
        )
        with page.expect_download() as rotated_download_info:
            page.click("#pdf-to-images")
        rotated_download = rotated_download_info.value
        rotated_path = temporary_path / rotated_download.suggested_filename
        rotated_download.save_as(rotated_path)
        with Image.open(rotated_path) as rotated_image:
            if rotated_image.size != (100, 200):
                raise RuntimeError(f"旋轉頁面尺寸錯誤：{rotated_image.size}")

        page.evaluate(
            """
            async () => {
              const source = await PDFLib.PDFDocument.create();
              for (let index = 0; index < 24; index += 1) {
                const page = source.addPage([640, 900]);
                page.drawText(`Page ${index + 1}`, { x: 40, y: 840, size: 24 });
              }
              const transfer = new DataTransfer();
              transfer.items.add(
                new File([await source.save()], "large-24-pages.pdf", {
                  type: "application/pdf"
                })
              );
              const input = document.getElementById("pdf-file-input");
              input.files = transfer.files;
              input.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """
        )
        page.wait_for_function(
            """
            () => document.querySelectorAll("#pdf-list .pdf-item").length === 3
            """
        )
        page.evaluate(
            """
            () => {
              const source = document.getElementById("pdf-image-source");
              source.value = source.options[source.options.length - 1].value;
              source.dispatchEvent(new Event("change", { bubbles: true }));
              const pages = document.getElementById("pdf-image-pages");
              pages.value = "";
              pages.dispatchEvent(new Event("input", { bubbles: true }));
              const format = document.getElementById("pdf-image-format");
              format.value = "image/jpeg";
              format.dispatchEvent(new Event("change", { bubbles: true }));
              const scale = document.getElementById("pdf-image-scale");
              scale.value = "1";
              scale.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """
        )
        with page.expect_download(timeout=60_000) as large_download_info:
            page.click("#pdf-to-images")
        large_download = large_download_info.value
        large_path = temporary_path / large_download.suggested_filename
        large_download.save_as(large_path)
        with zipfile.ZipFile(large_path) as archive:
            large_names = archive.namelist()
            if len(large_names) != 24:
                raise RuntimeError(f"大型 PDF 輸出頁數錯誤：{len(large_names)}")
            if not large_names[0].endswith("-page-001.jpg"):
                raise RuntimeError(f"大型 PDF 首頁檔名錯誤：{large_names[0]}")
            if not large_names[-1].endswith("-page-024.jpg"):
                raise RuntimeError(f"大型 PDF 末頁檔名錯誤：{large_names[-1]}")

        page.evaluate(
            """
            () => {
              const originalToBlob = HTMLCanvasElement.prototype.toBlob;
              window.__pdfQaOriginalToBlob = originalToBlob;
              HTMLCanvasElement.prototype.toBlob = function(callback, type, quality) {
                const canvas = this;
                originalToBlob.call(
                  canvas,
                  (blob) => setTimeout(() => callback(blob), 150),
                  type,
                  quality
                );
              };
              const pages = document.getElementById("pdf-image-pages");
              pages.value = "";
              pages.dispatchEvent(new Event("input", { bubbles: true }));
              const scale = document.getElementById("pdf-image-scale");
              scale.value = "3";
              scale.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """
        )
        page.click("#pdf-to-images")
        page.wait_for_function(
            """
            () => document.getElementById("status-text")
              .textContent.includes("正在轉換第")
            """
        )
        page.click("#clear-workspace")
        page.wait_for_function(
            """
            () => document.querySelectorAll("#pdf-list .pdf-item").length === 0
              && document.getElementById("pdf-to-images").disabled
            """
        )
        page.evaluate(
            """
            () => {
              HTMLCanvasElement.prototype.toBlob = window.__pdfQaOriginalToBlob;
              delete window.__pdfQaOriginalToBlob;
            }
            """
        )

        page.evaluate(
            """
            async () => {
              const first = await PDFLib.PDFDocument.create();
              first.addPage([210, 110]);
              first.addPage([220, 120]);
              const second = await PDFLib.PDFDocument.create();
              second.addPage([310, 130]);
              const transfer = new DataTransfer();
              transfer.items.add(
                new File([await first.save()], "first.pdf", {
                  type: "application/pdf"
                })
              );
              transfer.items.add(
                new File([await second.save()], "second.pdf", {
                  type: "application/pdf"
                })
              );
              const input = document.getElementById("pdf-file-input");
              input.files = transfer.files;
              input.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """
        )
        page.wait_for_function(
            """
            () => document.querySelectorAll("#pdf-list .pdf-item").length === 2
              && !document.getElementById("merge-pdfs").disabled
            """
        )

        page.evaluate(
            """
            () => {
              const pages = document.getElementById("pdf-image-pages");
              pages.value = "1";
              pages.dispatchEvent(new Event("input", { bubbles: true }));
              const format = document.getElementById("pdf-image-format");
              format.value = "image/png";
              format.dispatchEvent(new Event("change", { bubbles: true }));
              const scale = document.getElementById("pdf-image-scale");
              scale.value = "1";
              scale.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """
        )
        with page.expect_download() as regression_image_download_info:
            page.click("#pdf-to-images")
        regression_image_download = regression_image_download_info.value
        regression_image_path = temporary_path / regression_image_download.suggested_filename
        regression_image_download.save_as(regression_image_path)
        if regression_image_path.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
            raise RuntimeError("回歸測試的 PDF 轉圖輸出無效。")

        with page.expect_download() as merge_download_info:
            page.click("#merge-pdfs")
        merge_download = merge_download_info.value
        merge_path = temporary_path / merge_download.suggested_filename
        merge_download.save_as(merge_path)
        merged_reader = PdfReader(merge_path)
        merged_sizes = [
            (int(page.mediabox.width), int(page.mediabox.height))
            for page in merged_reader.pages
        ]
        if merged_sizes != [(210, 110), (220, 120), (310, 130)]:
            raise RuntimeError(f"PDF 合併頁數或順序回歸：{merged_sizes}")

        page.evaluate(
            """
            () => {
              const ranges = document.getElementById("pdf-page-ranges");
              ranges.value = "2,1";
              ranges.dispatchEvent(new Event("input", { bubbles: true }));
              const mode = document.getElementById("pdf-split-mode");
              mode.value = "combined";
              mode.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """
        )
        with page.expect_download() as split_download_info:
            page.click("#split-pdf")
        split_download = split_download_info.value
        split_path = temporary_path / split_download.suggested_filename
        split_download.save_as(split_path)
        split_reader = PdfReader(split_path)
        split_sizes = [
            (int(page.mediabox.width), int(page.mediabox.height))
            for page in split_reader.pages
        ]
        if split_sizes != [(220, 120), (210, 110)]:
            raise RuntimeError(f"PDF 拆分選頁順序回歸：{split_sizes}")

        page.locator("#pdf-list .pdf-item").nth(1).get_by_role(
            "button", name="移除"
        ).click()
        if not page.locator("#merge-pdfs").is_disabled():
            raise RuntimeError("只剩一個 PDF 時，合併按鈕沒有停用。")

    page.wait_for_timeout(1200)
    resource_result = page.evaluate(
        """
        () => ({
          activeUrls: window.__pdfResourceQa.activeUrls.size,
          activeWorkers: window.__pdfResourceQa.activeWorkers,
          statuses: window.__pdfResourceQa.statuses
        })
        """
    )
    browser.close()

if page_errors:
    raise RuntimeError(f"頁面錯誤：{'；'.join(page_errors)}")
if external_requests:
    raise RuntimeError(f"外部請求：{'；'.join(external_requests)}")
if result["version"] != "6.1.200":
    raise RuntimeError(f"PDF.js 版本錯誤：{result['version']}")
if result["pages"] != 1 or result["width"] != 100 or result["height"] != 200:
    raise RuntimeError(f"PDF.js 文件讀取結果錯誤：{result}")
if result["workerBytes"] < 1_000_000:
    raise RuntimeError(f"Worker 內容不完整：{result['workerBytes']}")
if result["jpegType"] != "image/jpeg" or result["pngType"] != "image/png":
    raise RuntimeError(f"圖片 MIME 錯誤：{result}")
if result["whiteCorner"] != [255, 255, 255, 255]:
    raise RuntimeError(f"JPG 白底驗證錯誤：{result['whiteCorner']}")
if ui_result["sourceOptions"] != 1 or ui_result["scale"] != "2":
    raise RuntimeError(f"PDF 轉圖片來源或預設倍率錯誤：{ui_result}")
states = ui_result["states"]
if states["blank"]["buttonDisabled"] or "全部 3 頁" not in states["blank"]["validation"]:
    raise RuntimeError(f"空白頁碼沒有代表全部頁面：{states['blank']}")
if not states["over"]["buttonDisabled"] or "超出來源 PDF 的 3 頁" not in states["over"]["validation"]:
    raise RuntimeError(f"頁碼超界驗證錯誤：{states['over']}")
if states["over"]["invalid"] != "true":
    raise RuntimeError(f"頁碼超界未標示 aria-invalid：{states['over']}")
if not states["reverse"]["buttonDisabled"] or "起始頁不可大於結束頁" not in states["reverse"]["validation"]:
    raise RuntimeError(f"反向頁碼驗證錯誤：{states['reverse']}")
if states["selected"]["buttonDisabled"] or "已選 3 頁" not in states["selected"]["validation"]:
    raise RuntimeError(f"選頁驗證錯誤：{states['selected']}")
if not states["png"]["qualityHidden"]:
    raise RuntimeError(f"PNG 仍顯示 JPG 品質：{states['png']}")
if states["jpeg"]["qualityHidden"] or states["jpeg"]["qualityValue"] != "82%":
    raise RuntimeError(f"JPG 品質控制錯誤：{states['jpeg']}")
if resource_result["activeUrls"] != 0 or resource_result["activeWorkers"] != 0:
    raise RuntimeError(f"PDF.js 資源未清理：{resource_result}")
if not any("正在轉換第 1／3 頁" in status for status in resource_result["statuses"]):
    raise RuntimeError(f"缺少逐頁進度：{resource_result['statuses']}")
if not any("正在打包 3 張圖片" in status for status in resource_result["statuses"]):
    raise RuntimeError(f"缺少 ZIP 進度：{resource_result['statuses']}")

print({
    "pdfjs": result,
    "ui": ui_result,
    "downloads": {
        "single": "three-pages-page-002.png",
        "zip": zip_names,
    },
    "resources": resource_result,
})
