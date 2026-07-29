# resolve-std-findings 任務

- [x] 1. 在 `document-tools.html` 新增圖片 magic bytes 驗證：讀取檔案前幾個 bytes，比對 PNG／JPEG／WebP 簽章，不符時拒絕並顯示原因、不建立 `imageEntries` 項目。
- [x] 2. 更新 `qa/std_img_convert_browser.py` 的 `img_001_02` 案例：斷言改為「拒絕、`itemCount` 為 0」，重跑 `qa/std-img-convert.browser.mjs` 確認通過。
- [x] 3. 更新 `specs/srs.html` 的 `SRS-FR-IMG-001`：新增「載入階段必須以 magic bytes 驗證輸入檔案格式」的 shall 敘述。
- [x] 4. 更新 `specs/std.html`：`STD-IMG-001-02` 自動化狀態改為已自動化並補上腳本連結；`STD-NFR-SEC-001-02` 改寫 Oracle 文字為準確描述（worker-src 限制＋unsafe-inline 不是防護缺口），自動化狀態改為已自動化；`#automation` 總表與相關計數同步更新。
- [x] 5. 更新 `specs/srs.html` 的 `SRS-NFR-SEC-001` 與 `specs/sdd.html` 的 `SDD-SEC-CSP-001`：補充 DOMPurify／CSP 防禦分工說明，並記錄「不追求 hash-based CSP」的判斷與理由。
- [x] 6. 重新執行既有全部 QA 腳本（4 支既有＋8 支 `create-std-fixes` 新增＋`qa/std.browser.mjs`），確認零回歸，`std.browser.mjs` 的 `done`／`pending` 計數反映新增的 2 個已自動化案例。
- [x] 7. 補齊 `sdd/create-std-fixes/tasks.md`（原本沒有這個檔案），把 F-001／F-002 的決策結果與本提案的關聯記錄清楚，讓歷史可追溯。
- [x] 8. 更新 `discuss.md`（末端追加，不動既有內容）與 `readme.md`（如涉及規格版本異動），記錄本次決策與驗證結果。
- [x] 9.（驗收後追加，使用者授權直接修）修正 `qa/std_nfr_browser.py` 的 `test_nfr_maint_001_02`：改動一個真正會影響建置產物的依賴版本（而非 `package.json` 頂層 `version` 欄位），驗證重建後雜湊確實改變，並把 `specs/std.html` 的 `STD-NFR-MAINT-001-02` 更新為已自動化，`#automation` 總表與相關計數同步更新（66→67 已自動化、1→0 待自動化）。

## 驗收條件

- 情境：當使用者載入一個副檔名 `.png` 但內容是 BMP 的偽裝檔，系統立即拒絕並顯示明確原因，不建立任何圖片項目。
- 情境：當使用者載入正常的 PNG／JPG／WebP 檔案，行為與修正前完全一致，不受 magic bytes 檢查影響（無誤判）。
- 情境：當使用者查看 `specs/std.html` 的 `STD-IMG-001-02`，狀態為已自動化，連結的腳本執行後真的通過。
- 情境：當使用者查看 `specs/std.html` 的 `STD-NFR-SEC-001-02`，Oracle 文字只描述腳本實際驗證的內容（worker-src 限制），不再宣稱 CSP 會攔截 inline script。
- 情境：當使用者查看 `specs/srs.html` 的 `SRS-NFR-SEC-001` 與 `specs/sdd.html` 的 `SDD-SEC-CSP-001`，能看到 DOMPurify 與 CSP 的防禦分工說明一致、不矛盾。
- 情境：當重跑全部既有＋新增 QA 腳本，零回歸、零新增失敗。
- 情境：當回顧本次修改，`specs/prd.html`、`specs/stp.html` 未被修改；`discuss.md` 既有內容未改、新內容只在末端追加。

## 實作紀錄

### 第 1～2 條（2026-07-29）F-001 修正與測試更新

