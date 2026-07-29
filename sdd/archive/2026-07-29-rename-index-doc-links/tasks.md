# rename-index-doc-links 任務

- [x] 1. `git mv document-tools.html index.html`；更新 `scripts/embed-dependencies.mjs` 的 `htmlPath` 與完成訊息文字；重跑 `npm run build:single` 確認建置流程對新檔名正常運作（含連續兩次建置雜湊一致的既有回歸標準）。
- [x] 2. 修復 `scripts/build-spec-docs.mjs` 與現行 `specs/srs.html`／`specs/sdd.html` 的漂移：補齊 F-001（magic bytes）、F-002（DOMPurify/CSP 分工）的資料，並把腳本內所有 `document-tools.html` 字串改為 `index.html`；重新執行並用 `diff` 比對確認只有預期變動。
- [x] 3. 更新 `specs/std.html`、`specs/stp.html`、`specs/str.html` 裡的 `document-tools.html` 字串為 `index.html`（手動改，非產生器生成）。
- [x] 4. 更新全部 12 支 `qa/*_browser.py` 的 `HTML_URL`／檔案路徑引用，逐支重跑確認仍可正常執行。
- [x] 5. 更新 `.github/agents/*.md` 裡的檔名引用。
- [x] 6. 在 `index.html` 的 header 新增文件連結徽章（比照 `privacy-badge` 樣式），footer 擴充為含 PRD/SRS/SDD/STP/STD/STR 六份文件連結的區塊，原有 footer 文字保留。
- [x] 7. 在 `index.html` 新增「下載此頁面」按鈕與下載邏輯：複製 DOM → 移除文件連結區塊 → 序列化 → Blob 下載為 `index.html`；按鈕本身不與被移除元素共用 class，且加 null 檢查雙重防護（避免重蹈 img-to-png 的坑）。
- [x] 8. 全量回歸：重新執行全部既有＋新增 QA 腳本（`qa/spec-docs.browser.mjs`、`qa/stp.browser.mjs`、`qa/std.browser.mjs`、12 支 STD／整合測試腳本），確認零回歸；額外驗證下載邏輯產生的 HTML 不含文件連結區塊且結構合法。
- [x] 9. 更新 `readme.md` 現行描述段落（不動變更紀錄裡的歷史敘述）；`discuss.md` 末端追加本次改動與驗證紀錄。

## 驗收條件

- 情境：當使用者以 `file://` 直接雙擊 `index.html`，工具正常運作，不需要建置或網路。
- 情境：當使用者在瀏覽器開啟 `index.html`（線上版），能在 header 或 footer 點擊連結，正確導覽至 `specs/prd.html`／`srs.html`／`sdd.html`／`stp.html`／`std.html`／`str.html`。
- 情境：當使用者點擊「下載此頁面」，下載下來的 `index.html` 用 `file://` 開啟後，不含任何指向 `specs/` 的連結，且圖片／PDF／Markdown 三個工作區功能正常（含上傳拖放，不因移除節點造成 addEventListener 對 null 拋錯）。
- 情境：當重新執行 `node scripts/build-spec-docs.mjs`，產生的 `specs/srs.html`／`specs/sdd.html` 內容與目前版本一致（含 F-001/F-002 文字與新檔名），不會蓋掉既有修正。
- 情境：當重跑全部 QA 腳本（既有 12 支＋spec-docs＋stp＋std），全部 exit code 0，零回歸。
- 情境：當回顧本次修改，`sdd/archive/*`、`sdd/unified-document-tools/`、`discuss.md` 既有內容、`readme.md` 變更紀錄裡的歷史段落全部維持原文不動；`discuss.md` 新內容只在末端追加。
- 情境：當檢查 CSP，仍是 `script-src 'unsafe-inline'`（非 hash-based），不需要因新增下載邏輯而重新計算 hash。

## 實作紀錄

### 第 1 條（2026-07-29）

- `git mv document-tools.html index.html`（git 正確識別為 rename，保留歷史）。
- `scripts/embed-dependencies.mjs`：`htmlPath` 改為 `resolve(projectRoot, "index.html")`；完成訊息字串同步改為 `index.html`。
- 驗證：`node scripts/embed-dependencies.mjs` 連續執行兩次，`index.html` 的 SHA-256 皆為 `36b40fd69aaa72665f0d5b927b962c2d690d64a5bb9bbf7ac6a9ca708435c9af`——與改名前 `document-tools.html` 的既有雜湊完全相同，證實改名本身沒有意外改動任何內容，只是路徑變了。

### 第 2 條（2026-07-29）

