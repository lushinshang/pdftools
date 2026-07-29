# findings.md — 規格與實作疑慮記錄

> **規則**：僅追加，不覆寫既有段落。

---

## 2026-07-29 — 第 1 輪 STD 自動化迴圈

### F-001：STD-IMG-001-02 — Chrome 接受 BMP 偽裝 PNG（規格疑慮）

- **需求 ID**: SRS-FR-IMG-001（圖片格式轉換）
- **STD Case**: STD-IMG-001-02（邊界）
- **實測現象**:
  - 測試建立一個 MIME type = `image/png` 但內容為合法 BMP 的 File 物件，注入 `#image-file-input`
  - Chrome 的 `img.decode()` 使用格式嗅探（magic bytes），成功解碼 BMP 內容
  - 狀態文字顯示「已加入 1 張圖片」，未拒絕
- **現行規格期待**（STD-IMG-001-02）: 解碼階段即被拒絕並顯示原因，不建立任何 imageEntries 項目
- **根本原因**: Chrome（及多數現代瀏覽器）的圖片解碼器以 magic bytes 為準，不以 MIME type 為準。BMP 可被成功解碼。
- **對其他需求的影響**:
  - SRS-FR-IMG-001 未明確要求 MIME 嚴格驗證
  - 若要實作拒絕，需在 app 端讀取前幾 bytes 自行驗證 magic（PNG=89 50 4E 47、JPG=FF D8 FF、WebP=RIFF...WEBP）
- **建議調整方向**:
  1. 修改 STD-IMG-001-02 的期待結果，承認現有瀏覽器行為（不同格式被接受後仍可正常轉換）
  2. 或在 SRS-FR-IMG-001 新增 FR：「必須驗證上傳檔案的 magic bytes，拒絕 MIME 不符的檔案」
- **我沒有動規格檔案，以上僅為建議。**

---

### F-002：STD-NFR-SEC-001-02 — script-src unsafe-inline（規格疑慮）

- **需求 ID**: SRS-NFR-SEC-001（CSP 與內容安全）
- **STD Case**: STD-NFR-SEC-001-02（邊界）
- **實測現象**:
  - 文件 CSP 包含 `script-src 'unsafe-inline'`
  - 這意味著透過 DOM 動態插入的 `<script>` 標籤內容理論上也會執行（XSS 風險）
- **根本原因**:
  - `document-tools.html` 是單一離線 HTML 檔案，所有應用程式邏輯以 inline `<script>` 撰寫
  - 若要移除 `unsafe-inline`，需將所有 JS 移至外部檔案（違反「單一 HTML 離線」設計目標）或使用 hash-based CSP（每次修改均需更新 hash）
- **可驗證部分**:
  - `worker-src blob:` 正確限制 Worker 來源（data: 被阻擋）✅
  - `connect-src 'none'` 阻止外部連線 ✅
  - `default-src 'none'` 阻止預設外部資源 ✅
- **對其他需求的影響**:
  - STD-MD-002-02（XSS 清理）仍然有效，因為預覽使用 DOMPurify 清理，不依賴 CSP
  - 實際 XSS 風險較低（離線工具，無後端，無 cookie/session）
- **建議調整方向**:
  1. 在 STD-NFR-SEC-001-02 說明「inline script 保護由 DOMPurify 而非 CSP 提供」
  2. 或評估是否值得改用 hash-based CSP 以強化安全
- **我沒有動規格檔案，以上僅為建議。**

---

## 2026-07-29 — `resolve-std-findings` 驗收過程中新增

### F-003：STD-NFR-MAINT-001-02 — `qa/std_nfr_browser.py` 的 `test_nfr_maint_001_02` 沒有驗證到 Oracle 宣稱的行為（測試邏輯缺陷）

- **需求 ID**: SRS-NFR-MAINT-001（固定版本與可重現建置）
- **STD Case**: STD-NFR-MAINT-001-02（邊界）
- **實測現象**:
  - 該測試的程式碼註解寫「實際上改一個不影響安裝的欄位（description）來觸發版本差異」，但實際程式碼是 `pkg_data["version"] = pkg_data.get("version", "0.1.0") + ".1"`，改的是 `package.json` 頂層的 `version` 欄位，不是任何依賴套件的版本
  - `scripts/embed-dependencies.mjs` 的建置邏輯只讀取 `node_modules` 內實際套件版本，不讀取 `package.json` 頂層 `version` 欄位
  - 因此重建後雜湊與原雜湊必然相同，測試斷言「原雜湊 == 重建雜湊時視為 pass」，這是一個測試無論如何都會通過、卻沒有驗證任何實質行為的假陽性
- **現行規格期待**（STD-NFR-MAINT-001-02）: 「建置產物雜湊隨版本差異改變」——這需要真的改一個 `node_modules` 內實際依賴的版本後重新建置才能驗證
- **根本原因**: 測試作者的程式碼註解與實際實作不一致，選錯了要修改的欄位
- **對其他需求的影響**: 無，僅此案例本身的自動化狀態受影響
- **建議調整方向**:
  1. 重寫測試：修改一個實際嵌入建置產物的依賴版本（例如暫時複製一份修改過版本號的 `node_modules/jspdf` 或改用建置腳本可辨識的其他機制），確認雜湊真的改變
  2. 在完成前，`STD-NFR-MAINT-001-02` 維持「規格完成待自動化」，不得標為已自動化
- **我沒有動規格檔案（除了把此案例標示維持待自動化並記錄本發現），以上僅為建議；測試腳本本身的修正留待下一輪任務。**

---

## 2026-07-29 — F-003 已解決

- 依 F-003 建議方向 1，重寫 `qa/std_nfr_browser.py` 的 `test_nfr_maint_001_02`：改為直接改動實際嵌入建置產物的 `node_modules/jszip/dist/jszip.min.js` 內容（附加一段註解位元組），而非無效的 `package.json` 版本欄位。
- 實測結果：原始雜湊 `36b40fd6...`，改動依賴後重建雜湊變為 `7b36e47e...`（確認雜湊真的反映依賴內容差異），還原依賴後重建雜湊回到 `36b40fd6...`（確認測試不會弄髒建置產物）。
- `specs/std.html` 的 `STD-NFR-MAINT-001-02` 已改標為已自動化；`#automation` 總表更新為 67 已自動化／0 待自動化／2 僅人工。
- 全部 12 支既有＋新增 QA 腳本重跑，`exit code 0`；`document-tools.html` 最終雜湊與測試前一致，確認未被測試過程污染。
- **此發現已解決，不再是待處理事項。**

---
