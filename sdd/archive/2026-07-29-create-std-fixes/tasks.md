# create-std-fixes 任務

> 本檔案是事後補齊（2026-07-29）。`create-std-fixes` 原本由 Copilot CLI 代理在未先建立 `tasks.md` 的情況下執行完成，不符合本專案「提案先行」的既定流程。為了治理紀錄完整，這裡補上任務拆解與驗收條件；實際執行過程與具體驗證數據見 `discuss.md` 的「STD 自動化迴圈（create-std-fixes）」段落。

## 背景

依 `specs/std.html` 記錄的 39 個「規格完成待自動化」案例，撰寫可重跑的 Playwright 測試腳本，並在撰寫過程中發現需要人類決定的規格與實作問題。

## 任務拆解（回溯記錄）

- [x] 1. 建立 `.github/agents/`（test-author、impl-fixer、spec-auditor 三個自訂 agent），劃定各自的檔案修改邊界。
- [x] 2. 為 39 個待自動化案例撰寫 8 對 QA 腳本（`qa/std-*.browser.mjs` ＋ `qa/std_*_browser.py`），涵蓋共通、圖片、PDF、Markdown、非功能五大類。
- [x] 3. 在撰寫測試過程中發現 `document-tools.html` 的 `updateImageButtons()` 缺少 dimension 有效性檢查（width/height 為 0 或負數時「轉換全部」按鈕未停用），新增 `isDimensionInputValid()` 修正。
- [x] 4. 發現 2 個規格疑慮（F-001 BMP 偽裝、F-002 CSP unsafe-inline），依規則寫入 `findings.md`，不直接修改 `specs/` 檔案。
- [x] 5. 執行兩輪測試迴圈，確認全部新腳本與既有腳本通過，`document-tools.html` 修正無回歸。
- [x] 6. 在 `discuss.md` 末端追加執行紀錄。

## 與 `resolve-std-findings` 的關聯

- F-001、F-002 的決策結果（是否修正、如何修正）由 `sdd/resolve-std-findings/` 提案處理，不在本資料夾範圍內。
- `resolve-std-findings` 實作過程中額外發現第 3 個問題（F-003：`test_nfr_maint_001_02` 測試邏輯缺陷，改錯欄位導致沒有驗證到真正的 Oracle），已追加到本資料夾的 `findings.md`。
- 兩個資料夾將於使用者驗收後一起歸檔為同一個時間戳記錄（`sdd/archive/2026-07-29-create-std-fixes/` 與 `sdd/archive/2026-07-29-resolve-std-findings/`）。

## 驗收條件

- 情境：當使用者查看 `qa/` 目錄，能找到 8 對新增的測試腳本，且每支都能獨立執行並回報 pass。
- 情境：當使用者查看 `document-tools.html` 的 `updateImageButtons()`，能看到 dimension 驗證邏輯正確接回按鈕停用狀態。
- 情境：當使用者查看 `findings.md`，能看到 F-001、F-002（及後續補充的 F-003）都完整記錄實測現象、根本原因、建議方向，且明確聲明「未修改規格檔案」。
- 情境：當回顧本次修改，`specs/` 五份規格文件在 `create-std-fixes` 執行期間未被修改（規格修正留給 `resolve-std-findings` 處理）。

## 已知限制

- 本檔案是回溯補齊，不是實作前的預先規劃；已知這違反本專案「先提案後實作」的標準流程，記錄於此作為透明揭露，不掩蓋這個事實。
- `.github/agents/` 三個自訂 agent 的職責邊界主要依賴 prompt 文字約束，Copilot CLI 的權限系統不會自動理解「這是規格檔案不能碰」這種語意邊界，實際執行時仍需人工在核准畫面把關（已在對話中向使用者說明此限制）。