- `document-tools.html` 新增 `detectImageMagicBytes()`：讀檔案前 12 bytes，比對 PNG（`89 50 4E 47`）、JPEG（`FF D8 FF`）、WebP（`RIFF....WEBP`）簽章；`decodeImageFile()` 在建立 `URL.createObjectURL` 之前先呼叫此函式，比對失敗立即拋出錯誤，不建立任何暫存資源。
- 更新 `qa/std_img_convert_browser.py` 的 `img_001_02`：斷言改為 `items == 0` 且狀態文字含拒絕原因（原本允許「接受或拒絕都算過」的寬鬆斷言已移除）。
- 驗證：`node qa/std-img-convert.browser.mjs` 三案例全通過，BMP 偽裝檔正確顯示 `itemCount: 0`；正常 PNG／JPG／WebP（img_001_01）與 0-byte 檔案（img_001_03）行為不受影響。

### 第 3 條（2026-07-29）

- `specs/srs.html` 的 `SRS-FR-IMG-001` shall 敘述新增磁位元組驗證要求；既有「錯誤與邊界」欄位本來就寫「BMP...必須拒絕」，這次補上讓它有明確機制依據，兩者現在一致。
- 驗證：`node -e` 檢查 srs.html 23 個 article 開合平衡、無重複 id。

### 第 4 條（2026-07-29，含使用者確認後擴大範圍）

- 原範圍只涵蓋 STD-IMG-001-02 與 STD-NFR-SEC-001-02 兩案例；實作中途發現 `create-std-fixes` 的 8 支新腳本實際涵蓋原本 39 個「規格完成待自動化」案例中的絕大多數，經詢問使用者後（見對話紀錄）確認擴大範圍，一併更新反映真實測試覆蓋，避免文件持續宣稱「39 個待自動化」與實際不符。
- 逐一核對每個腳本的實際程式碼內容（不只看測試名稱），確認其斷言真的驗證了對應 STD Case 的 Oracle，過程中發現並修正兩個問題：
  - **NFR-MAINT-001-02**：測試程式碼註解與實作不一致（註解說改「不影響安裝的欄位」，實際改的是 `package.json` 版本號），沒有真正驗證「雜湊隨依賴版本差異改變」，記錄為 F-003 並維持該案例「待自動化」，未跟其他 38 個一起標記已自動化。
  - **NFR-OFF-001-02**：一開始懷疑腳本只測 specs 文件本身，實際讀程式碼後確認它真的把 `document-tools.html` 複製到模擬 `owner/repository/docs/` 巢狀路徑並用 `file://` 開啟驗證，屬於有效證據，予以標記已自動化。
- 最終 69 個 Test Case：66 已自動化、1 待自動化（NFR-MAINT-001-02）、2 僅人工（MD-004-03、NFR-COMP-001-03 跨瀏覽器情境）。`#automation` 總表、22 張需求卡片的徽章與備註逐一更新對應腳本檔名。
- 驗證：`node -e` 程式化擷取確認 69 列案例狀態與手動盤點一致；`node qa/std.browser.mjs` 實測輸出 `done:66, pending:1, manual:2`，與靜態分析完全吻合。

### 第 5 條（2026-07-29）

- `specs/srs.html` 的 `SRS-NFR-SEC-001` 與 `specs/sdd.html` 的 `SDD-SEC-CSP-001` 補充 DOMPurify／CSP 防禦分工說明；`SDD-SEC-CSP-001` 額外記錄「不追求 hash-based CSP」的判斷理由（低邊際效益、額外建置複雜度）。
- 驗證：`node -e` 檢查 srs.html／sdd.html 結構平衡、無重複 id。

### 第 6 條（2026-07-29）發現並修正一個真實回歸

- 首次全量回歸（12 支腳本）時 `qa/image-under-1mb.browser.mjs` 逾時失敗。追查發現：該腳本注入垃圾位元組（`[1,2,3,4]`）測試損壞圖片情境，預期狀態文字含字面子字串「broken.png 無法讀取」，但第 1 條新增的 magic bytes 拒絕訊息把「無法讀取」拿掉了（原訊息「的內容不是支援的圖片格式」），導致等待逾時。
- 修正：把拒絕訊息改回含「無法讀取」關鍵字（`${file.name} 無法讀取：內容不是支援的圖片格式（PNG／JPG／WebP）。`），與既有錯誤訊息慣例（`decodeImageFile` 原本的解碼失敗訊息同樣是「檔名 無法讀取...」格式）保持一致。
- 修正後重跑全部 12 支腳本（`image-under-1mb`、`pdfjs-embed`、`pdf-compress`、`std`、`std-com`、`std-img-convert`、`std-img-resize`、`std-img-output`、`std-img-to-pdf`、`std-pdf-split-err`、`std-md`、`std-nfr`），全部 `exit code 0`，零失敗。
- 教訓：改動任何被既有測試依賴字面子字串比對的錯誤訊息時，必須先 grep 有哪些測試斷言這段文字，不能只看新程式碼本身的邏輯正確與否。

