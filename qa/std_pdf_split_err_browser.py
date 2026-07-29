"""
STD-PDF-002-03: 多群組拆分，第二組超出頁數 → 整體驗證失敗，不產生部分輸出
"""
from pathlib import Path

from playwright.sync_api import sync_playwright


HTML_URL = (Path(__file__).parent.parent / "document-tools.html").resolve().as_uri()


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        headless=True,
        executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    )
    page_errors = []
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    page.goto(HTML_URL)
    page.wait_for_load_state("load")
    page.click("#tab-pdf")

    # 建立 3 頁 PDF 並載入
    page.evaluate(
        """
        async () => {
          const doc = await PDFLib.PDFDocument.create();
          doc.addPage([200, 300]);
          doc.addPage([200, 300]);
          doc.addPage([200, 300]);
          const bytes = await doc.save();
          const transfer = new DataTransfer();
          transfer.items.add(new File([bytes], "three-pages.pdf", { type: "application/pdf" }));
          const input = document.getElementById("pdf-file-input");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
        """
    )
    page.wait_for_function(
        "() => document.getElementById('status-text').textContent.includes('已載入 1 個 PDF')"
    )

    # 選擇拆分來源，設定「逗號分組各成 PDF」
    page.select_option("#pdf-split-source", index=0)
    page.select_option("#pdf-split-mode", "groups")

    # 輸入 "1,5"（第一組合法，第二組 5 超出 3 頁）
    page.fill("#pdf-page-ranges", "1,5")
    page.wait_for_timeout(300)

    validation = page.locator("#pdf-split-validation").text_content()
    split_disabled = page.evaluate(
        "() => document.getElementById('split-pdf').disabled"
    )

    # 驗證：按鈕應停用，且驗證訊息應說明哪一組有問題
    assert split_disabled, (
        f"輸入 '1,5'（第二組超出頁數）時 split-pdf 按鈕應停用，validation='{validation}'"
    )
    assert validation and len(validation) > 5, f"應有驗證錯誤說明，得 '{validation}'"

    browser.close()

print({
    "case": "STD-PDF-002-03",
    "status": "pass",
    "validationMessage": validation,
    "splitButtonDisabled": split_disabled,
    "pageErrors": page_errors,
})
