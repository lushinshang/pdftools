# pdf-to-images 任務

- [x] 1. 檢查既有 PDF 清單、頁碼解析、ZIP、下載與清理程式，確認可重用介面及 PDF.js 的單檔內嵌方式。
- [x] 2. 加入並鎖定相容的 PDF.js 版本，讓建置腳本把主程式與 Worker 內嵌至單一 HTML，並以最小權限更新 CSP。
- [x] 3. 在 PDF 工作區加入來源、頁碼、JPG／PNG、渲染倍率、JPG 品質及輸出按鈕，接上即時頁碼驗證。
- [x] 4. 實作 PDF.js 文件載入與逐頁渲染，正確處理頁面尺寸、旋轉、白色 JPG 背景及實際輸出 MIME。
- [x] 5. 實作單頁下載、多頁 ZIP、固定補零檔名、進度回報，以及 Canvas、Worker、文件與暫存網址清理。
- [x] 6. 驗證 JPG、PNG、全頁、選頁、旋轉頁面、頁碼超界、損壞 PDF、加密 PDF、大型多頁 PDF 及清除工作區等情境。
- [x] 7. 回歸驗證 PDF 合併與拆分，重建單一離線 HTML，確認 Worker 不會發出外部請求，再更新 `readme.md` 並在 `discuss.md` 末端追加紀錄。

## 驗收條件

- 情境：當使用者在 PDF 工作區選擇一個未加密 PDF 且頁碼留白，工具依原始順序把全部頁面轉成所選的 JPG 或 PNG。
- 情境：當只輸出一頁，工具直接下載一張圖片；當輸出多頁，工具下載 ZIP，檔名包含補零頁碼且順序正確。
- 情境：當使用者選擇 JPG，可調整品質且透明背景以白色輸出；選擇 PNG 時不顯示無效的品質控制。
- 情境：當輸入頁碼超過來源 PDF 總頁數、格式錯誤或反向範圍，畫面立即說明原因並停用轉換。
- 情境：當 PDF 頁面帶有旋轉資訊，輸出圖片方向與使用者閱讀 PDF 時一致。
- 情境：當 PDF 已加密、損壞或無法渲染，工具顯示明確錯誤，不破壞已載入的其他 PDF。
- 情境：當轉換多頁 PDF，畫面持續顯示目前頁數，處理完成或清除工作區後不保留大型 Canvas、PDF.js 文件或 Worker 暫存。
- 情境：當直接雙擊 HTML、斷網操作或部署至 GitHub Pages，PDF.js 與 Worker 都從同一 HTML 啟動，不請求 CDN 或外部檔案。
- 情境：新增 PDF 轉圖片後，原有的至少兩檔合併限制與拆分頁碼即時驗證仍正常。

## 實作紀錄

### 第 1 條（2026-07-29）

- 重用 `pdfEntries` 中已驗證的 `bytes`、`pageCount` 與來源檔名，不要求使用者重新上傳 PDF。
- 重用 `parsePdfPageGroups()` 的單頁、範圍、反向範圍及頁數上限規則；PDF 轉圖片另包一層，讓空白代表全部頁面。
- 重用 `safeBaseName()`、`canvasToBlob()`、`triggerDownload()`、JSZip 與工作區暫存下載網址管理。
- 擴充 `renderPdfSplitSources()` 與 `updatePdfControls()`，讓拆分與轉圖片各自維持來源選擇及驗證狀態。
- 擴充 `clearPdfWorkspace()` 清除 PDF.js 文件、渲染工作、Worker Blob URL 及轉圖控制項。
- 單檔內嵌採「固定版本 PDF.js 主程式建置為瀏覽器全域 IIFE；Worker 原始碼以 Base64 內嵌，執行時只建立本機 Blob Worker」；CSP 僅把 `worker-src` 從 `'none'` 調整為 `blob:`，`connect-src` 保持 `'none'`。

### 第 2 條（2026-07-29）

- 鎖定 `pdfjs-dist@6.1.200` 與建置期 `esbuild@0.25.12`，版本同時記錄於 `package.json` 及 `package-lock.json`。
- PDF.js 主程式建置為 IIFE；Worker 建置為 classic Worker 後轉成 Base64，避免直接雙擊 HTML 時的 module Worker／假 Worker 載入問題。
- 建置腳本以「第一個第三方程式標籤至應用程式主腳本」為明確邊界重建依賴區，連續建置兩次的 SHA-256 完全一致。
- CSP 只將 `worker-src` 放寬為 `blob:`，`connect-src` 仍為 `'none'`，HTML 內沒有外部 `<script src>`。
- 本機 Chrome 以 `file://` 驗證 PDF.js 版本、內嵌 Worker、單頁 PDF 讀取與清理；測試期間沒有 HTTP／HTTPS 請求。

