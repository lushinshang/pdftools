# create-linked-spec-docs 任務

- [x] 1. 依 `readme.md`、`discuss.md`、現有 SDD、HTML 與 QA 建立共同術語、現況判定規則及 PRD → SRS → SDD → TEST 的固定 ID 對照。
- [x] 2. 建立 `specs/prd.html`，完成產品願景、角色、使用情境、功能範圍、非功能目標、非範圍、限制及產品驗收。
- [x] 3. 建立 `specs/srs.html`，完成共通、圖片、PDF、Markdown、錯誤復原及非功能需求，並逐條連回 PRD、連向 SDD。
- [x] 4. 建立 `specs/sdd.html`，完成架構、元件、資料模型、資料流、依賴、Worker／Canvas／Blob 清理、安全、建置與測試設計，並逐條連回 SRS。
- [x] 5. 統一三份文件的內嵌視覺樣式、相對導覽、狀態標籤、固定錨點與追溯矩陣，確保沒有孤立需求或孤立設計。
- [x] 6. 驗證 HTML 語法、重複 ID、所有內部錨點與跨文件連結、零外部資源／請求，以及 `file://` 與 GitHub Pages 相對路徑。
- [x] 7. 以桌面與手機尺寸擷取三份文件截圖，檢查長文、表格、需求卡片、導覽及流程圖的可讀性並修正。
- [x] 8. 更新 `readme.md` 的規格文件入口與變更紀錄，並在 `discuss.md` 末端追加來源判定、追溯設計、驗證及多 subagent 分工紀錄。

## 驗收條件

- 情境：當使用者開啟 `specs/prd.html`、`specs/srs.html` 或 `specs/sdd.html`，每份都能直接離線閱讀，不需執行建置或載入 CDN。
- 情境：當使用者在任一文件頂部切換 PRD、SRS、SDD，會以相對連結開啟正確文件，部署到 GitHub Pages 子路徑也不依賴網站根目錄。
- 情境：當使用者從 PRD 的 PDF 圖片化壓縮需求點擊下游需求，會到達對應 SRS；再點擊實作設計，會到達 SDD 的 PDF 壓縮元件或流程。
- 情境：當使用者從 SDD 的元件查看「實現需求」，可以返回正確 SRS，再返回來源 PRD，不會出現斷鏈或錯誤錨點。
- 情境：當檢查追溯矩陣，每個目前範圍內的 PRD 功能至少對應一條 SRS、相關 SDD 元件或流程及測試證據；每個現行 SDD 元件至少服務一條 SRS。
- 情境：當內容提到 Metadata，會標示為已移除；當內容提到 OCR、PDF 文字擷取、頁面縮圖、加密／解密、Service Worker 或 PWA，會標示為未核准／未排程，不會誤列為目前功能。
- 情境：當內容提到圖片格式，只列 PNG、JPG／JPEG、WebP，不把已取消的 BMP 寫入支援格式。
- 情境：當內容提到 PDF 圖片化壓縮，PRD、SRS、SDD 對三種預設、強制確認、資訊損失、未縮小提示與資源限制的描述一致。
- 情境：當使用者以桌面或手機閱讀，導覽、長表格、需求卡片與純 HTML／CSS 圖示不重疊，正文不需非預期水平捲動。
- 情境：當直接以 `file://` 斷網開啟三份文件，沒有外部 HTTP／HTTPS 請求，也不會執行會上傳資料的程式。
- 情境：當檢查三份文件，不會出現重複 HTML ID、失效的內部錨點、失效的跨文件連結或把本機路徑顯示給讀者的內容。
- 情境：當回顧文件修改紀錄，README 可找到三份規格入口，`discuss.md` 的既有內容保持不變且新紀錄只追加在末端。

## 實作紀錄

### 第 1 條（2026-07-29）

