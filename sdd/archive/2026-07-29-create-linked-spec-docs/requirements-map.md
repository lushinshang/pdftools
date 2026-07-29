# PRD／SRS／SDD 共同追溯基準

## 來源優先順序

1. `readme.md` 的「目前功能」、「已知限制」與「目前專案狀態」代表現況。
2. `discuss.md` 是 append-only 決策歷史；同一議題有衝突時採較晚階段的決策。
3. `sdd/unified-document-tools/` 與 `sdd/archive/` 說明需求演進及驗收紀錄。
4. `document-tools.html`、建置腳本與 `qa/` 是現行實作及測試證據。
5. 歷史提案不得覆蓋後續修訂；Metadata 標示「已移除」，其餘未實作候選標示「未核准／未排程」。

## 共同術語

| 術語 | 統一定義 |
| :--- | :--- |
| 單一離線 HTML | `document-tools.html` 內嵌 CSS、JavaScript、固定版本依賴與 PDF.js Worker，可由 `file://` 直接開啟。 |
| 本機處理 | 檔案只在目前瀏覽器分頁的記憶體處理，不上傳後端、CDN、API、遙測或廣告服務。 |
| 圖片格式 | 只包含 PNG、JPG／JPEG、WebP；BMP 不在支援範圍。 |
| 1 MB 目標 | 介面用語為 1 MB，實際上限固定為 1 MiB（1,048,576 bytes）。 |
| PDF 圖片化壓縮 | PDF.js 將頁面渲染成白底 JPG，再由 jsPDF 依來源頁面尺寸、方向及順序重建的有損流程。 |
| 已完成 | 功能已實作且相關 SDD 任務已完成；基準 SDD 可保留於現行路徑，後續需求則可完成歸檔。 |
| 已移除 | 曾實作或規劃，但被後續核准需求移除；不得列為目前功能。 |
| 未核准／未排程 | 只出現在討論或未來候選，沒有可執行的現行 SDD。 |

## 穩定 ID 規則

- PRD：`PRD-FR-*`、`PRD-NFR-*`、`PRD-OOS-*`
- SRS：`SRS-FR-*`、`SRS-NFR-*`、`SRS-ERR-*`、`SRS-AC-*`
- SDD：`SDD-CMP-*`、`SDD-FLW-*`、`SDD-DAT-*`、`SDD-SEC-*`、`SDD-DEP-*`
- 測試：`TEST-*`
- HTML anchor 一律使用相同 ID 的小寫形式，例如 `PRD-FR-PDF-004` 對應 `id="prd-fr-pdf-004"`。
- ID 建立後不得因章節排序改變而重編；需求被移除時保留 ID 並改狀態。

## 主追溯矩陣