- 在 `scripts/build-spec-docs.mjs` 補齊漂移文字：`SRS-FR-IMG-001` 的 `shall` 欄位加入 magic bytes 驗證敘述（F-001）；`SRS-NFR-SEC-001` 的 `shall` 欄位加入 DOMPurify/CSP 分工說明（F-002）；`SDD-SEC-CSP-001` 的 `boundary` 欄位加入對應說明與「不追求 hash-based CSP」的理由。
- 用 `sed` 把腳本內所有 `document-tools.html` 字串改為 `index.html`（5 處：文件敘述與 GitHub Pages 說明文字）。
- 驗證：執行前備份 `specs/srs.html`／`specs/sdd.html`，重新執行 `node scripts/build-spec-docs.mjs` 後 `diff` 比對——srs.html 只有 2 處差異、sdd.html 只有 3 處差異，全部都是「document-tools.html → index.html」的預期改動，沒有任何 F-001/F-002 相關文字被改動或消失（代表產生器與現行文件內容從此刻起完全同步）。
- `node -e` 檢查兩份重新產生的檔案皆無重複 id。

### 第 3 條（2026-07-29）

- `sed -i '' 's/document-tools\.html/index.html/g'` 套用於 `specs/std.html`（6 處）、`specs/stp.html`（2 處）、`specs/str.html`（3 處），全部是「現行系統描述」（受測產品名稱、測試步驟裡的檔名、SHA-256 指令），沒有歷史敘事段落需要保留舊名。
- 驗證：`grep -c "document-tools"` 三份檔案皆回傳 0；`node -e` 檢查三份檔案 id 皆無重複。

### 第 4 條（2026-07-29）

- `sed` 套用於 11 支實際引用 `document-tools.html` 的 `qa/*_browser.py`（`qa/std_browser.py` 本身不引用，因為它檢查的是 `specs/std.html` 內容而非 app）；含 `HTML_URL`／`html_url` 路徑、`std_nfr_browser.py` 裡的巢狀子路徑複製邏輯（`shutil.copy` 來源與目標檔名）、`std_nfr_browser.py` 建置雜湊比對邏輯裡的檔名，以及散落的中文註解。
- 驗證：`python3 -m py_compile` 全部 14 支 `.py` 檔語法通過；實際執行全部 11 支 `.browser.mjs`（`image-under-1mb`、`pdfjs-embed`、`pdf-compress`、`std-com`、`std-img-convert`、`std-img-resize`、`std-img-output`、`std-img-to-pdf`、`std-pdf-split-err`、`std-md`、`std-nfr`），全部 `exit code 0`。

### 第 5 條（2026-07-29）

- `sed` 套用於 `test-author.md`（1 處）、`impl-fixer.md`（2 處，含 description 欄位）；`spec-auditor.md` 本身沒有引用 `document-tools.html`，不需修改。
- 驗證：`grep -c "document-tools"` 三個檔案皆回傳 0。

### 第 6 條（2026-07-29）

- 新增 CSS：`.header-actions`（flex 容器）、`.doc-badge`／`.download-page-btn`（沿用既有 `--brand`／`--brand-soft`／`--surface-soft`／`--line` CSS 變數，不新造顏色）、`.footer-doc-links`。
- Header：`privacy-badge` 旁新增 `<a class="doc-badge doc-links-removable" href="specs/prd.html">` 與 `<button id="download-page-btn" class="download-page-btn">`（下載按鈕**刻意不加** `doc-links-removable` class，記取 img-to-png 的教訓——下載按鈕不能跟要被移除的文件連結共用同一個會被清除的 class）。
- Footer：原本單行文字改為 `<p>` 包住，新增 `<nav class="footer-doc-links doc-links-removable" id="footer-doc-links">` 含 PRD/SRS/SDD/STP/STD/STR 六個連結，皆 `target="_blank" rel="noopener"`（線上瀏覽開新分頁，不離開工具頁）。
- 驗證：`node -e` 檢查 id 無重複、header/footer 標籤開合平衡、6 個 inline script 區塊語法全部通過（`new Function` 未拋出）；確認 `body.markdown-print-mode .app-footer { display: none }` 規則對新的 footer 內部結構無影響（整個 footer 隱藏，不管內部子元素）。

### 第 7 條（2026-07-29）