- 新增 `requirements-map.md`，固定 README 現況、較晚 discuss 決策、SDD 演進及程式／QA 證據的來源優先順序。
- 統一單一離線 HTML、本機處理、支援圖片格式、1 MiB、PDF 圖片化壓縮及狀態術語。
- 建立 23 條現行 PRD → SRS → SDD → TEST 主追溯，以及 7 條非範圍／歷史狀態。
- 補入一般圖片壓縮與共通錯誤隔離，避免被 1 MiB 功能或個別錯誤情境遮蔽。
- 建立測試證據登錄；自動 QA、SDD 驗收紀錄、實際環境及待驗證項目分開標示，不把沒有證據的瀏覽器誤寫為已通過。
- subagent 兩輪唯讀審查後，已修正完成定義、錯誤追溯、測試證據與 Chrome／手機／跨瀏覽器證據邊界。

### 第 2 條（2026-07-29）

- 新增 37,350 bytes 的 standalone `specs/prd.html`，內嵌全部樣式及最小權限 CSP，不載入外部字型、圖片、腳本或網路資源。
- 完成文件控制、產品願景、三類角色、三項 Jobs、23 條現行產品需求、6 條非功能目標、7 條非範圍、限制、產品驗收及 PRD 視角追溯矩陣。
- 每個 PRD ID 都有穩定小寫 anchor，並提供到對應 SRS 與 SDD 的相對連結；PDF 圖片化壓縮可由 `PRD-FR-PDF-004` 前往 `SRS-FR-PDF-004` 與壓縮設計元件。
- Metadata 明列已移除；OCR、文字擷取、縮圖、加密／解密及 PWA 明列未核准／未排程；BMP 明列已取消。
- HTML parser 通過；30 個必要 PRD／OOS anchor 全部存在，重複 ID、缺漏 ID 與外部 HTTP／HTTPS 連結均為 0。

### 第 3 條（2026-07-29）

- 新增 `scripts/build-spec-docs.mjs`，重用 PRD 的內嵌視覺基準產生 standalone `specs/srs.html`，避免三份文件的樣式與導覽逐份漂移。
- SRS 完成 2 條共通、1 條共通錯誤、5 條圖片、5 條 PDF、4 條 Markdown 與 6 條非功能需求；每條均列前置、系統必須、輸出／後置、錯誤／邊界及可測驗收。
- 23 條 SRS 都有穩定 anchor、PRD 回鏈、SDD 前向連結、TEST ID 及矩陣列；現有 PRD／SRS 交叉連結檢查無斷鏈。
- PDF 圖片化壓縮明列三種預設數值、完整資訊損失、原檔確認重設及「輸出未縮小」；拆分空白頁碼明確拒絕，並與 PDF 轉圖片空白代表全頁區分。
- subagent 唯讀審查後修正資訊損失列舉及拆分空白規則；同時壓縮內嵌 CSS，使成品為 664 行、49,109 bytes。
- HTML parser 通過；23 個必要 SRS anchor 全部存在，重複 ID、缺漏 ID 與外部 HTTP／HTTPS 連結均為 0。

### 第 4 條（2026-07-29）

- 第三個 subagent 擴充 `scripts/build-spec-docs.mjs` 並產生 48,356 bytes 的 standalone `specs/sdd.html`。
- SDD 完成單一 HTML 架構、資料模型、30 個設計元件／流程、圖片／PDF／Markdown 資料流、安全邊界、Worker／Canvas／Blob 生命週期、7 項固定依賴、建置部署、驗證證據、限制決策及追溯矩陣。
- 30 個 requirements-map 要求的 SDD anchor 全部存在，每個元件或流程連回所實現的 SRS；沒有孤立設計 anchor。
- PDF 圖片化壓縮明列清晰 `2×／0.88`、平衡 `1.5×／0.76`、較小 `1×／0.60`，並記錄完整資訊損失、確認門檻、未縮小提示及 jsPDF 輸出前的記憶體限制。
- HTML parser 通過；重複 ID、缺漏 SDD anchor、失效頁內連結與外部資源均為 0。
- 主代理發現 PRD／SRS 架構總覽原指向不存在的 `#components`，已統一改連 SDD 的 `#architecture`；三文件交叉連結再次檢查為 0 斷鏈。