| 產品需求 | 系統需求 | 設計元件／流程 | 測試證據 | 狀態 |
| :--- | :--- | :--- | :--- | :--- |
| PRD-FR-COM-001 三工作區與 Hash 導覽 | SRS-FR-COM-001 | SDD-CMP-SHELL-001、SDD-FLW-NAV-001 | TEST-SHELL-001 | 已完成 |
| PRD-FR-COM-002 清除、狀態與安全下載 | SRS-FR-COM-002 | SDD-CMP-RESOURCE-001、SDD-FLW-CLEAR-001 | TEST-RESOURCE-001 | 已完成 |
| PRD-FR-COM-003 錯誤隔離、禁止假成功與不完整下載 | SRS-ERR-COM-001 | SDD-FLW-ERROR-001、SDD-CMP-RESOURCE-001 | TEST-ERROR-001 | 已完成 |
| PRD-FR-IMG-001 PNG／JPG／WebP 轉換 | SRS-FR-IMG-001 | SDD-CMP-IMAGE-PIPELINE-001 | TEST-IMG-CONVERT-001 | 已完成 |
| PRD-FR-IMG-002 尺寸、比例、品質、一般壓縮與 JPG 背景 | SRS-FR-IMG-002 | SDD-CMP-IMAGE-PIPELINE-001 | TEST-IMG-CONVERT-002 | 已完成 |
| PRD-FR-IMG-003 單張與批次 ZIP | SRS-FR-IMG-003 | SDD-CMP-IMAGE-OUTPUT-001 | TEST-IMG-BATCH-001 | 已完成 |
| PRD-FR-IMG-004 自動壓縮至 1 MiB | SRS-FR-IMG-004 | SDD-CMP-IMAGE-TARGET-001、SDD-FLW-IMAGE-TARGET-001 | TEST-IMG-1MIB-001 | 已完成 |
| PRD-FR-IMG-005 圖片排序轉 PDF | SRS-FR-IMG-005 | SDD-CMP-IMAGE-PDF-001 | TEST-IMG-PDF-001 | 已完成 |
| PRD-FR-PDF-001 兩檔以上排序合併 | SRS-FR-PDF-001 | SDD-CMP-PDF-MANAGER-001、SDD-CMP-PDF-MERGE-001 | TEST-PDF-MERGE-001 | 已完成 |
| PRD-FR-PDF-002 頁碼驗證與拆分 | SRS-FR-PDF-002 | SDD-CMP-PDF-SPLIT-001、SDD-FLW-PAGE-RANGE-001 | TEST-PDF-SPLIT-001 | 已完成 |
| PRD-FR-PDF-003 PDF 轉 JPG／PNG | SRS-FR-PDF-003 | SDD-CMP-PDF-RASTER-001、SDD-CMP-PDF-IMAGE-OUTPUT-001 | TEST-PDF-IMAGE-001 | 已完成 |
| PRD-FR-PDF-004 PDF 圖片化壓縮 | SRS-FR-PDF-004 | SDD-CMP-PDF-RASTER-001、SDD-CMP-PDF-COMPRESS-001、SDD-FLW-PDF-COMPRESS-001 | TEST-PDF-COMP-001 | 已完成 |
| PRD-FR-PDF-005 圖片化確認與結果揭露 | SRS-FR-PDF-005 | SDD-CMP-PDF-COMPRESS-UI-001 | TEST-PDF-COMP-002 | 已完成 |
| PRD-FR-MD-001 Markdown 載入、編輯與儲存 | SRS-FR-MD-001 | SDD-CMP-MARKDOWN-001 | TEST-MD-EDITOR-001 | 已完成 |
| PRD-FR-MD-002 安全即時預覽 | SRS-FR-MD-002 | SDD-CMP-MARKDOWN-SANITIZE-001、SDD-SEC-MARKDOWN-001 | TEST-MD-SEC-001 | 已完成 |
| PRD-FR-MD-003 匯出獨立 HTML | SRS-FR-MD-003 | SDD-CMP-MARKDOWN-EXPORT-001 | TEST-MD-EXPORT-001 | 已完成 |
| PRD-FR-MD-004 瀏覽器列印／另存 PDF | SRS-FR-MD-004 | SDD-FLW-MARKDOWN-PRINT-001 | TEST-MD-PRINT-001 | 已完成 |
| PRD-NFR-PRIV-001 本機處理、零上傳 | SRS-NFR-PRIV-001 | SDD-SEC-LOCAL-001 | TEST-OFFLINE-001 | 已完成 |
| PRD-NFR-OFF-001 單檔離線與 Pages | SRS-NFR-OFF-001 | SDD-DEP-SINGLE-HTML-001 | TEST-OFFLINE-001 | 已完成 |
| PRD-NFR-SEC-001 CSP 與輸入／輸出安全 | SRS-NFR-SEC-001 | SDD-SEC-CSP-001、SDD-SEC-MARKDOWN-001 | TEST-SEC-001 | 已完成 |
| PRD-NFR-PERF-001 逐項處理與資源釋放 | SRS-NFR-PERF-001 | SDD-CMP-RESOURCE-001、SDD-FLW-PDF-LIFECYCLE-001 | TEST-RESOURCE-001 | 已完成 |
| PRD-NFR-COMP-001 響應式與瀏覽器相容 | SRS-NFR-COMP-001 | SDD-DEP-BROWSER-001 | TEST-RESPONSIVE-001 | Chrome 桌面功能已驗證；手機響應式與其他瀏覽器待驗證 |
| PRD-NFR-MAINT-001 固定版本與可重現建置 | SRS-NFR-MAINT-001 | SDD-DEP-BUILD-001 | TEST-BUILD-001 | 已完成 |

## 測試證據登錄