### 第 3 條（2026-07-29）

- PDF 工作區新增「PDF 轉圖片」區塊，直接重用已載入 PDF 清單，提供來源、頁碼、JPG／PNG、1×～3× 倍率、JPG 品質及輸出按鈕。
- 頁碼留白代表全部頁面；選頁重用既有解析規則，即時處理有效範圍、格式錯誤、反向範圍與超出總頁數。
- PNG 會隱藏且停用 JPG 品質；切回 JPG 時顯示目前百分比。
- 本機 Chrome 驗證 3 頁來源的全頁預設、選頁、超界、反向範圍、格式切換、倍率預設與無障礙錯誤狀態。

### 第 4 條（2026-07-29）

- 執行時從 HTML 內的 Base64 建立本機 classic Worker，明確交給 PDF.js，避免 `file://` 假 Worker。
- 載入 PDF.js 時複製來源位元組，避免 Worker 傳輸資料後影響原本合併與拆分功能；同時停用 PDF 內 JavaScript 評估與 Worker 外部抓取。
- 每頁依 PDF.js viewport 與頁面旋轉建立 Canvas；JPG 先鋪白底，PNG 保留透明能力，輸出後核對瀏覽器回報的 MIME。
- 每頁完成或失敗都會清理 page 與 Canvas；Chrome 驗證 90° 旋轉後由 200×100 變成 100×200，JPG／PNG MIME 正確且 JPG 空白處為純白。

### 第 5 條（2026-07-29）

- 依使用者頁碼順序逐頁渲染；單頁直接下載圖片，多頁以不重壓縮方式打包 ZIP，降低額外 CPU 與記憶體負擔。
- 單頁使用 `來源-page-補零頁碼`；多頁再加 3 位輸出序號，避免重複頁碼覆蓋並維持 ZIP 排序。
- 狀態列顯示來源載入、目前輸出頁、來源頁碼與 ZIP 百分比。
- 完成、失敗、取消、清除工作區或離開頁面時，會清理 Canvas、page、LoadingTask、Worker、Worker Blob URL 與下載暫存網址。
- Chrome 實測單頁 PNG 與 3 頁 JPG ZIP；檔案簽章、檔名、ZIP 順序、逐頁進度皆正確，完成後活動 Worker 與 Blob URL 均為 0。

### 第 6 條（2026-07-29）

- 完整瀏覽器測試涵蓋 JPG、PNG、頁碼留白全頁、指定頁、超界、反向範圍與 90° 旋轉頁面。
- 實際產生損壞 PDF 與密碼加密 PDF，確認各自顯示明確原因，且原先已載入的有效 PDF 仍保留可用。
- 以 640×900、24 頁 PDF 驗證逐頁轉換、ZIP 項目數、首頁／末頁補零檔名與順序。
- 在 3×、24 頁轉換途中執行「清除目前工作區」，確認清單與控制項立即重設，稍後活動 Worker 與 Blob URL 皆為 0。
- JPG 結果另以影像解碼確認背景像素為純白；旋轉 PNG 的實際尺寸為 100×200。

### 第 7 條（2026-07-29）

- 同一來源完成 PDF 轉圖後再合併，輸出 3 頁的尺寸與來源順序一致；拆分 `2,1` 的輸出頁序正確；只剩一個 PDF 時合併維持停用。
- 最終建置連續執行兩次，產物完全一致，沒有外部 `<script src>`；Chrome 測試的 HTTP／HTTPS 請求為 0。
- 既有圖片 1 MiB 全套瀏覽器測試再次通過，確認新增 PDF.js 沒有破壞圖片工作區。
- `readme.md` 已更新目前功能、技術選型、限制、驗收方式、SDD 狀態與變更紀錄；`discuss.md` 僅在末端追加階段十五。
- 最終 HTML 為 3,260,078 bytes，SHA-256：`3121f8f6dc211d29db1855639acc8f06d4ecbb7fc584974b6cab648d6b6745c4`；production dependency 離線稽核為 0 個已知漏洞。