- 在既有 `clearButton` 事件監聽器之後、`hashchange` 監聽器之前，新增 `downloadPageButton` 的點擊邏輯：`document.documentElement.cloneNode(true)` → `clone.querySelectorAll(".doc-links-removable").forEach(node => node.remove())` → 序列化為 `<!doctype html>\n` + `outerHTML` → 建立 Blob → 建立暫時 `<a download="index.html">` 觸發下載 → `URL.revokeObjectURL` 延遲釋放。
- 關鍵設計決策（對照 img-to-png 踩過的坑）：下載按鈕 **不**加入 `doc-links-removable` class，只有 header 的 `doc-badge` 與 footer 的 `#footer-doc-links` 有這個 class；下載版因此仍保留下載按鈕本身（不影響它繼續被使用），但完全不含指向 `specs/` 的連結。`const downloadPageButton = document.getElementById(...)` 用 `if (downloadPageButton)` 包住整段監聽器註冊，是額外的第二層防護。
- **真實瀏覽器驗證**（寫一支臨時 Playwright 腳本，用完即刪，不留在專案內）：
  1. 確認 `.doc-badge` 的 `href` 為 `specs/prd.html`，footer 六個連結 `href` 依序為 prd/srs/sdd/stp/std/str.html。
  2. 點擊「下載此頁面」，攔截下載內容，確認：不含 `doc-badge` class、不含 `#footer-doc-links` id、不含任何 `specs/prd.html` 字串；但仍保留 `#download-page-btn`（下載按鈕本身沒被誤刪）與 `#image-file-input`（核心功能元素）。
  3. **關鍵回歸測試**：把下載內容單獨存到一個全新的、不含 `specs/` 資料夾的暫存目錄，以 `file://` 重新載入，確認：0 個 page error、PDF／圖片工作區可切換、實際上傳一張測試圖片並確認狀態文字顯示「已加入 1 張圖片」——這正是 img-to-png 第一次實作時「下載版下載後開啟直接壞掉，上傳拖放全部失效」的情境，本次驗證通過，沒有重蹈覆轍。
- CSP 未變動（`script-src 'unsafe-inline'` 非 hash-based），新增的下載邏輯內嵌在既有 script 區塊即可執行，不需重新計算 hash。

### 第 8 條（2026-07-29）

- 先重跑 `node scripts/embed-dependencies.mjs`，`diff` 比對重建前後的 `index.html`：0 行差異，證實建置腳本對已內嵌 vendor 區塊的重新正規化是完全冪等的，我新增的 header／footer／下載邏輯不受建置流程影響。
- 依序執行全部 14 支 QA 腳本：`image-under-1mb`、`pdfjs-embed`、`pdf-compress`、`std`、`std-com`、`std-img-convert`、`std-img-resize`、`std-img-output`、`std-img-to-pdf`、`std-pdf-split-err`、`std-md`、`std-nfr`、`spec-docs`、`stp`。
- **意外發現一個與本次任務無關的既有 bug**：`qa/spec-docs.browser.mjs` 執行失敗，`FileNotFoundError` 指向 `sdd/create-linked-spec-docs/requirements-map.md`——這個路徑是 `create-linked-spec-docs` 歸檔（本 session 更早之前完成）之後就沒更新的殘留引用，歸檔後到現在這支腳本從未被重跑過，才會一直沒被抓到。詢問使用者是否要順便修，使用者確認「順便修」。
- 修正 `qa/spec_docs_browser.py` 第 89 行路徑為 `sdd/archive/2026-07-29-create-linked-spec-docs/requirements-map.md`；重跑後 `exit 0`，輸出 `traceRows: 23`、`duplicateIds: 0`、`brokenLinks: 0`、`externalRequests: 0`。
- 最終結果：全部 14 支 QA 腳本 `exit code 0`，零回歸（含意外揪出並修復的既有 bug）。
- 下載邏輯的 HTML 結構合法性與文件連結移除的驗證已在第 7 條完成（真實瀏覽器測試，非僅結構檢查）。

### 第 9 條（2026-07-29）

- `readme.md`：更新「專案目標」（`document-tools.html`→`index.html`）、「目前專案狀態」（交付檔名＋新增改名說明句）、「單一 HTML 架構」（檔名與三個 Hash 導覽範例）、「使用方式」（雙擊指引、GitHub Pages 連結由 `.../document-tools.html` 簡化為 `.../`、新增文件連結與下載按鈕說明）。逐一 grep 確認：更新後僅第 52 行（現行狀態說明句，刻意提及舊檔名以交代改名事實）與變更紀錄段落（186 行之後，6 處）保留 `document-tools.html` 字樣，其餘現行段落已全部改為 `index.html`。
- `discuss.md` 末端追加「階段三十四」，記錄緣起、兩個意外發現並處理的既有問題（產生器漂移、spec-docs 既有 bug）、實作內容與真實瀏覽器驗證結果；`grep` 確認階段三十三原文未被更動，新內容正確接續在後。
- 未做的事／未驗證：`readme.md` 的「開發流程」目前規格清單尚未新增 `rename-index-doc-links` 條目（依專案慣例，此條目留待歸檔時才補上，比照先前 `create-str` 等案例的處理方式）。
