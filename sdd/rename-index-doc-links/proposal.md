# rename-index-doc-links 提案

- **英文短名稱**：`rename-index-doc-links`
- **需求類型**：重構（改名）＋新功能（文件連結、離線下載）＋修 bug（產生器漂移）
- **提案日期**：2026-07-29

## 為什麼做

參考 `lushinshang/img-to-png` 的既有做法（已讀取其 README 完整開發紀錄），使用者要求三件事：

1. `document-tools.html` 改名為 `index.html`，讓 GitHub Pages 根網址（`https://lushinshang.github.io/pdftools/`）可直接開啟工具，不必打完整檔名。
2. 頁面本身要能連到 `specs/*.html`（PRD/SRS/SDD/STP/STD/STR）六份文件，現況是完全沒有——這些連結只存在 `readme.md` 裡。
3. 提供「完全離線網頁下載使用」——img-to-png 的 README 明確記載了這個需求背後的技術衝突：若 `index.html` 內嵌指向 `specs/` 的相對連結，使用者單獨下載這一個檔案時那些連結會全部失效。它的解法是「下載此頁面」按鈕：點擊時動態複製 DOM、移除文件連結區塊、序列化後才觸發下載，讓下載版與線上版分離。

img-to-png 也記錄了它第一次實作時踩的坑：下載按鈕跟要移除的文件連結共用同一個 CSS class 一起被清掉，但同一支 script 還在對已消失的按鈕呼叫 `addEventListener`，導致下載版下載後開啟直接壞掉（連上傳拖放都失效）——這正是本專案 `ops/LESSONS.md`（2026-07-28 條目）已經記錄過的同一種坑。實作時會直接用 null 檢查避開，不重蹈覆轍。

盤點過程中意外發現一個既有風險：`scripts/build-spec-docs.mjs` 是 `specs/srs.html`／`specs/sdd.html` 的產生器（README 記載可重跑它「重新產生 SRS 與 SDD」），但 `resolve-std-findings` 任務曾直接手動編輯這兩份文件（新增 magic bytes 驗證需求、DOMPurify/CSP 分工說明），未同步更新產生器腳本，導致產生器與現行文件內容已經漂移——若之後重跑產生器會無聲蓋掉那些修正。使用者確認本次一併修復。

## 要改什麼

### 1. 改名 `document-tools.html` → `index.html`

- `git mv document-tools.html index.html`。
- 更新 `scripts/embed-dependencies.mjs` 裡讀寫的檔案路徑（`htmlPath`）與完成訊息文字。
- 更新 `package.json` 若有腳本路徑引用（先查證，沒有就不動）。
- 更新 `qa/*_browser.py` 裡載入頁面用的 `HTML_URL`／檔案路徑，所有 12 支既有 QA 腳本都要能繼續正常執行。
- 更新 `.github/agents/*.md` 裡提到 `document-tools.html` 的敘述。

### 2. 修復 `scripts/build-spec-docs.mjs` 與現行 specs 的漂移

- 把 `resolve-std-findings` 加進 `specs/srs.html`（`SRS-FR-IMG-001` magic bytes 驗證、`SRS-NFR-SEC-001` DOMPurify/CSP 分工）與 `specs/sdd.html`（`SDD-SEC-CSP-001` 補充說明）的文字，同步補進 `scripts/build-spec-docs.mjs` 對應的資料結構。
- 同步把該腳本裡所有 `document-tools.html` 字串改為 `index.html`。
- 重新執行 `node scripts/build-spec-docs.mjs`，用 `diff` 比對重新產生的 `specs/srs.html`／`specs/sdd.html` 跟目前版本，確認差異只有「檔名改動」與「原本就該同步但漏掉的部分」，沒有其他非預期變動（例如不小心蓋掉其他手動修正）。

### 3. 更新現行 specs（`std.html`／`stp.html`／`str.html`）裡的檔名引用

- 這三份不是產生器生成的，直接手動改字串（`document-tools.html` → `index.html`）。
- `specs/prd.html` 若有引用也一併檢查（先 grep 確認有沒有）。

### 4. `index.html` 新增文件連結