### 獨立驗收與修正（2026-07-29）

- 派 fresh general-purpose agent 依驗收條件逐條判定：8/9 通過，1 項發現真實遺漏——`readme.md` 第 58 行（目前專案狀態）已更新為新數字，但第 83 行（SSDLC 測試文件定位段落）仍停在舊的「28 個已驗證、39 個待補自動化」，同一份文件內兩處數字互相矛盾。
- 修正：把第 83 行改為「66 個案例已驗證通過；1 個因既有測試腳本邏輯缺陷（STD-NFR-MAINT-001-02，見 F-003）仍待補自動化」，與第 58 行及 `specs/std.html` 的實際數字一致。
- 驗收 agent 也確認：`detectImageMagicBytes()` 的 PNG／JPEG／WebP 簽章位元組判斷正確；`qa/std_img_convert_browser.py` 的 `img_001_02` 斷言確實嚴格（無放鬆斷言痕跡）；`findings.md` 的 F-001／F-002 原文未被覆寫，F-003 正確以追加方式加入；全部 12 支 QA 腳本實測 `exit code 0`；`specs/std.html` 的 `#automation` 總表數字與逐案例徽章統計完全相符（66/1/2）。
- 驗收 agent 標註的未驗證事項：本專案不是 git repo，無法用 `git diff` 逐位元組確認 `discuss.md` 階段二十六以前內容、`specs/prd.html`／`specs/stp.html` 完全未被更動，只能以內容檢視（無相關新增字樣）間接佐證——這是既有專案限制，非本次產出的問題。

### 第 9 條（2026-07-29，使用者授權直接修）F-003 修正

- 重寫 `qa/std_nfr_browser.py` 的 `test_nfr_maint_001_02`：改為直接改動實際嵌入建置產物的 `node_modules/jszip/dist/jszip.min.js`（附加註解位元組），取代原本無效的 `package.json` 版本欄位修改；用 `try/finally` 確保無論建置成功與否都先還原依賴原始碼，再用原始依賴重新建置一次，並斷言還原後雜湊與原始雜湊相同、改動後雜湊與原始雜湊不同。
- 執行前備份 `document-tools.html` 至 `/tmp`，執行後逐位元組比對 SHA-256 確認完全還原（`36b40fd69aaa72665f0d5b927b962c2d690d64a5bb9bbf7ac6a9ca708435c9af`），再確認 `node_modules/jszip/dist/jszip.min.js` 與 `package.json` 的 `version` 欄位（`0.1.0`）均未被污染，最後才刪除備份。
- 實測：`node qa/std-nfr.browser.mjs` 輸出 `originalHash: 36b40fd69aaa7266, rebuiltHash: 7b36e47e5c4fd614, restoredHash: 36b40fd69aaa7266`，證實雜湊確實反映依賴內容差異且測試會完整還原。
- 更新 `specs/std.html`：`STD-NFR-MAINT-001-02` 改標已自動化，卡片標題與備註同步更新；`#automation` 總表數字改為 67 已自動化／0 待自動化／2 僅人工，NFR-MAINT-001 需求列與「覆蓋缺口一覽」文字同步更新。
- 途中發現並修正一個連帶問題：`qa/std_browser.py` 原本有一條「pending 不可為 0」的保護性斷言（當初用意是防止灌水宣稱全部自動化），但現在 0 待自動化是合法的真實狀態，執行 `node qa/std.browser.mjs` 因此報錯。移除該過時斷言，改為「done + pending + manual 總和必須等於 caseRows」的等價把關邏輯，更能反映真正該防的錯誤（計數對不上），而不是禁止某個數字為 0。
- `sdd/create-std-fixes/findings.md` 以追加方式記錄「F-003 已解決」段落（原始 F-003 內容不變）。
- 最終驗證：全部 12 支 QA 腳本重跑 `exit code 0`；`document-tools.html` 最終雜湊 `36b40fd6...` 與修正前一致，確認整個過程未污染交付物。
