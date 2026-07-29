# create-std 第 1 條：需求 × TEST 證據 × QA 腳本佐證盤點

盤點日期：2026-07-29
方法：讀 `specs/stp.html` 追溯矩陣（23 條）、`specs/srs.html`／`specs/sdd.html` id="verification" 段落、`qa/*.browser.mjs` 與對應 `*_browser.py` 內容。

## 佐證分類原文出處

`stp.html` 本身沒有 `id="verification"` 區塊；三分類文字實際位於 `srs.html` 與 `sdd.html`：

> 「自動 QA、SDD 驗收紀錄與待驗證項目不可混為一談。」
> 「Chrome 桌面 file:// 自動 QA：圖片 1 MiB、PDF 轉圖／合併／拆分、PDF 圖片化壓縮及外部請求稽核。」
> 「基準 SDD 驗收紀錄但無獨立 QA：一般圖片轉換／ZIP／圖片轉 PDF、Markdown 編輯／安全／匯出／列印。」
> 「待驗證：手機 viewport、Firefox／Safari／Edge、Markdown 列印跨瀏覽器結果與實際 GitHub Pages 部署。」（srs.html id="verification"）

`sdd.html` id="verification" 表格逐項列出：

> TEST-RESOURCE-001／TEST-ERROR-001 — 三套 qa/*.browser.mjs — 已通過
> TEST-IMG-1MIB-001 — qa/image-under-1mb.browser.mjs — 已通過
> TEST-PDF-MERGE-001／SPLIT-001／IMAGE-001 — qa/pdfjs-embed.browser.mjs — 已通過
> TEST-PDF-COMP-001／002 — qa/pdf-compress.browser.mjs — 已通過
> TEST-BUILD-001 — npm run build:single＋離線 audit — 已通過
> TEST-SHELL／IMG-CONVERT／IMG-BATCH／IMG-PDF／MD-* — 完成的 SDD tasks 驗收紀錄 — 無獨立瀏覽器 QA
> TEST-RESPONSIVE-001／MD-PRINT-001 — 尚無完整專用證據 — 待驗證

`qa/` 目錄實際腳本（每組 `.mjs` 為 Playwright wrapper，呼叫同名 `_browser.py`）：

- `qa/image-under-1mb.browser.mjs` / `qa/image_under_1mb_browser.py`
- `qa/pdfjs-embed.browser.mjs` / `qa/pdfjs_embed_browser.py`
- `qa/pdf-compress.browser.mjs` / `qa/pdf_compress_browser.py`
- `qa/spec-docs.browser.mjs` / `qa/spec_docs_browser.py`（測 specs/ 文件本身，非產品功能，不能作任何 SRS 功能列佐證）
- `qa/stp.browser.mjs` / `qa/stp_browser.py`（同上，測 STP 文件本身）

qa/ 目錄**沒有**專屬 offline／privacy／security／responsive／build 的 `*.browser.mjs`；`image-under-1mb`、`pdfjs-embed`、`pdf-compress` 三支腳本各自監測 `page_errors` 與 `external_requests`，因此共同作為 TEST-RESOURCE-001／TEST-ERROR-001 的佐證來源。`TEST-BUILD-001` 的證據是 `npm run build:single` 建置流程＋離線 audit，不是 `*.browser.mjs` 形式。

## 23 條需求對照表

| # | SRS ID | TEST-* 代號 | 對應腳本 | 佐證強度 |
|---|--------|------------|---------|---------|
| 1 | SRS-FR-COM-001 | TEST-SHELL-001 | 無 | 只有 SDD tasks 驗收紀錄，無獨立腳本 |
| 2 | SRS-FR-COM-002 | TEST-RESOURCE-001 | image-under-1mb／pdfjs-embed／pdf-compress（共同的 page_errors／external_requests 監測） | 有獨立自動化腳本 |
| 3 | SRS-ERR-COM-001 | TEST-ERROR-001 | 同上三套 | 有獨立自動化腳本 |
| 4 | SRS-FR-IMG-001 | TEST-IMG-CONVERT-001 | 無 | 只有 SDD tasks 驗收紀錄，無獨立腳本 |
| 5 | SRS-FR-IMG-002 | TEST-IMG-CONVERT-002 | 無 | 只有 SDD tasks 驗收紀錄，無獨立腳本 |
| 6 | SRS-FR-IMG-003 | TEST-IMG-BATCH-001 | 無 | 只有 SDD tasks 驗收紀錄，無獨立腳本 |
| 7 | SRS-FR-IMG-004 | TEST-IMG-1MIB-001 | image-under-1mb.browser.mjs | 有獨立自動化腳本 |
| 8 | SRS-FR-IMG-005 | TEST-IMG-PDF-001 | 無 | 只有 SDD tasks 驗收紀錄，無獨立腳本 |
| 9 | SRS-FR-PDF-001 | TEST-PDF-MERGE-001 | pdfjs-embed.browser.mjs | 有獨立自動化腳本 |
| 10 | SRS-FR-PDF-002 | TEST-PDF-SPLIT-001 | pdfjs-embed.browser.mjs | 有獨立自動化腳本 |
| 11 | SRS-FR-PDF-003 | TEST-PDF-IMAGE-001 | pdfjs-embed.browser.mjs | 有獨立自動化腳本 |
| 12 | SRS-FR-PDF-004 | TEST-PDF-COMP-001 | pdf-compress.browser.mjs | 有獨立自動化腳本 |
| 13 | SRS-FR-PDF-005 | TEST-PDF-COMP-002 | pdf-compress.browser.mjs | 有獨立自動化腳本 |
| 14 | SRS-FR-MD-001 | TEST-MD-EDITOR-001 | 無 | 只有 SDD tasks 驗收紀錄，無獨立腳本 |
| 15 | SRS-FR-MD-002 | TEST-MD-SEC-001 | 無 | 只有 SDD tasks 驗收紀錄，無獨立腳本 |
| 16 | SRS-FR-MD-003 | TEST-MD-EXPORT-001 | 無 | 只有 SDD tasks 驗收紀錄，無獨立腳本 |
| 17 | SRS-FR-MD-004 | TEST-MD-PRINT-001 | 無 | 待驗證，尚無證據（跨瀏覽器列印） |
| 18 | SRS-NFR-PRIV-001 | TEST-OFFLINE-001 | 無專屬腳本；散見於三套 mjs 的 external_requests 檢查，非獨立測項 | 只有 SDD tasks 驗收紀錄，無獨立腳本 |
| 19 | SRS-NFR-OFF-001 | TEST-OFFLINE-001 | 同上 | 只有 SDD tasks 驗收紀錄，無獨立腳本 |
| 20 | SRS-NFR-SEC-001 | TEST-SEC-001 | 無 | 待驗證，尚無證據 |
| 21 | SRS-NFR-PERF-001 | TEST-RESOURCE-001 | 同第 2 列，三套 mjs 共同佐證 | 有獨立自動化腳本 |
| 22 | SRS-NFR-COMP-001 | TEST-RESPONSIVE-001 | 無 | 待驗證，尚無證據 |
| 23 | SRS-NFR-MAINT-001 | TEST-BUILD-001 | 無 `*.browser.mjs`；證據為 `npm run build:single` ＋離線 audit | 有獨立自動化證據（非 browser.mjs 形式，屬建置腳本） |

## 未找到 `qa/*.browser.mjs` 腳本佐證的 TEST 代號

TEST-SHELL-001、TEST-IMG-CONVERT-001、TEST-IMG-CONVERT-002、TEST-IMG-BATCH-001、TEST-IMG-PDF-001、TEST-MD-EDITOR-001、TEST-MD-SEC-001、TEST-MD-EXPORT-001、TEST-MD-PRINT-001、TEST-OFFLINE-001、TEST-SEC-001、TEST-RESPONSIVE-001（TEST-BUILD-001 另有非 mjs 形式的建置流程證據，不計入此清單）。

## 對後續任務的實際影響

- Task 3～6 撰寫案例時，凡對應上表「有獨立自動化腳本」的需求（COM-002、ERR-COM-001、IMG-004、PDF-001～005、NFR-PERF-001），案例的「自動化狀態」欄可標「已自動化」並附腳本檔名。
- 其餘 12 條需求（COM-001、IMG-001～003／005、MD-001～004、NFR-PRIV-001、NFR-OFF-001、NFR-SEC-001、NFR-COMP-001）一律標「規格完成、待自動化」或「僅人工」，不得標「已自動化」。
- NFR-MAINT-001 標「已自動化（建置腳本，非瀏覽器腳本）」，並註明證據為 `npm run build:single` 而非 QA browser 腳本。
