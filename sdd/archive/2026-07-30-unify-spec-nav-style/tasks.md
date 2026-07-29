# 任務：unify-spec-nav-style

- [x] 1. `specs/stp.html`：改 `<nav class="doc-nav">` 區塊（aria-label、品牌元素、doc-links 全名連結、補齊六份互連）與對應 CSS 規則配色
  - 實作紀錄（2026-07-29）：`aria-label` 改為「規格文件導覽」；`.brand` 連結改為 `.doc-brand` 純文字；`.doc-links` 6 個全名連結、`aria-current` 連自己（`stp.html`）；CSS：`.doc-links a[aria-current="page"]` 背景改 `#2457a7`、hover 改 `#eaf1ff`。
- [x] 2. `specs/std.html`：同上
  - 實作紀錄（2026-07-29）：同 stp.html 做法，`aria-current` 連 `std.html`。
- [x] 3. `specs/str.html`：同上
  - 實作紀錄（2026-07-29）：同上，`aria-current` 連 `str.html`。
- [x] 4. 同步修改 `qa/std_browser.py`、`qa/stp_browser.py` 裡依賴舊 aria-label／連結文字的斷言
  - 實作紀錄（2026-07-29）：`nav[aria-label="規格文件"]` → `nav[aria-label="規格文件導覽"]`；`!= "STD"` → `!= "STD 測試設計"`；`!= "STP"` → `!= "STP 測試計畫"`。另外發現並修復一個因新增連結而浮現的既有限制：兩份腳本的 `DOCUMENT_NAMES` 沒把 `str.html`（`stp_browser.py` 還缺 `std.html`）納入解析清單，導致新增的正當跨文件連結被誤判「文件不存在」；已補齊。
- [x] 5. 全面回歸驗證：重跑全部 14 支 QA 腳本，確認 exit 0；視覺確認三份文件頂端導覽與 A 組風格一致（藍色系、全名連結、不可點擊品牌文字）
  - 實作紀錄（2026-07-29）：第一輪重跑發現手機版面（390px）因 6 個全名連結用 `flex-wrap:wrap` 撐高導覽列到 222px，超過既有 110px 門檻（`STD/STP 手機導覽過高`）；比對 A 組手機版做法（`.doc-links{width:100%;overflow-x:auto}` 水平捲動不換行），把 `stp.html`／`std.html`／`str.html` 的手機媒體查詢從 `flex-wrap:wrap` 改為與 A 組一致的水平捲動，並修正殘留指向舊 `.brand` class 的媒體查詢規則。修正後重跑：14 支全部 `exit 0`；`std` 輸出 `docNavHeight` 桌面 62／手機 83（門檻內），`traceRows: 23`、`caseRows: 69`、`done: 67`、`pending: 0`、`manual: 2`；`stp` 輸出 `traceRows: 23`、`officialReferenceLinks: 10`，皆與改動前一致，無回歸。
- [x] 6. 派 fresh agent 獨立驗收（驗證不自驗）
  - 實作紀錄（2026-07-30）：派 fresh general-purpose agent 獨立驗證，結論「全部通過」。Nav 結構、與 A 組配色比對（`#2457a7` 一致）、範圍檢查（`git diff` 確認 prd/srs/sdd 三檔未被誤動，stp/std/str 改動集中在 nav 相關區塊）、14 支 QA 腳本 exit 0、Python 斷言改動屬「擴大範圍／更新常數」而非放鬆邏輯、實際瀏覽器渲染確認品牌為不可點擊 span、連結全名並排、`aria-current` 連結 computed background-color 為 `rgb(36, 87, 167)`（即 #2457a7，非紫色）均逐一查證。agent 註記唯一未做的是 std.html／str.html 沒有各自即時瀏覽器渲染（只做了靜態 diff 比對，因三檔 nav 區塊逐字一致判定風險低）。

## 驗收條件

- 情境：當打開 `specs/stp.html`／`std.html`／`str.html`，就看到與 `prd.html`／`srs.html`／`sdd.html` 一致的頂端導覽（同樣藍色主色、同樣不可點擊的「Document Tools 規格中心」品牌文字、同樣的全名連結樣式）
- 情境：當在任一份文件的頂端導覽點擊另外五份的連結，就能直接跳過去，六份文件互相全連
- 情境：當重跑 `qa/std.browser.mjs`、`qa/stp.browser.mjs`，就 exit code 0，且不是因為斷言被放寬而通過
- 情境：當重跑其餘 12 支既有 QA 腳本，就與改動前一樣 exit code 0，沒有意外回歸
- 情境：當檢查三份文件的內文（卡片、表格、四態徽章等），就與改動前一模一樣，沒有被順手改到