- Header：在既有 `privacy-badge` 旁邊加一個「📄 規格文件」徽章連結，比照 img-to-png 的 `doc-badge` 樣式與 class 命名慣例，連到 `specs/std.html`（或一個文件索引頁，待確認）。
- Footer：擴充現有 `<footer class="app-footer">單一 HTML・本機處理・不使用外部服務</footer>` 為包含六份文件（PRD/SRS/SDD/STP/STD/STR）連結的區塊，原有文字保留。

### 5. `index.html` 新增「下載此頁面」按鈕

- 按鈕本身**不與**要移除的文件連結共用 class（記取 img-to-png 的教訓，從一開始就用獨立 class／id，不靠事後補 null 檢查補救，但仍會加 null 檢查做第二層防護）。
- 點擊邏輯：`document.documentElement.cloneNode(true)` → 從複製節點移除文件連結區塊（header 徽章＋footer 連結）→ 序列化 → 建立 Blob → 觸發下載為 `index.html`。
- 下載版必須是自包含檔案：不含任何指向 `specs/` 的連結，雙擊即可離線使用，行為與現行單一 HTML 原則一致。
- CSP 確認：目前 CSP 是 `script-src 'unsafe-inline'`（非 hash-based），新增的下載邏輯內嵌在既有 `<script>` 區塊即可，不需要重新計算 CSP hash（與 img-to-png 用 hash-based CSP 的情況不同）。

### 6. 全量驗證

- 執行 `npm run build:single`（若有必要）或確認 `index.html` 本身已是最終單檔（本專案的內嵌流程是否需要重新內嵌，需先確認建置流程對新檔名的相容性）。
- 重跑全部 12 支既有 QA 腳本＋`qa/spec-docs.browser.mjs`＋`qa/stp.browser.mjs`＋`qa/std.browser.mjs`，確認零回歸。
- 新增最小驗證：下載按鈕點擊後產生的 Blob 內容不含文件連結區塊、且是合法可解析的 HTML（可用簡單腳本驗證，不需要開真實瀏覽器下載到磁碟）。

### 7. 文件同步

- `readme.md`：更新現行描述段落（開頭專案目標、使用方式、單一 HTML 架構等）裡的 `document-tools.html` 為 `index.html`；**變更紀錄裡描述過去事件的段落維持原文不動**（那是歷史事實，不因改名而重寫）。
- `discuss.md`：末端追加本次改動與驗證紀錄（append-only）。
- `sdd/archive/*`、`sdd/unified-document-tools/`：**不修改**，這些是歷史提案/歸檔記錄，當時檔名確實是 `document-tools.html`。

## 影響範圍

### 新增
- `sdd/rename-index-doc-links/proposal.md`（本文件）
- `sdd/rename-index-doc-links/tasks.md`

### 修改（改名為 index.html，並新增文件連結與下載功能）
- `document-tools.html` → `index.html`

### 修改（同步檔名引用／修復漂移）
- `scripts/embed-dependencies.mjs`
- `scripts/build-spec-docs.mjs`（含補齊 F-001/F-002 資料）
- `specs/srs.html`、`specs/sdd.html`（由產生器重新產生）
- `specs/std.html`、`specs/stp.html`、`specs/str.html`（手動改字串）
- `qa/*_browser.py`（12 支腳本的 HTML_URL／檔案路徑）
- `.github/agents/*.md`
- `readme.md`（現行描述段落）
- `discuss.md`（末端追加）

### 不修改
- `specs/prd.html`（先確認有無引用，若無則不動；若有引用產品名稱以外的檔名，視情況處理）
- `sdd/archive/*` 全部內容
- `sdd/unified-document-tools/`
- `discuss.md` 既有內容（只能在末端追加）

## 風險與決策依據

- 改動建置腳本（`embed-dependencies.mjs`、`build-spec-docs.mjs`）屬於 JUDGMENT.md 定義的「錯了會很貴」範疇（碰建置與規格產生器），每一步都要實跑驗證，不能只憑程式碼看起來對就通過。
- 產生器漂移修復必須先 diff 比對，確認重新產生的內容只有預期變動，避免修復漂移的過程中又造成新的漂移或誤刪其他手動修正。
- 下載按鈕的 DOM 操作直接從一開始就避開 img-to-png 踩過的坑（class 不共用、加 null 檢查雙重防護）。