### 第 5 條（2026-07-29）

- PRD 作為唯一視覺基準；SRS 與 SDD 的產生器直接擷取同一份 CSS，再加上相同的規格欄位樣式，三份文件共用色彩、字級、卡片、表格、狀態標籤與桌面／手機斷點。
- 三份頂部導覽都使用 `prd.html`、`srs.html`、`sdd.html` 相對路徑，並各自只有一個 `aria-current="page"`。
- 23 條主矩陣逐列檢查：每條 PRD anchor、SRS anchor、所有相關 SDD anchor 及 TEST ID 均存在；PRD 有 SRS 下游連結、SRS 有 PRD 回鏈及 SDD 下游連結、SDD 有 SRS 回鏈。
- 所有矩陣設計元件／流程至少服務一條 SRS，孤立需求、孤立設計、缺漏追溯與文件導覽缺項均為 0。
- 三份文件均保留自身責任視角，沒有把 PRD、SRS、SDD 的整段相同內容互相複製。

### 第 6 條（2026-07-29）

- 新增 `qa/spec-docs.browser.mjs` 與 `qa/spec_docs_browser.py`，把 HTML／CSP／連結／追溯靜態檢查與 Chrome 互動檢查整合成可重複執行的 QA。
- 三份 HTML parser 均通過；重複 ID、失效頁內 anchor、失效跨文件相對連結、外部資源與本機絕對路徑顯示均為 0。
- QA 依 `requirements-map.md` 逐列驗證 23 條 PRD → SRS → SDD → TEST 覆蓋，沒有缺漏需求、設計或測試 ID。
- Chrome 以原始 `specs/` 的 `file://` 開啟並實際點擊 PRD PDF 壓縮 → SRS → SDD → SRS → PRD，所有目標需求／設計均可見。
- QA 將整個 `specs/` 複製到多層 `example-user/repository-name/docs/specs/` 子路徑後重做相同導覽，驗證不依賴網站根目錄。
- 原始與子路徑兩次執行的瀏覽器資源項目、外部 HTTP／HTTPS 請求及頁面錯誤均為 0。

### 第 7 條（2026-07-29）

- QA 為 PRD、SRS、SDD 各產生 `1440×1000` 桌面及 `390×844` 手機首屏，另各產生一張 PDF 圖片化壓縮代表段落，共 12 張 PNG。
- 程式逐頁檢查 body／document scrollWidth，三份文件在桌面及手機均無非預期水平溢位；長表格只在自己的 `.table-wrap` 內水平捲動。
- 手機文件導覽高度為 91px、章節導覽為 59px，皆低於 QA 上限；每頁標題可見且只有一個目前文件標記。
- 視覺檢查確認：桌面兩欄需求卡、層級、流程方塊與追溯矩陣一致；手機改成單欄，字級、狀態標籤、四個規格欄位及交叉連結可讀。
- SRS／SDD 全頁高度超過 16,384px，為避免超長 PNG 的瀏覽器拼接限制造成假性重複，QA 改保存可讀的首屏及代表內容截圖；全頁高度與所有元素溢位仍由程式完整檢查。
- 截圖保存在 `qa/spec-docs/`，沒有生成裝飾圖片或加入外部圖像資源。

### 第 8 條（2026-07-29）

- README 新增 PRD、SRS、SDD 三份規格入口、追溯與重建／QA 說明，並把目前狀態更新為「實作完成，等待驗收」。
- README 的現行規格與變更紀錄補上 `create-linked-spec-docs`，記錄 23 條主追溯、7 條歷史／非範圍狀態、多 subagent 分工、驗證與 12 張截圖。
- `discuss.md` 只在末端追加階段二十，保留原有內容，記錄來源判定、文件責任、固定 ID、雙向追溯、分工及最終 QA。
- 本條只同步文件與任務紀錄，沒有修改 `document-tools.html` 或既有工具行為。
