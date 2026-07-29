# 提案：unify-spec-nav-style

## 為什麼做

使用者發現六份規格文件（`specs/prd.html`／`srs.html`／`sdd.html`／`stp.html`／`std.html`／`str.html`）頂端導覽的視覺構型不一致，追問後確認範圍比單純連結字樣更大：

- **A 組**（`prd.html`／`srs.html`／`sdd.html`，`create-linked-spec-docs` 任務所建）：`aria-label="規格文件導覽"`；品牌 `<span class="doc-brand">Document Tools 規格中心</span>`（純文字，不可點擊）；連結用全名「PRD 產品需求」「SRS 系統需求」…；主色 `--brand: #2457a7`（藍）。
- **B 組**（`stp.html`／`std.html`／`str.html`，`create-software-test-plan`／`create-std`／`create-str` 任務所建）：`aria-label="規格文件"`；品牌 `<a class="brand" href="#top">Document Tools · Specs</a>`（可點擊連回頁首）；連結用短碼「PRD」「SRS」「SDD」…；主色 `--primary: #4338ca`（紫）。

使用者已確認：全部統一成 A 組風格（藍色系）。

## 要改什麼

**範圍限定為頂端導覽列（`doc-nav`／`brand`／`doc-links`）與其直接相關的配色變數，不重做 B 組文件內文的其他視覺元件**。原因：

- `stp.html`／`std.html`／`str.html` 內文有 A 組完全沒有的四態徽章系統（`applicable`／`partial`／`conditional`／`critical`，對應「目前適用／部分適用／AI 後啟用／高風險」），這是測試計畫／測試設計特有的語意，A 組沒有對應設計可以照抄；硬要套用等於是幫這三份文件重新設計一套新視覺，超出「統一頂端導覽構型」的原始問題範圍。
- 若使用者驗收時發現只改頂端不夠、還想要內文卡片／表格配色也一併統一，屬於範圍擴大，屆時再開新的 SDD 提案處理，不在本案動手。

具體改動：

1. `specs/stp.html`／`std.html`／`str.html` 的 `<nav class="doc-nav">` 區塊：
   - `aria-label` 由 `"規格文件"` 改為 `"規格文件導覽"`（與 A 組一致）
   - 品牌元素由可點擊的 `<a class="brand" href="#top">Document Tools · Specs</a>` 改為與 A 組一致的 `<span class="doc-brand">Document Tools 規格中心</span>`
   - `doc-links` 連結文字由短碼（PRD/SRS/SDD/STP/STD/STR）改為全名（PRD 產品需求／SRS 系統需求／SDD 技術設計／STP 測試計畫／STD 測試設計／STR 測試報告），六份文件互連連結全部補齊（目前 stp.html 只連到 prd/srs/sdd 自己，std.html 多連 stp，str.html 六個全連；改完後三份都是六個全連，與 A 組一致）
2. 三份文件內嵌 `<style>` 裡，`.doc-nav`／`.brand`／`.doc-links` 相關的 CSS 規則改用 A 組的配色數值（`--brand: #2457a7` 等），只套用在導覽列本身，不動內文其他元件（`.card`／`.status`／`.callout` 等仍用原本的 `--primary`／`--ok`／`--warn`／`--danger`／`--na` 變數與色值）。
3. 同步修改依賴舊 aria-label／連結文字的既有 QA 斷言，否則會直接讓 QA fail（這不是放鬆驗證標準，是因為斷言本身測的就是「導覽列的 aria-label 與目前作用中連結文字」，設計改了斷言本來就要跟著改）：
   - `qa/std_browser.py:174` `'nav[aria-label="規格文件"]'` → `'nav[aria-label="規格文件導覽"]'`
   - `qa/std_browser.py:176` `!= "STD"` → `!= "STD 測試設計"`
   - `qa/stp_browser.py:177` `'nav[aria-label="規格文件"]'` → `'nav[aria-label="規格文件導覽"]'`
   - `qa/stp_browser.py:179` `!= "STP"` → `!= "STP 測試計畫"`
4. `specs/str.html` 沒有對應的獨立 QA 腳本（`qa/str_browser.py` 不存在），只需改文件本身。

## 影響範圍

- 修改：`specs/stp.html`、`specs/std.html`、`specs/str.html`（僅 `<nav class="doc-nav">` 區塊與其對應 CSS 規則）、`qa/std_browser.py`、`qa/stp_browser.py`（僅 2 處既有斷言的預期字串）
- 不修改：`specs/prd.html`／`srs.html`／`sdd.html`（本來就是目標風格，不用動）、`scripts/build-spec-docs.mjs`（不產生 stp/std/str，不受影響）、三份文件內文其他視覺元件、`required_terms` 固定字串清單、任何追溯 ID 或需求判定內容
- 風險：`qa/std_browser.py`／`qa/stp_browser.py` 有明確斷言依賴目前的 aria-label 與連結文字，若只改文件不改斷言，QA 會直接 fail；反過來若斷言改了但文件沒改也會 fail——兩邊必須同步完成才能通過驗證，實作時會逐一配對確認