| 測試 ID | 證據來源 | 類型 | 已執行環境 | 狀態 |
| :--- | :--- | :--- | :--- | :--- |
| TEST-SHELL-001 | `sdd/unified-document-tools/tasks.md` 第 2、9 條 | SDD 驗收紀錄 | 未記載實際互動式瀏覽器 | 已記錄；無獨立 QA 腳本 |
| TEST-RESOURCE-001 | `qa/image-under-1mb.browser.mjs`、`qa/pdfjs-embed.browser.mjs`、`qa/pdf-compress.browser.mjs` | 自動瀏覽器 QA | Chrome 桌面 `file://` | 已通過 |
| TEST-ERROR-001 | 上述三套 QA 的損壞、部分失敗、加密、超界與記憶體情境 | 自動瀏覽器 QA | Chrome 桌面 `file://` | 已通過 |
| TEST-IMG-CONVERT-001 | `sdd/unified-document-tools/tasks.md` 第 3 條 | SDD 驗收紀錄 | 未記載實際互動式瀏覽器 | 已記錄；無獨立 QA 腳本 |
| TEST-IMG-CONVERT-002 | `sdd/unified-document-tools/tasks.md` 第 3 條、`qa/image-under-1mb.browser.mjs` 的格式／背景檢查 | SDD 紀錄＋部分自動 QA | Chrome 桌面 `file://` | 已通過涵蓋情境 |
| TEST-IMG-BATCH-001 | `sdd/unified-document-tools/tasks.md` 第 3 條 | SDD 驗收紀錄 | 未記載實際互動式瀏覽器 | 已記錄；無獨立 QA 腳本 |
| TEST-IMG-1MIB-001 | `qa/image-under-1mb.browser.mjs` | 自動瀏覽器 QA | Chrome 桌面 `file://` | 已通過 |
| TEST-IMG-PDF-001 | `sdd/unified-document-tools/tasks.md` 第 4 條 | SDD 驗收紀錄 | 未記載實際互動式瀏覽器 | 已記錄；無獨立 QA 腳本 |
| TEST-PDF-MERGE-001 | `qa/pdfjs-embed.browser.mjs` | 自動瀏覽器 QA | Chrome 桌面 `file://` | 已通過 |
| TEST-PDF-SPLIT-001 | `qa/pdfjs-embed.browser.mjs` | 自動瀏覽器 QA | Chrome 桌面 `file://` | 已通過 |
| TEST-PDF-IMAGE-001 | `qa/pdfjs-embed.browser.mjs` | 自動瀏覽器 QA | Chrome 桌面 `file://` | 已通過 |
| TEST-PDF-COMP-001 | `qa/pdf-compress.browser.mjs` 的頁面、預設與檔案檢查 | 自動瀏覽器 QA | Chrome 桌面 `file://` | 已通過 |
| TEST-PDF-COMP-002 | `qa/pdf-compress.browser.mjs` 的警告、確認、未縮小與錯誤檢查 | 自動瀏覽器 QA | Chrome 桌面 `file://` | 已通過 |
| TEST-MD-EDITOR-001 | `sdd/unified-document-tools/tasks.md` 第 8 條 | SDD 驗收紀錄 | 未記載實際互動式瀏覽器 | 已記錄；無獨立 QA 腳本 |
| TEST-MD-SEC-001 | `sdd/unified-document-tools/tasks.md` 第 8 條 | SDD 驗收紀錄 | 未記載實際互動式瀏覽器 | 已記錄；無獨立 QA 腳本 |
| TEST-MD-EXPORT-001 | `sdd/unified-document-tools/tasks.md` 第 8 條 | SDD 驗收紀錄 | 未記載實際互動式瀏覽器 | 已記錄；無獨立 QA 腳本 |
| TEST-MD-PRINT-001 | `sdd/unified-document-tools/tasks.md` 第 8 條 | SDD 驗收紀錄 | 未記載實際互動式瀏覽器 | 已記錄；需另做人工與跨瀏覽器驗證 |
| TEST-OFFLINE-001 | 三套自動 QA 的外部請求稽核、`sdd/unified-document-tools/tasks.md` 第 9 條 | 自動 QA＋SDD 紀錄 | Chrome 桌面 `file://` | 已通過 Chrome 情境 |
| TEST-SEC-001 | HTML CSP 靜態檢查、三套 QA 外部請求與錯誤稽核 | 靜態＋自動 QA | Chrome 桌面 `file://` | 已通過現有範圍 |
| TEST-RESPONSIVE-001 | 無既有專用截圖證據 | 待執行 | 手機 viewport、其他瀏覽器 | 待驗證 |
| TEST-BUILD-001 | `npm run build:single` 連續兩次雜湊、`npm audit --offline --omit=dev` | 建置／靜態檢查 | 本機 Node.js | 已通過 |

## 非範圍與歷史狀態

| ID | 項目 | 狀態與理由 |
| :--- | :--- | :--- |
| PRD-OOS-001 | OCR | 未核准／未排程；未加入 Tesseract、OCR WASM 或語言模型。 |
| PRD-OOS-002 | PDF 文字擷取 | 未核准／未排程；PDF.js 目前只用於頁面渲染。 |
| PRD-OOS-003 | PDF 頁面縮圖 | 未核准／未排程。 |
| PRD-OOS-004 | PDF 加密／解密 | 未核准／未排程；現行 pdf-lib 不支援此需求。 |
| PRD-OOS-005 | Service Worker／PWA | 未核准／未排程；目前以單一 HTML 及 GitHub Pages 為目標。 |
| PRD-OOS-006 | PDF Metadata | 已移除；由 `simplify-pdf-tools` 決策取代早期實作。 |
| PRD-OOS-007 | BMP | 已取消；目前圖片格式只支援 PNG、JPG／JPEG、WebP。 |

## 共同文件規則

- 三份 HTML 的頂部文件導覽固定為 `prd.html`、`srs.html`、`sdd.html`。
- 每張需求卡顯示自身 ID、狀態、上游與下游連結；連結文字不得只寫「這裡」。
- 三份文件都顯示同一份追溯矩陣的相關視角，不複製與自身責任無關的完整敘述。
- PRD 說明使用者價值與範圍；SRS 使用可測的「系統必須」敘述；SDD 描述現行實作方法與限制。
- QA 檔案是測試證據，不宣稱未實際執行的瀏覽器或部署環境已通過。
