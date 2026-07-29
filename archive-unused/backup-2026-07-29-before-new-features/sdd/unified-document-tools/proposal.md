# unified-document-tools 提案

- 類型：新功能
- 日期：2026-07-29

## 為什麼做

目前專案只有技術討論紀錄，尚未提供可以直接使用的離線工具。這個需求要把圖片處理、PDF 頁面處理及 Markdown 輸出整合成一個實體 HTML，讓使用者可以直接雙擊開啟，也能放到 GitHub Pages，而且檔案全程只在瀏覽器本機處理。

## 要改什麼

- 新增單一實體檔案 `document-tools.html`，不依賴後端、CDN 或執行時外部下載。
- 在同一頁面提供「圖片工具」、「PDF 頁面工具」、「Markdown 工具」三個工作區。
- 圖片工具支援 PNG、JPG／JPEG、WebP 格式轉換、縮放、品質調整、壓縮、批次 ZIP，以及多張圖片排序後轉成 PDF。
- PDF 頁面工具支援多檔排序合併、依頁碼範圍拆分、每頁分檔、ZIP 下載，以及基本 Metadata 讀取、修改與清除。
- Markdown 工具支援載入、編輯、儲存、即時安全預覽、匯出 HTML，以及透過瀏覽器列印／另存 PDF。
- 共用檔案選取、拖放、進度、錯誤、清除工作資料及下載介面。
- 圖片產生的 PDF 可以直接交給 Metadata 工具處理，不必先下載再重新載入。
- 新增 `readme.md`，記錄功能規劃、隱私原則、使用方式、限制、驗收方式及 AI 維護規範。
- 在 `discuss.md` 末端追加本次提案與實作決策，不刪除或改寫既有紀錄。
- 第一版不包含 OCR、PDF 轉圖片、PDF 文字擷取、PDF 頁面縮圖、PDF 加密／解密、PWA、Service Worker 或其他需要外部 Worker、WASM、語言模型的功能。

## 影響範圍

- 新增：`document-tools.html`
- 新增：`readme.md`
- 修改：`discuss.md`，僅在檔案末端追加紀錄
- 新增：`sdd/unified-document-tools/proposal.md`
- 新增：`sdd/unified-document-tools/tasks.md`
- 實作時若需要建置輔助檔案，僅能新增必要的套件鎖定或建置腳本，並先在變更紀錄中說明；最終使用者交付物仍必須是單一 `document-tools.html`
