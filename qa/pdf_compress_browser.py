from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter


html_url = (Path(__file__).parent.parent / "document-tools.html").resolve().as_uri()
page_errors = []
external_requests = []

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        headless=True,
        executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    )
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.on(
        "request",
        lambda request: external_requests.append(request.url)
        if request.url.startswith(("http://", "https://"))
        else None,
    )
    page.goto(html_url)
    page.click("#tab-pdf")

    initial = page.evaluate(
        """
        () => ({
          warningVisible:
            document.getElementById("pdf-compress-warning").getClientRects().length > 0,
          warning: document.getElementById("pdf-compress-warning").textContent,
          confirmationDisabled:
            document.getElementById("pdf-compress-confirm").disabled,
          compressDisabled: document.getElementById("compress-pdf").disabled,
          resultHidden: document.getElementById("pdf-compress-result").hidden,
          presets: [...document.getElementById("pdf-compress-preset").options]
            .map((option) => option.textContent)
        })
        """
    )

    page.evaluate(
        """
        async () => {
          const first = await PDFLib.PDFDocument.create();
          first.addPage([200, 300]);
          first.addPage([400, 200]);
          first.addPage([250, 250]);
          const second = await PDFLib.PDFDocument.create();
          second.addPage([300, 150]);
          const transfer = new DataTransfer();
          transfer.items.add(
            new File([await first.save()], "first.pdf", { type: "application/pdf" })
          );
          transfer.items.add(
            new File([await second.save()], "second.pdf", { type: "application/pdf" })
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
    loaded = page.evaluate(
        """
        () => ({
          sourceCount: document.getElementById("pdf-compress-source").options.length,
          confirmationDisabled:
            document.getElementById("pdf-compress-confirm").disabled,
          confirmationChecked:
            document.getElementById("pdf-compress-confirm").checked,
          compressDisabled: document.getElementById("compress-pdf").disabled,
          validation: document.getElementById("pdf-compress-validation").textContent
        })
        """
    )
    preset_notes = {}
    for preset in ("clear", "balanced", "small"):
        page.select_option("#pdf-compress-preset", preset)
        preset_notes[preset] = page.locator("#pdf-compress-preset-note").text_content()
    page.select_option("#pdf-compress-preset", "balanced")

    page.check("#pdf-compress-confirm")
    confirmed = page.evaluate(
        """
        () => ({
          confirmationChecked:
            document.getElementById("pdf-compress-confirm").checked,
          compressDisabled: document.getElementById("compress-pdf").disabled,
          validation: document.getElementById("pdf-compress-validation").textContent
        })
        """
    )
    page.evaluate(
        """
        () => {
          const status = document.getElementById("status-text");
          window.__pdfCompressStatuses = [];
          new MutationObserver(() => {
            window.__pdfCompressStatuses.push(status.textContent);
          }).observe(status, { childList: true, subtree: true });
        }
        """
    )
    page.click("#compress-pdf")
    page.wait_for_function(
        """
        () => !document.getElementById("pdf-compress-result").hidden
          && document.getElementById("pdf-compress-result-summary")
            .textContent.includes("3 頁")
        """
    )
    processing = page.evaluate(
        """
        () => ({
          title: document.getElementById("pdf-compress-result-title").textContent,
          summary: document.getElementById("pdf-compress-result-summary").textContent,
          warning: document.getElementById("pdf-compress-result-warning").textContent,
          notSmaller:
            document.getElementById("pdf-compress-result")
              .classList.contains("is-not-smaller"),
          downloadDisabled:
            document.getElementById("download-compressed-pdf").disabled,
          statuses: window.__pdfCompressStatuses
        })
        """
    )
    with TemporaryDirectory() as temporary_directory:
        with page.expect_download() as download_info:
            page.click("#download-compressed-pdf")
        downloaded_path = Path(temporary_directory) / download_info.value.suggested_filename
        download_info.value.save_as(downloaded_path)
        downloaded_pdf = PdfReader(downloaded_path)
        downloaded_sizes = [
            (
                round(float(pdf_page.mediabox.width)),
                round(float(pdf_page.mediabox.height)),
            )
            for pdf_page in downloaded_pdf.pages
        ]

    page.select_option("#pdf-compress-source", index=1)
    source_changed = page.evaluate(
        """
        () => ({
          confirmationChecked:
            document.getElementById("pdf-compress-confirm").checked,
          compressDisabled: document.getElementById("compress-pdf").disabled,
          resultHidden: document.getElementById("pdf-compress-result").hidden
        })
        """
    )

    page.check("#pdf-compress-confirm")
    page.click("#clear-workspace")
    cleared = page.evaluate(
        """
        () => ({
          confirmationDisabled:
            document.getElementById("pdf-compress-confirm").disabled,
          confirmationChecked:
            document.getElementById("pdf-compress-confirm").checked,
          compressDisabled: document.getElementById("compress-pdf").disabled,
          preset: document.getElementById("pdf-compress-preset").value,
          resultHidden: document.getElementById("pdf-compress-result").hidden
        })
        """
    )

    with TemporaryDirectory() as invalid_directory:
        invalid_path = Path(invalid_directory)
        corrupt_path = invalid_path / "corrupt.pdf"
        corrupt_path.write_bytes(b"%PDF-1.7\nincomplete")
        encrypted_path = invalid_path / "encrypted.pdf"
        encrypted_writer = PdfWriter()
        encrypted_writer.add_blank_page(width=200, height=100)
        encrypted_writer.encrypt("test-password")
        with encrypted_path.open("wb") as encrypted_file:
            encrypted_writer.write(encrypted_file)
        empty_path = invalid_path / "empty.pdf"
        empty_writer = PdfWriter()
        with empty_path.open("wb") as empty_file:
            empty_writer.write(empty_file)
        page.set_input_files(
            "#pdf-file-input",
            [corrupt_path, encrypted_path, empty_path],
        )
        page.wait_for_function(
            """
            () => document.getElementById("status-text").textContent.includes("empty.pdf")
            """
        )
        invalid_result = page.evaluate(
            """
            () => ({
              status: document.getElementById("status-text").textContent,
              itemCount: document.querySelectorAll("#pdf-list .pdf-item").length,
              compressDisabled: document.getElementById("compress-pdf").disabled,
              resultHidden: document.getElementById("pdf-compress-result").hidden
            })
            """
        )

    page.evaluate(
        """
        async () => {
          const canvas = document.createElement("canvas");
          canvas.width = 900;
          canvas.height = 900;
          const context = canvas.getContext("2d");
          const pixels = context.createImageData(canvas.width, canvas.height);
          let seed = 123456789;
          for (let index = 0; index < pixels.data.length; index += 4) {
            seed = (1664525 * seed + 1013904223) >>> 0;
            pixels.data[index] = seed & 255;
            pixels.data[index + 1] = (seed >>> 8) & 255;
            pixels.data[index + 2] = (seed >>> 16) & 255;
            pixels.data[index + 3] = 255;
          }
          context.putImageData(pixels, 0, 0);
          const pngBlob = await new Promise((resolve, reject) => {
            canvas.toBlob(
              (blob) => blob ? resolve(blob) : reject(new Error("無法建立掃描測試圖")),
              "image/png"
            );
          });
          const scan = await PDFLib.PDFDocument.create();
          const scanImage = await scan.embedPng(await pngBlob.arrayBuffer());
          const scanPage = scan.addPage([450, 450]);
          scanPage.drawImage(scanImage, { x: 0, y: 0, width: 450, height: 450 });

          const text = await PDFLib.PDFDocument.create();
          const textPage = text.addPage([320, 240]);
          textPage.drawText("Selectable source text", { x: 35, y: 170, size: 24 });

          const large = await PDFLib.PDFDocument.create();
          for (let index = 0; index < 12; index += 1) {
            const page = large.addPage([500, 700]);
            page.drawText(`Large document page ${index + 1}`, {
              x: 35,
              y: 640,
              size: 22
            });
          }

          const transfer = new DataTransfer();
          transfer.items.add(
            new File([await scan.save()], "scan.pdf", { type: "application/pdf" })
          );
          transfer.items.add(
            new File([await text.save()], "text.pdf", { type: "application/pdf" })
          );
          transfer.items.add(
            new File([await large.save()], "large-12-pages.pdf", {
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

    def run_compression(source_index, preset, output_directory):
        page.select_option("#pdf-compress-source", index=source_index)
        page.select_option("#pdf-compress-preset", preset)
        if not page.is_checked("#pdf-compress-confirm"):
            page.check("#pdf-compress-confirm")
        page.evaluate("window.__pdfCompressStatuses = []")
        page.click("#compress-pdf")
        page.wait_for_function(
            """
            () => !document.getElementById("pdf-compress-result").hidden
              && !document.getElementById("download-compressed-pdf").disabled
            """,
            timeout=60_000,
        )
        result = page.evaluate(
            """
            () => ({
              title: document.getElementById("pdf-compress-result-title").textContent,
              summary: document.getElementById("pdf-compress-result-summary").textContent,
              warning: document.getElementById("pdf-compress-result-warning").textContent,
              isSmaller:
                document.getElementById("pdf-compress-result")
                  .classList.contains("is-smaller"),
              workerReleased:
                pdfjsLib.GlobalWorkerOptions.workerPort === null,
              statuses: window.__pdfCompressStatuses
            })
            """
        )
        with page.expect_download() as result_download_info:
            page.click("#download-compressed-pdf")
        result_download = result_download_info.value
        result_path = output_directory / (
            f"{preset}-{source_index}-{result_download.suggested_filename}"
        )
        result_download.save_as(result_path)
        result["path"] = result_path
        result["size"] = result_path.stat().st_size
        return result

    with TemporaryDirectory() as result_directory:
        result_path = Path(result_directory)
        scan_results = {
            preset: run_compression(0, preset, result_path)
            for preset in ("clear", "balanced", "small")
        }
        text_result = run_compression(1, "balanced", result_path)
        text_reader = PdfReader(text_result["path"])
        text_output = "".join(pdf_page.extract_text() or "" for pdf_page in text_reader.pages)
        large_result = run_compression(2, "small", result_path)
        large_page_count = len(PdfReader(large_result["path"]).pages)

        page.evaluate(
            """
            () => {
              window.__pdfQaOriginalJsPdf = window.jspdf.jsPDF;
              const OriginalJsPdf = window.__pdfQaOriginalJsPdf;
              window.jspdf.jsPDF = function(...args) {
                const documentPdf = new OriginalJsPdf(...args);
                documentPdf.output = () => {
                  throw new RangeError("Array buffer allocation failed");
                };
                return documentPdf;
              };
            }
            """
        )
        page.click("#compress-pdf")
        page.wait_for_function(
            """
            () => document.getElementById("status-text")
              .textContent.includes("瀏覽器記憶體不足")
            """,
            timeout=60_000,
        )
        memory_result = page.evaluate(
            """
            () => ({
              status: document.getElementById("status-text").textContent,
              resultHidden: document.getElementById("pdf-compress-result").hidden,
              downloadDisabled:
                document.getElementById("download-compressed-pdf").disabled,
              workerReleased:
                pdfjsLib.GlobalWorkerOptions.workerPort === null
            })
            """
        )
        page.evaluate(
            """
            () => {
              window.jspdf.jsPDF = window.__pdfQaOriginalJsPdf;
              delete window.__pdfQaOriginalJsPdf;
            }
            """
        )
    browser.close()

if page_errors:
    raise RuntimeError(f"頁面錯誤：{'；'.join(page_errors)}")
if external_requests:
    raise RuntimeError(f"外部請求：{'；'.join(external_requests)}")
required_warning_phrases = [
    "每一頁都會轉成圖片",
    "文字可能無法選取或搜尋",
    "連結、表單、註解、附件、書籤、數位簽章及無障礙結構不會保留",
    "請保留原始 PDF",
]
if not initial["warningVisible"] or any(
    phrase not in initial["warning"] for phrase in required_warning_phrases
):
    raise RuntimeError(f"常駐警告不完整：{initial}")
if initial["presets"] != ["清晰", "平衡", "較小"]:
    raise RuntimeError(f"壓縮預設錯誤：{initial['presets']}")
expected_preset_phrases = {
    "clear": ("清晰", "偏重頁面細節", "不保證"),
    "balanced": ("平衡", "兼顧頁面細節與檔案大小", "不保證"),
    "small": ("較小", "細字與線條可能較模糊", "不保證"),
}
for preset, phrases in expected_preset_phrases.items():
    if any(phrase not in preset_notes[preset] for phrase in phrases):
        raise RuntimeError(f"壓縮預設說明錯誤：{preset_notes}")
if not initial["confirmationDisabled"] or not initial["compressDisabled"]:
    raise RuntimeError(f"無來源時控制狀態錯誤：{initial}")
if not initial["resultHidden"]:
    raise RuntimeError("尚未壓縮時不應顯示結果摘要。")
if (
    loaded["sourceCount"] != 2
    or loaded["confirmationDisabled"]
    or loaded["confirmationChecked"]
    or not loaded["compressDisabled"]
):
    raise RuntimeError(f"載入來源後的確認狀態錯誤：{loaded}")
if not confirmed["confirmationChecked"] or confirmed["compressDisabled"]:
    raise RuntimeError(f"勾選後按鈕狀態錯誤：{confirmed}")
if "已確認圖片化限制" not in confirmed["validation"]:
    raise RuntimeError(f"勾選後提示錯誤：{confirmed}")
if (
    "輸出未縮小" not in processing["title"]
    or "來源 " not in processing["summary"]
    or "輸出 " not in processing["summary"]
    or "縮減比例：未縮小" not in processing["summary"]
    or "3 頁" not in processing["summary"]
    or "此檔案為圖片化 PDF" not in processing["warning"]
    or not processing["notSmaller"]
):
    raise RuntimeError(f"圖片化處理結果錯誤：{processing}")
if processing["downloadDisabled"]:
    raise RuntimeError("圖片化 PDF 完成後，下載按鈕沒有啟用。")
if downloaded_sizes != [(200, 300), (400, 200), (250, 250)]:
    raise RuntimeError(f"下載 PDF 的頁面尺寸或順序錯誤：{downloaded_sizes}")
for page_number in (1, 2, 3):
    expected_progress = f"正在圖片化壓縮第 {page_number}／3 頁"
    if not any(expected_progress in status for status in processing["statuses"]):
        raise RuntimeError(f"缺少逐頁進度 {expected_progress}：{processing['statuses']}")
if source_changed["confirmationChecked"] or not source_changed["compressDisabled"]:
    raise RuntimeError(f"更換來源沒有重設確認：{source_changed}")
if (
    not cleared["confirmationDisabled"]
    or cleared["confirmationChecked"]
    or not cleared["compressDisabled"]
    or cleared["preset"] != "balanced"
    or not cleared["resultHidden"]
):
    raise RuntimeError(f"清除工作區沒有重設壓縮控制：{cleared}")
if (
    invalid_result["itemCount"] != 0
    or not invalid_result["compressDisabled"]
    or not invalid_result["resultHidden"]
    or "損壞" not in invalid_result["status"]
    or "加密或受密碼保護" not in invalid_result["status"]
    or "不含可合併的頁面" not in invalid_result["status"]
):
    raise RuntimeError(f"無效 PDF 的處理錯誤：{invalid_result}")
if not all(result["isSmaller"] for result in scan_results.values()):
    raise RuntimeError(f"掃描 PDF 沒有在三個預設下縮小：{scan_results}")
scan_sizes = [scan_results[preset]["size"] for preset in ("clear", "balanced", "small")]
if not (scan_sizes[0] > scan_sizes[1] > scan_sizes[2]):
    raise RuntimeError(f"三個預設的受控輸出大小順序錯誤：{scan_sizes}")
if any(
    "此檔案為圖片化 PDF" not in result["warning"]
    or not result["workerReleased"]
    for result in scan_results.values()
):
    raise RuntimeError(f"掃描 PDF 結果或資源清理錯誤：{scan_results}")
if text_output:
    raise RuntimeError(f"文字型 PDF 輸出仍含可選文字：{text_output!r}")
if "此檔案為圖片化 PDF" not in text_result["warning"]:
    raise RuntimeError(f"文字型 PDF 缺少圖片化提示：{text_result}")
if (
    large_page_count != 12
    or not large_result["workerReleased"]
    or not any("第 1／12 頁" in status for status in large_result["statuses"])
    or not any("第 12／12 頁" in status for status in large_result["statuses"])
):
    raise RuntimeError(f"大型多頁 PDF 驗證錯誤：{large_result}")
if (
    not memory_result["resultHidden"]
    or not memory_result["downloadDisabled"]
    or not memory_result["workerReleased"]
):
    raise RuntimeError(f"記憶體錯誤後沒有完整清理：{memory_result}")

print({
    "initial": initial,
    "loaded": loaded,
    "presetNotes": preset_notes,
    "confirmed": confirmed,
    "processing": processing,
    "downloadedSizes": downloaded_sizes,
    "sourceChanged": source_changed,
    "cleared": cleared,
    "invalidResult": invalid_result,
    "scanSizes": scan_sizes,
    "textOutput": text_output,
    "largePageCount": large_page_count,
    "memoryResult": memory_result,
    "pageErrors": page_errors,
    "externalRequests": external_requests,
})
