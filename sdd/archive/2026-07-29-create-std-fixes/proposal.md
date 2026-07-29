# proposal.md — STD 待自動化案例腳本建立

## 為什麼做

`specs/std.html` 記錄了 69 個測試案例，其中 39 個標示為「規格完成待自動化」。本次工作依 `std.html` 描述，為這 39 個案例撰寫可重跑的 Playwright 腳本，並在腳本執行過程中發現並修正 1 個實作 bug。

## 要改什麼

### 新增的 QA 腳本（共 16 個新檔案）

| 腳本 | 覆蓋的 STD Cases |
|------|----------------|
| `qa/std-com.browser.mjs` + `qa/std_com_browser.py` | STD-COM-001-01/02/03、STD-COM-002-01/02、STD-ERR-COM-001-03 |
| `qa/std-img-convert.browser.mjs` + `qa/std_img_convert_browser.py` | STD-IMG-001-01/02/03 |
| `qa/std-img-resize.browser.mjs` + `qa/std_img_resize_browser.py` | STD-IMG-002-01/02/03 |
| `qa/std-img-output.browser.mjs` + `qa/std_img_output_browser.py` | STD-IMG-003-01/02/03 |
| `qa/std-img-to-pdf.browser.mjs` + `qa/std_img_to_pdf_browser.py` | STD-IMG-005-01/02/03 |
| `qa/std-pdf-split-err.browser.mjs` + `qa/std_pdf_split_err_browser.py` | STD-PDF-002-03 |
| `qa/std-md.browser.mjs` + `qa/std_md_browser.py` | STD-MD-001-01/02/03、STD-MD-002-01/02/03、STD-MD-003-01/02/03、STD-MD-004-01/02 |
| `qa/std-nfr.browser.mjs` + `qa/std_nfr_browser.py` | STD-NFR-PRIV-001-02/03、STD-NFR-OFF-001-02、STD-NFR-SEC-001-01/02/03、STD-NFR-PERF-001-02、STD-NFR-COMP-001-02、STD-NFR-MAINT-001-02 |

### 修正的實作 bug（document-tools.html）

**Bug**：當使用者在圖片工作區的「目標寬度」或「目標高度」欄位輸入 0 或負數時，「轉換全部」按鈕未停用，仍可點擊後才拋出錯誤。

**修正**：
1. 新增 `isDimensionInputValid(input)` 函式，驗證 width/height 是否為正整數
2. 更新 `updateImageButtons()` 加入 `dimensionsValid` 檢查，不合法時停用「轉換全部」按鈕
3. 在 width/height/keepRatio/background 的事件監聽中新增 `input` 事件，即時更新按鈕狀態
4. 在不合法輸入時設定 `aria-invalid="true"`，提升無障礙

**相關 STD Case**：STD-IMG-002-02（邊界）

### 新增的 sdd 檔案

- `sdd/create-std-fixes/findings.md`：記錄 2 項規格疑慮（F-001 BMP 偽裝、F-002 CSP unsafe-inline）
- `sdd/create-std-fixes/proposal.md`：本文件

## 影響範圍

- **新增**：`qa/` 下 16 個新檔案（8 對 .mjs + .py）
- **修改**：`document-tools.html` — `updateImageButtons()` 函式加 dimension 驗證；事件監聽新增 `input` 處理
- **未動**：所有 `specs/` 檔案、`sdd/archive/`、既有測試腳本

## 驗證結果（2026-07-29）

- 第 1 輪：執行所有原有測試 → 4/4 通過；新腳本逐一修正直到全通過
- 第 2 輪（完整重跑）：12/12 支測試腳本（原有 4 + 新建 8）全部通過
- `node qa/std.browser.mjs` 顯示：caseRows=69, done=28, pending=39, manual=2
  （pending badge 維持原值因禁止修改 specs/std.html）
