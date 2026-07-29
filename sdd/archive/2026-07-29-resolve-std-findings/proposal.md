# resolve-std-findings 提案

- **英文短名稱**：`resolve-std-findings`
- **需求類型**：修 bug（F-001）＋規格文字修正（F-002）
- **提案日期**：2026-07-29

## 為什麼做

Copilot CLI 在 `sdd/create-std-fixes/` 執行「依 STD 補齊自動化測試」的迴圈時，發現 2 個問題並寫進 `findings.md`，依規則沒有直接改規格檔案，留給人類決定：

- **F-001**：`STD-IMG-001-02` 期待「副檔名 `.png` 但內容是 BMP 的偽裝檔，解碼階段即被拒絕」，但現行 `document-tools.html` 沒有做 magic bytes 驗證，Chrome 用格式嗅探把 BMP 內容當成有效圖片解碼成功，工具直接接受。這不只是規格措辭跟瀏覽器行為對不上的問題——PRD 已明確排除 BMP（`PRD-OOS-007`），內容型別被瀏覽器嗅探矇混過去，等於這個排除決策在實際檔案層級沒有真的被落實。
- **F-002**：`STD-NFR-SEC-001-02` 的 Oracle 寫「CSP 阻擋非 PDF.js 用途的 Worker／inline script 執行」，但現行 CSP 為了讓單一 HTML 離線架構能執行內嵌的應用程式邏輯，`script-src` 必須含 `'unsafe-inline'`，CSP 本身並不會、也不能擋掉所有 inline script 執行。真正阻止惡意 Markdown 內容變成可執行程式碼的是 DOMPurify 的清理管線與瀏覽器對 `innerHTML` 插入的 `<script>` 標籤預設不執行的行為，不是 CSP。目前 STD 文字對讀者的誤導風險是「以為多了一層 CSP 防護」，實際防禦分工並非如此。

已獨立驗證：`sdd/create-std-fixes/` 底下新增的 16 個 QA 腳本（8 對）與既有 4 支腳本重新實跑全數通過，`document-tools.html` 裡新增的 `isDimensionInputValid()`／`updateImageButtons()` 修正（STD-IMG-002-02 的按鈕停用邏輯）內容正確、無回歸；`specs/` 五份規格檔案全程未被修改。本提案只處理 findings.md 留下的 2 個待決事項，並把 `create-std-fixes` 的工作正式併入專案既有的「提案 → 實作 → 歸檔」流程。

## 要改什麼

### F-001：新增圖片 magic bytes 驗證（實作 + 規格）

- 在 `document-tools.html` 的 `decodeImageFile()`（或載入圖片的檔案讀取階段）新增 magic bytes 檢查：讀取檔案前幾個 bytes，比對 PNG（`89 50 4E 47`）、JPEG（`FF D8 FF`）、WebP（`RIFF....WEBP`）簽章；比對失敗一律拒絕並顯示明確原因，不建立 `imageEntries` 項目，即使副檔名或宣稱的 MIME 看起來合法。
- 更新 `specs/srs.html` 的 `SRS-FR-IMG-001`：在既有「必須以 Canvas 重新編碼為選定格式並核對輸出 Blob MIME」之外，明確新增「載入階段必須以 magic bytes 驗證輸入檔案格式，內容與宣稱格式不符時一律拒絕」。
- 更新 `specs/std.html` 的 `STD-IMG-001-02`：Oracle 維持「解碼階段即被拒絕並顯示原因，不建立任何 imageEntries 項目」不變（因為新驗證邏輯上線後，這個期待值就會成真），把自動化狀態從「規格完成待自動化」改為「已自動化」，備註指向 `qa/std-img-convert.browser.mjs`。
- 更新 `qa/std_img_convert_browser.py` 裡 `img_001_02` 案例的斷言：從目前「接受並顯示已加入 1 張圖片」改為「拒絕並顯示明確原因、`itemCount` 為 0」。
- 重新執行 `npm run build:single`（若邏輯寫在原始碼模組而非直接編輯 `document-tools.html`），或直接重新跑受影響的 QA 腳本確認修正生效。

### F-002：修正 CSP／DOMPurify 防禦分工的規格文字（純文件修正，不改程式）

