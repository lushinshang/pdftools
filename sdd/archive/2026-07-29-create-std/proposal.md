# create-std 提案

- **英文短名稱**：`create-std`
- **需求類型**：新功能
- **提案日期**：2026-07-29

## 為什麼做

目前專案已有 PRD、SRS、SDD 三份互相追溯的規格文件，以及一份定義治理層級（範圍、風險、策略、環境、統計門檻、放行準則）的 STP（`specs/stp.html`）。但 STP 刻意停在策略層級，攤開現況會看到三個具體缺口：

1. STP 的功能矩陣只到「方法與重點」一句話（例如 STP-FUNC-PDF-002：「邊界值 0、1、末頁、末頁+1、範圍、逗號組與反向」），沒有寫成可以直接照著執行、且執行完能核對的具體步驟與 Test Oracle。
2. STP 只示範了 6 個案例（3 個現行可執行、3 個 AI 條件式 N/A），23 條現行需求裡只有 3 條展開到「案例」顆粒度，其餘 20 條沒有可執行的案例規格。
3. 既有 `qa/*.browser.mjs` 是程式碼，不是規格文件。換人維護、或要重跑驗收時，沒有一份文件能讓人不讀程式碼就知道「這支腳本在驗什麼、Oracle 是什麼、對應哪條 SRS」。

`discuss.md` 階段二十四已記錄此決策方向：STP 負責治理（為何測、測什麼、何時放行），STD（Software Test Design & Case Specification，軟體測試設計與案例規格書）負責把治理層級展開成「每個案例實際怎麼執行」。README 亦明列 STD 目前尚未提案。本次提案即依此決策，正式建立 STD。

依使用者 2026-07-29 確認：本次 STD **涵蓋全部 23 條現行需求**，每條至少展開正常、邊界、錯誤三類案例（合計約 65～75 個 Test Case），不分批次、不做部分優先範圍。

## 要改什麼

- 新增 `specs/std.html`，作為可直接離線閱讀、可部署到 GitHub Pages 子路徑的 standalone STD，沿用 PRD/SRS/SDD/STP 既有的視覺系統、CSP 與離線原則。
- STD 內容範圍：
  - 文件控制：STD 與 PRD/SRS/SDD/STP 的關係聲明、基準日、版本、適用邊界（STD 不重寫 STP 的風險清冊、統計門檻、Entry/Exit Criteria，只連結引用）。
  - 案例格式規範：每個 Test Case 固定欄位——Case ID、需求追溯（SRS-*）、風險追溯（STP-*，若適用）、前置條件、測試資料版本、環境（對齊 STP 的 ENV-* ID）、步驟、Test Oracle、預期結果、清理動作、證據位置、自動化狀態。
  - 依共通／圖片／PDF／Markdown／非功能分組，23 條現行 SRS 需求逐一展開：
    - 共通（COM）3 條、圖片（IMG）5 條、PDF（PDF）5 條、Markdown（MD）4 條：各自正常、邊界、錯誤三類案例。
    - 非功能（NFR）6 條：依性質展開對應案例（隱私零上傳、離線／CSP、資源生命週期、相容性、建置重現）。
  - 自動化狀態總表：Case ID ↔ 對應 `qa/*.browser.mjs` 檔名（若有）↔ 是否已執行 ↔ 最後執行證據位置；沒有對應腳本者誠實標示「規格完成、待自動化」或「僅人工」，不得暗示已執行。
  - AI 條件式案例區：明確標示現行產品沒有 AI 元件，直接連回 STP 既有的 6 個 AI/現行案例，不重複造內容、不新增虛構執行結果。
  - 追溯矩陣：延伸既有固定 ID 鏈為 `PRD → SRS → SDD → STP → STD → TEST`，涵蓋全部 23 條。
- STD 使用固定 `STD-*` 案例 ID，不改寫 PRD/SRS/SDD/STP 既有 ID 與狀態。
- STD 頂部提供 PRD、SRS、SDD、STP 的相對連結；除非使用者另行要求，不修改既有四份規格 HTML 的導覽或內容。
- 產出可重複執行的靜態與 Chrome QA（比照 `qa/stp.browser.mjs` 模式），驗證 HTML、ID、跨文件連結、追溯完整性、零外部請求、桌面／手機版面及 GitHub Pages 子路徑。
- 更新 README 的 STD 入口與變更紀錄，並在 `discuss.md` 末端追加來源、範圍、案例設計原則與驗證紀錄。

## 影響範圍

### 新增

- `specs/std.html`
- `qa/std.browser.mjs`
- `qa/std/`：桌面與手機 QA 截圖
- `sdd/create-std/proposal.md`
- `sdd/create-std/tasks.md`

### 修改

- `README.md`：新增 STD 入口、目前規格與變更紀錄。
- `discuss.md`：只在末端追加 STD 規劃、範圍決策與實作驗證紀錄。

### 不修改

- `document-tools.html` 及其現有功能。
- `specs/prd.html`、`specs/srs.html`、`specs/sdd.html`、`specs/stp.html` 的內容與導覽。
- 既有 `qa/*.browser.mjs` 腳本邏輯（STD 只反向補規格卡，不重寫既有自動化邏輯）。
- 已歸檔的 SDD 與既有 QA 紀錄。

## 案例設計原則

- 誠實回報優先：沒有自動化證據的案例，一律標「規格完成、待自動化」或「僅人工」，不得因為寫了 STD 就暗示這些案例已執行過。
- Test Oracle 必須具體可判定（例如「輸出 bytes ≤ 1,048,576」「Blob 實際 MIME 與副檔名一致」），不得寫「應該正常運作」這類無法判定對錯的空話。
- 已有既有 QA 腳本佐證的需求（圖片 1 MiB、PDF 轉圖／合併／拆分、PDF 圖片化壓縮、離線零上傳），案例需明確連結對應腳本檔名與既有 TEST-* 證據，不重複造證據。
- 沒有腳本佐證的需求（一般圖片轉換／ZIP／圖片轉 PDF、Markdown 全部四條、響應式、跨瀏覽器相容），案例規格照樣完整撰寫，但自動化狀態如實標示為待補或僅人工。
- AI 條件式測試維持 STP 既有立場：現行產品沒有 LLM、RAG、模型 API，STD 不新增、不假造可執行的 AI 案例。