- 更新 `specs/srs.html` 的 `SRS-NFR-SEC-001`：在既有文字後補充「Markdown 內容注入防護由 DOMPurify 清理管線負責；CSP 的 `script-src 'unsafe-inline'` 是為了讓單一 HTML 架構的應用程式邏輯可執行，不作為攔截惡意 inline script 的機制」，避免讀者誤解 CSP 提供了它實際上沒有提供的防護。
- 更新 `specs/sdd.html` 的 `SDD-SEC-CSP-001`：比照補充同樣的分工說明。
- 更新 `specs/std.html` 的 `STD-NFR-SEC-001-02`：把 Oracle 改寫為準確描述現行實測會發生的事——「`worker-src` 僅允許 `blob:`，`data:` 或其他來源建立 Worker 會被阻擋；CSP 的 `script-src 'unsafe-inline'` 本身不攔截合法內嵌腳本執行，這是單一 HTML 架構的必要設定，不是防護缺口」，自動化狀態改為「已自動化」，備註指向 `qa/std_nfr_browser.py` 的 `nfr_sec_001_02`。已核對該腳本現有斷言（第 235-265 行）本來就只驗證 `worker-src` 限制，沒有斷言「CSP 攔截 inline script」這個不成立的說法，因此**只需改規格文字，不需要改測試腳本**。
- 不修改 CSP 設定本身（不追求 hash-based CSP），因為評估後認為對這個無後端、無 cookie、無 session 的離線工具，額外複雜度換來的邊際效益過低；這個判斷本身也寫進 SRS 文字，讓未來的人不會重複糾結同一個問題。

### 整併 `create-std-fixes` 工作

- 把 `sdd/create-std-fixes/proposal.md`、`findings.md` 的內容併入本提案歷程，本次任務完成並經使用者驗收後，`create-std-fixes` 與 `resolve-std-findings` 一起歸檔為同一個時間戳記錄。
- 補上目前缺少的 `tasks.md`（`create-std-fixes` 原本沒有，不符合這個專案「提案先行」的既定流程，本次一併補齊治理紀錄）。

## 影響範圍

### 新增

- `sdd/resolve-std-findings/proposal.md`（本文件）
- `sdd/resolve-std-findings/tasks.md`

### 修改

- `document-tools.html`：新增圖片 magic bytes 驗證邏輯（F-001）。
- `specs/srs.html`：`SRS-FR-IMG-001` 新增 magic bytes 驗證要求；`SRS-NFR-SEC-001` 補充 DOMPurify／CSP 防禦分工說明。
- `specs/sdd.html`：`SDD-SEC-CSP-001` 補充同樣的分工說明。
- `specs/std.html`：`STD-IMG-001-02`、`STD-NFR-SEC-001-02` 更新 Oracle 文字與自動化狀態徽章；`#automation` 章節總表數字同步更新（done 由 28 增為 30，pending 由 39 減為 37）。
- `qa/std_img_convert_browser.py`：`img_001_02` 斷言改為預期拒絕。
- `qa/std_nfr_browser.py`：已核對現有斷言（第 235-265 行）只驗證 `worker-src` 限制，與修正後的 Oracle 文字一致，**不需要改動**。
- `discuss.md`：末端追加本次決策與驗證紀錄（append-only）。
- `readme.md`：如有需要，同步規格文件版本異動的簡述。

### 不修改

- `specs/prd.html`（BMP 排除已是既有決策，本次只是落實驗證，不是新的產品範圍決策）。
- `specs/stp.html`（STP 的策略層級不受這兩個修正影響）。
- 已歸檔的其他 SDD 資料夾。

## 風險與決策依據

- F-001 屬於「小改動、高確定性」的健壯性修正：只在載入階段多讀幾個 bytes 比對，不影響現有已支援格式的正常路徑，回歸風險低。
- F-002 純粹是文件文字修正，不改任何執行邏輯，回歸風險為零，但需要仔細核對 `qa/std_nfr_browser.py` 現有斷言邏輯，避免文字改了但測試腳本描述跟實際程式碼行為兜不起來（重蹈本專案 2026-07-29 剛發生過的「定義與用法不一致」教訓，見 `ops/LESSONS.md`）。
