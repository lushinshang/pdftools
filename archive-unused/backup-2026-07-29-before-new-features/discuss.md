# PDF 工具箱專案 — 技術討論與對話日誌 (discuss.md)

> **⚠️ AI 編輯與維護規範 (Strict Rules)**：
> 1. **僅限新增 (Append-only)**：本檔案記錄所有技術討論、需求確認與架構評估歷程，後續僅能於檔案末端追加內容，嚴禁刪除任何既有文字。
> 2. **修改標註規範**：若未來針對過往內容進行補充、更正或廢棄，必須保留原始文字並加上顯眼刪除線與修改標記（例如：`~~原始紀錄~~ [修改記號 2026-07-28]：說明...`）。
> 3. **嚴禁刪除 (No Deletion)**：不得刪除歷史對話脈絡與決策紀錄。

---

## 📌 階段一：GitHub 儲存庫 `lushinshang/PDF_TO_JPG` 分析報告

- **時間**：2026-07-28
- **對話主題**：讀取與解析 GitHub 專案 `lushinshang/PDF_TO_JPG`

### 1. 專案簡介
本專案為一個 100% 客戶端運作、零後端伺服器依賴的靜態網頁工具。主要功能為將 PDF 檔案自動切分成頁並轉換為 JPG 圖片，支援打包 ZIP 一鍵下載，極為適合部署至 GitHub Pages 託管。

### 2. 技術架構與套件選型
- **網頁基礎**：HTML5 / CSS3 / JavaScript (ES6+)，純靜態架構。
- **PDF 渲染**：Mozilla `PDF.js`，於 HTML5 `<canvas>` 繪製向量 PDF 頁面。
- **圖片匯出**：`Canvas.toBlob('image/jpeg')` 轉為 JPEG Blob 物件。
- **記憶體管理**：採用 `URL.createObjectURL` 與 `revokeObjectURL`，避免 Base64 DataURL 造成記憶體洩漏。
- **壓縮打包**：使用 `JSZip` 打包所有 JPG 圖片並觸發瀏覽器下載。
- **開發規範**：遵循 SDD (Specification-Driven Development) 與 TDD (Test-Driven Development)，內建 `test.html` 單元測試 Runner。

### 3. 資安防禦強度
- **0% 後端風險**：零 Server-side API，免疫 SQL Injection、Command Injection 或遠端程式碼執行 (RCE) 漏洞。
- **惡意腳本隔離**：`PDF.js` 將 PDF 向量與文字渲染為點陣圖，無效化 PDF 內嵌的潛在惡意腳本。

---

## 📌 階段二：圖檔合併為 PDF 的技術可行性評估 (`jsPDF` vs `pdf-lib`)

- **時間**：2026-07-28
- **對話主題**：討論是否可以做到「多張圖檔合併為單一 PDF」？

### 1. 技術可行性
完全可行！與「PDF 轉 JPG」相同，圖檔合併為 PDF 亦能 100% 在前端瀏覽器本地完成。

### 2. 兩大套件方案對比

| 評估維度 | 方案 A：`jsPDF` (純圖檔轉換推薦) | 方案 B：`pdf-lib` (進階 PDF 編輯) |
| :--- | :--- | :--- |
| **主要定位** | **全新 PDF 生成 (Document Creation)** | **PDF 結構編輯與操作 (PDF Manipulation)** |
| **核心強項** | 將圖片/繪圖/文字**「從無到有」繪製**成 PDF | 編輯既有 PDF (拆分、合併、簽名、加浮水印) |
| **API 簡易度** | 簡單直覺（`doc.addImage()`, `doc.save()`） | 偏底層，需處理 Raw Buffer 與頁面 Embed |
| **打包體積** | 較小 (約 100~200 KB) | 較大 (約 300~500 KB) |

---

## 📌 階段三：`pdf-lib` 無損頁面拆分與合併的核心差異

- **時間**：2026-07-28
- **對話主題**：深入探討 `pdf-lib` 是否能拆分 PDF 中某幾頁並合併為新 PDF？`jsPDF` 是否做不到？

### 1. `pdf-lib` 的無損拆分能力
- **原理**：能直接解析與操作 PDF 底層二進位物件結構，使用 `copyPages()` 抽取特定頁面並寫入新 PDF。
- **優勢**：**無損品質**。保留原始向量圖形、可選取/可搜尋的文字內容與連結，且檔案體積小。

### 2. `jsPDF` 的限制
- **原生做不到**：`jsPDF` 無法解析與讀取既有 PDF 的二進位頁面結構。
- **硬做代價大**：若配合 `PDF.js` 強制把 PDF 頁面渲染成圖片再放入 `jsPDF`，會導致**文字無法選取 (點陣化)**、**解析度失真**與**檔案體積暴增**。

---

## 📌 階段四：`jt-doc-tools` 專案契合度分析

- **時間**：2026-07-28
- **對話主題**：分析開源專案 `jt-doc-tools` (Jason Tools 文件工具箱) 的 41 個功能中，有多少可以透過「純前端離線網頁」實現？

### 1. 核心理念契合
兩者 100% 契合於「**不上雲、維護資料安全與隱私**」，避免將敏感檔案上傳至第三方線上 PDF 網站。

### 2. 23 個純前端離線可實現功能清單 (佔總數約 60%)

1. **PDF 轉 JPG / PNG 圖片** (`PDF.js` + `JSZip`)
2. **圖片 (JPG/PNG) 合併轉 PDF** (`jsPDF` / `pdf-lib`)
3. **TXT / Markdown 轉 PDF** (`jsPDF`)
4. **網頁 HTML 轉 PDF** (`html2canvas` + `jsPDF`)
5. **圖片格式轉換 (PNG/JPG/WebP)** (Canvas)
6. **圖片壓縮與縮放** (Canvas)
7. **PDF 檔案合併 (Merge)** (`pdf-lib`)
8. **PDF 頁面拆分 (Split)** (`pdf-lib`)
9. **PDF 頁面旋轉 / 重排 / 刪除 / 插入頁碼** (`pdf-lib`)
10. **PDF 浮水印加蓋** (`pdf-lib`)
11. **用印與電子簽名** (`pdf-lib`)
12. **證件掃描拼合 (正反面合成 A4)** (Canvas)
13. **PDF 文字擷取** (`PDF.js`)
14. **PDF 內嵌圖片萃取** (`PDF.js` / `pdf-lib`)
15. **PDF 附件萃取** (`pdf-lib`)
16. **字數 / 字元 / 段落統計分析** (純 JS)
17. **清單處理 (排序 / 去重 / 篩選)** (純 JS)
18. **電子發票 QR Code 解碼** (`jsQR`)
19. **PDF 設定密碼與加密** (`pdf-lib`)
20. **PDF 密碼解密與移除保護** (`pdf-lib` / `PDF.js`)
21. **PDF 中繼資料 (Metadata) 清除與修改** (`pdf-lib`)
22. **PDF 劃線遮罩 / 敏感資料塗黑 (Redaction)** (`pdf-lib`)
23. **PDF 註解平面化 (Flatten Annotations)** (`pdf-lib`)

---

## 📌 階段五：網頁 HTML / URL 轉 PDF 的技術限制與動態 DOM 分析

- **時間**：2026-07-28
- **對話主題**：網頁 HTML 轉 PDF 是否可以用網址轉檔？原始碼轉檔是否等於實際看到的網頁？

### 1. 為什麼純前端無法直接輸入任意網址 (URL) 轉 PDF？
- **跨網域安全限制 (CORS)**：瀏覽器資安政策禁止前端 JS 讀取外部網域內容。
- **缺少無頭瀏覽器 (Headless Browser)**：純前端無法在瀏覽器內部啟動完整的 Chrome 引擎來繪製外部網頁（線上網址轉 PDF 工具後端皆跑 Puppeteer / Playwright）。

### 2. 為什麼「原始碼 (View Source)」≠「眼見為實的網頁」？
- **動態 DOM (JavaScript Rendering)**：現代網頁（如 React/Vue）初始 HTML 往往只有空殼 `<div id="app"></div>`，內容是靠 JS 呼叫 API 動態繪製的。只抓原始碼會漏掉動態內容。
- **相對路徑失效 (404 Error)**：原始碼內的 CSS 與圖片多為相對路徑，貼至獨立環境會找不到檔案。
- **權限與 Session**：登入後的個人化頁面無法單靠原始碼還原。

---

## 📌 階段六：精選 11 項核心功能之純前端可行性評估

- **時間**：2026-07-28
- **對話主題**：針對使用者精選的 11 項核心功能（含格式轉換、頁面編輯拆分、文字擷取、加密解密與中繼資料），依專案方法論評估可行性。

### 1. 精選 11 項功能與技術審核清單 (可行性：100% 全部通過)

#### 📁 一、格式轉換與處理 (5 個)
1. **PDF 轉 JPG / PNG 圖片** (`PDF.js` + `JSZip`)：✅ **已實現**（即專案 `PDF_TO_JPG`）。
2. **圖片 (PNG/JPG/WebP/BMP) 合併轉 PDF** (`jsPDF` / `pdf-lib`)：✅ **完全可行**，經 Canvas 導出至 PDF 頁面。
3. **Markdown 轉 PDF** (`marked.js` + `jsPDF`)：✅ **完全可行**，由 `marked.js` 解析 MD 語法再繪製。
4. **圖片格式轉換 (PNG/JPG/WebP/BMP)** (`Canvas`)：✅ **完全可行**，瀏覽器原生 Blob 導出。
5. **圖片壓縮** (`Canvas`)：✅ **完全可行**，使用 Canvas `toBlob(type, quality)` 調整解析度與壓縮品質。

#### ✂️ 二、PDF 頁面編輯與組合 (2 個)
6. **PDF 檔案合併 (Merge)** (`pdf-lib`)：✅ **完全可行**，二進位無損頁面複製。
7. **PDF 頁面拆分 (Split)** (`pdf-lib` + `JSZip`)：✅ **完全可行**，支援自訂頁碼範圍（如 `1-3, 5, 8-10`）拆分成多檔或打包 ZIP。

#### 🔍 三、內容萃取與數據處理 (1 個)
8. **PDF 文字擷取 (Markdown)** (`PDF.js` `getTextContent`)：✅ **完全可行**，讀取文字位置矩陣經純 JS 整理段落導出 MD。

#### 🔒 四、資安與保護 (3 個)
9. **PDF 設定密碼與加密** (`pdf-lib`)：✅ **完全可行**，存檔時帶入 `userPassword` / `ownerPassword`。
10. **PDF 密碼解密與移除保護** (`pdf-lib` / `PDF.js`)：✅ **完全可行**，輸入正確密碼解開後重新二進位匯出。
11. **PDF 中繼資料 (Metadata) 清除/修改** (`pdf-lib`)：✅ **完全可行**，原生支援 `setTitle()`, `setAuthor()`, `setKeywords()` 讀取、修改與清空。

---
*（此檔案遵循 Append-only 規範，後續對話與開發紀錄請於此線下方繼續追加）*

---

## 📌 階段七：離線式 HTML PDF 工具箱開發提案

- **時間**：2026-07-28
- **對話主題**：將 11 項核心功能整合為可離線運作、可部署至 GitHub Pages 的純前端工具箱

### 1. 提案結論

本案可採「**純前端靜態 PWA（Progressive Web App）**」實作，不設後端、不上傳使用者檔案，建置後輸出一般 HTML、CSS、JavaScript、Web Worker 與必要的字型／WASM 靜態資產，因此可部署至 GitHub Pages。

建議不要把「離線」限定為必須直接雙擊單一 `index.html`。PDF.js Worker、WebAssembly、ES Module 與瀏覽器 `file://` 安全政策在不同瀏覽器中可能有相容性問題。正式支援模式如下：

1. **GitHub Pages 線上開啟**：所有檔案仍只在瀏覽器本機處理，不會上傳。
2. **PWA 離線模式**：首次載入後由 Service Worker 快取完整應用程式，斷網仍可使用。
3. **離線 ZIP 發行版**：提供完整靜態資產；以本機靜態伺服器開啟。直接雙擊 `file://` 僅列為盡力支援，不作主要保證。

### 2. 必須更正的既有技術判斷

1. ~~**PDF 設定密碼與加密採用 `pdf-lib`，可直接以 `userPassword` / `ownerPassword` 存檔。**~~  
   **[修改記號 2026-07-28]**：上游 `Hopding/pdf-lib` 官方明確表示目前不支援加密文件，也沒有可直接用於既有 PDF 的正式加密存檔 API。`ignoreEncryption: true` 並不是解密。

2. ~~**PDF 密碼解密與移除保護採用 `pdf-lib` / PDF.js 即可重新二進位匯出。**~~  
   **[修改記號 2026-07-28]**：PDF.js 能使用正確密碼讀取及渲染 PDF，但不是完整的 PDF 寫入器；上游 `pdf-lib` 也不能可靠解密後重寫。此功能必須改用支援加密寫入的引擎。

3. ~~**Canvas 可原生輸出 PNG/JPG/WebP/BMP。**~~  
   **[修改記號 2026-07-28]**：HTML 標準只要求瀏覽器必須支援 Canvas 輸出 PNG；主流瀏覽器通常另支援 JPEG、WebP，但 BMP 輸出不是標準保證，需自備 BMP Encoder。

4. ~~**PDF.js `getTextContent()` 可直接整理為完整 Markdown。**~~  
   **[修改記號 2026-07-28]**：`getTextContent()` 提供文字片段、座標、方向、尺寸與換行提示，不直接提供標題、段落、表格等語意。Markdown 輸出必須採啟發式版面分析；掃描型 PDF 若沒有文字層，需另加 OCR，暫不納入第一版。

### 3. 建議產品架構

- **應用形式**：Vanilla TypeScript + Vite 靜態建置，不採用重型前端框架。
- **部署形式**：GitHub Pages + GitHub Actions；所有路徑須支援 repository subpath。
- **離線能力**：Web App Manifest + Service Worker 預快取；第三方套件、PDF.js Worker、字型與 WASM 全部放在本站，不依賴 CDN。
- **工作執行**：耗時的 PDF 渲染、ZIP、圖片轉碼與密碼處理放入 Web Worker，主畫面保留進度、取消與錯誤回報能力。
- **記憶體策略**：逐頁處理、限制並行數、完成後立即釋放 Canvas、ArrayBuffer 與 Object URL，避免大型 PDF 使分頁崩潰。
- **共同介面**：拖放／選檔、檔案清單、排序、設定面板、預覽、進度、取消、結果下載與「清除工作資料」。

建議目錄：

```text
index.html
src/
  app/
  core/
    files/
    images/
    pdf/
    downloads/
  tools/
    pdf-to-images/
    images-to-pdf/
    markdown-to-pdf/
    image-converter/
    image-compressor/
    pdf-merge/
    pdf-split/
    pdf-to-markdown/
    pdf-protect/
    pdf-unlock/
    pdf-metadata/
  workers/
public/
  fonts/
  icons/
tests/
```

### 4. 11 項功能的落地選型

| 功能 | 建議引擎 | 實作與驗收重點 |
| :--- | :--- | :--- |
| PDF 轉 JPG / PNG | PDF.js + JSZip | 可選頁面、倍率／DPI、JPG 品質、透明背景處理、逐頁或 ZIP 下載 |
| 圖片合併轉 PDF | jsPDF | 支援拖曳排序、A4／Letter／依圖片尺寸、直橫向、自動旋轉、邊界與填滿方式；BMP 先解碼為像素 |
| Markdown 轉 PDF | marked + DOMPurify + jsPDF | 即時預覽、繁中內嵌字型、A4 分頁；提供「可選文字」與「高還原度點陣化」模式並清楚標示差異 |
| 圖片格式轉換 | Canvas + BMP Codec | PNG/JPEG/WebP 使用瀏覽器編碼器；BMP 使用獨立 Encoder，並檢查實際輸出 MIME，不能只改副檔名 |
| 圖片壓縮 | Canvas | 可調尺寸、長邊、百分比與品質；PNG 為無損格式，品質滑桿不應假裝具有 JPEG 式壓縮效果 |
| PDF 合併 | pdf-lib | 保留原始向量頁面；可排序檔案與頁面，輸出後驗證總頁數 |
| PDF 拆分 | pdf-lib + JSZip | 支援 `1-3,5,8-10`、每頁一檔、選取頁合成一檔、多群組拆分與 ZIP |
| PDF 文字擷取為 Markdown | PDF.js | 依座標、字級、行距推測閱讀順序、標題與段落；多欄、表格、文字編碼及掃描檔需顯示限制提示 |
| PDF 設定密碼／加密 | 加密引擎 PoC | 不使用上游 pdf-lib 假裝完成；先評估 `@cantoo/pdf-lib`／`@libpdf/core`，若相容性不足則採自行從官方 qpdf 原始碼建置並稽核的 WASM |
| PDF 解密／移除保護 | 同一加密引擎 | 僅在使用者提供正確密碼時處理；測試 AES-128、AES-256、舊式 RC4、空密碼與錯誤密碼 |
| PDF Metadata 清除／修改 | pdf-lib | 第一版明確限定 Title、Author、Subject、Keywords、Creator、Producer 與日期；Info Dictionary 與 XMP 是否同步清除須分別檢查 |

### 5. 密碼功能的決策閘門

密碼功能是本案唯一需要先做技術驗證、再承諾正式支援的區塊。建議先建立小型 PoC，通過以下條件後才併入正式 UI：

1. 可對既有 PDF 設定開啟密碼並以 AES-256 寫出。
2. 可用正確密碼解開常見 AES-128、AES-256 PDF，再輸出無密碼版本。
3. 文字、向量圖、書籤、表單、附件與頁面尺寸不因重寫而遺失。
4. Chrome、Edge、Firefox、Safari 均可開啟輸出檔。
5. 所採套件或 WASM 的來源、版本、授權與雜湊固定，不載入遠端執行碼。

如果 PoC 無法達成以上條件，第 9、10 項應標記為「實驗功能」，不能宣稱 11 項全部正式完成。

### 6. 資安與隱私基線

- 預設 `connect-src 'none'`，不傳送檔案、檔名、密碼、內容、分析事件或錯誤內容。
- 不使用 CDN、第三方字型、遙測、廣告或遠端 API。
- Markdown 中的原始 HTML 必須先經 DOMPurify 清理，預覽區採隔離容器，阻止 XSS。
- 檔案除驗證副檔名外，還要檢查 MIME 與 magic bytes。
- 密碼只存於當次工作記憶體，不寫入 Local Storage、IndexedDB、URL、Console 或錯誤紀錄。
- 工作結束、取消或切換工具時釋放 Object URL、Canvas 與大型 Buffer。
- UI 固定顯示「所有處理均在此裝置完成」，並提供可自行驗證的 Network 說明。

### 7. 建議開發里程碑

#### M0：架構與高風險 PoC

- 建立靜態 PWA、GitHub Pages base path、Worker 通訊與共用檔案流程。
- 驗證 PDF 加密／解密候選引擎。
- 驗證 BMP 編解碼、繁中字型、PDF.js Worker 及大型檔案記憶體策略。

#### M1：低風險核心工具

- PDF 轉 JPG／PNG。
- 圖片合併轉 PDF。
- 圖片格式轉換與壓縮。
- PDF 合併、拆分。
- Metadata 清除／修改。

#### M2：內容與版面工具

- Markdown 轉 PDF。
- PDF 文字擷取為 Markdown。
- 建立多欄、表格、繁中、直排與掃描檔的限制提示及測試樣本。

#### M3：資安工具與正式離線發行

- 通過 PoC 的 PDF 設密碼與解密功能。
- 完成 CSP、離線快取、依賴授權清單、錯誤處理與瀏覽器相容性測試。
- GitHub Actions 自動建置與 GitHub Pages 部署。
- 產出版本化離線 ZIP。

### 8. 完成定義

每一項工具必須同時具備：

1. 正常流程、錯誤檔案、空檔案、取消與重試測試。
2. 至少 Chrome、Edge、Firefox、Safari 桌面版驗證。
3. 手機版可操作；大型工作若超出裝置能力，須在開始前提示。
4. 輸出檔可由 PDF.js 重新開啟，並自動檢查頁數、圖片格式或 Metadata。
5. 斷網狀態可使用，Network 面板不出現檔案內容外傳。
6. 未支援的 PDF、圖片或瀏覽器能力要明確報錯，不可輸出看似成功的損壞檔案。

### 9. 技術資料核對來源

- 上游 pdf-lib Encryption Handling：<https://github.com/Hopding/pdf-lib#encryption-handling>
- pdf-lib `PDFDocument` API：<https://pdf-lib.js.org/docs/api/classes/pdfdocument>
- PDF.js API：<https://mozilla.github.io/pdf.js/api/>
- HTML Canvas 點陣圖序列化規範：<https://html.spec.whatwg.org/multipage/canvas.html#serialising-bitmaps-to-a-file>
- qpdf Encryption 文件：<https://qpdf.readthedocs.io/en/stable/cli.html#encryption>
- `@cantoo/pdf-lib`：<https://github.com/cantoo-scribe/pdf-lib>
- LibPDF：<https://github.com/libpdf-js/core>

---
*（本階段為開發提案；功能優先序與加密引擎需於 M0 PoC 後定案。）*

---

## 📌 階段八：功能範圍修訂、單一 HTML 分組與 OCR 架構釐清

- **時間**：2026-07-29
- **對話主題**：確認加密／解密可行性、移除 BMP、釐清 PDF 轉 Markdown 與 OCR，以及判斷哪些功能適合單一 HTML

### 1. 本輪範圍修訂

#### 1.1 PDF 加密／解密

~~**PDF 無法在純前端環境加密或解密。**~~  
**[修改記號 2026-07-29]**：PDF 加密／解密可以在瀏覽器本機完成，也能部署至 GitHub Pages；真正限制是不能使用上游 `Hopding/pdf-lib` 假裝完成。

- 上游 `pdf-lib` 不支援真正的加密文件載入、解密及重新加密。
- PDF.js 可使用正確密碼讀取和渲染 PDF，但不是完整的 PDF 寫入器，不能單獨輸出解除密碼後的原始結構 PDF。
- jsPDF 可替它新建立的 PDF 設定密碼，但不適合替任意既有 PDF 加密或解密。
- 正式候選方案為 `@libpdf/core`、`@cantoo/pdf-lib`，或由官方 qpdf 原始碼自行建置並稽核的 WebAssembly 版本。
- 加密與解密必須先通過 M0 PoC；PoC 未通過前標示為實驗功能，不宣稱正式相容所有 PDF。

#### 1.2 圖片格式

~~**圖片輸入／輸出支援 PNG、JPG、WebP、BMP。**~~  
**[修改記號 2026-07-29]**：正式範圍移除 BMP，只支援：

- PNG
- JPG／JPEG
- WebP

因此不再需要 BMP Decoder、BMP Encoder 或 BMP 相容性測試。圖片合併轉 PDF、圖片格式轉換與圖片壓縮均採相同格式範圍。

#### 1.3 PDF 文字輸出

~~**PDF.js 可以直接、完整且精準地將所有 PDF 轉成 Markdown。**~~  
**[修改記號 2026-07-29]**：保留「PDF 文字擷取」功能，輸出格式建議同時提供：

- `.txt`：依閱讀順序整理的純文字，作為較保守的輸出。
- `.md`：根據字級、位置、行距及項目符號推測標題、段落和清單的 Markdown。

文字型 PDF 優先使用 PDF.js `getTextContent()`，不必執行 OCR。掃描型 PDF 沒有文字層時，才將頁面渲染為 Canvas 圖片並交給 OCR。表格、多欄、直排及複雜版面只能啟發式還原，不能保證與原文件語意結構完全一致。

### 2. Canvas 與 OCR 的責任分界

HTML5 `<canvas>` 本身不具備 OCR 能力。它在 OCR 流程中只負責：

- 接收 PDF.js 渲染後的頁面像素。
- 圖片縮放、旋轉、裁切。
- 灰階、對比、二值化等前處理。
- 將處理後的圖片交給 OCR 引擎。

實際文字辨識由 Tesseract.js 完成。Tesseract.js 是在瀏覽器中執行的 WebAssembly OCR 引擎，不直接讀取 PDF，因此必須先由 PDF.js 將 PDF 頁面渲染成圖片。

建議處理流程：

```text
載入 PDF
  ↓
PDF.js 檢查文字層
  ├─ 有文字層 → getTextContent() → TXT／Markdown
  └─ 無文字層 → PDF.js 渲染 Canvas
                       ↓
                 圖片前處理
                       ↓
                Tesseract.js OCR
                       ↓
                  TXT／Markdown
```

OCR 第一階段建議提供：

- `chi_tra.traineddata.gz`：繁體中文。
- `eng.traineddata.gz`：英文。
- `chi_tra_vert.traineddata.gz`：直排繁體中文，可列為選配，避免增加預設下載量。

### 3. Worker、WASM 與語言模型定義

#### 3.1 Web Worker

Web Worker 是瀏覽器背景工作執行緒，避免大型 PDF、OCR、ZIP 或圖片運算阻塞主畫面。

- `pdf.worker.mjs`：PDF.js 解析與渲染。
- Tesseract Worker：管理 OCR 工作。
- 自建 Worker：可處理圖片壓縮、ZIP、頁面批次作業及加密。

#### 3.2 Service Worker

Service Worker 與 Web Worker 用途不同。Service Worker 負責快取應用程式資產，使 GitHub Pages 首次載入後可以斷網使用。它必須透過 HTTP／HTTPS 安全來源註冊，不能作為直接雙擊 `file://` 單檔 HTML 的可靠離線方案。

#### 3.3 WebAssembly（WASM）

WASM 是在瀏覽器本機執行的高效能二進位程式，不代表後端或雲端服務。

- Tesseract OCR Core 使用 WASM 執行文字辨識。
- PDF 加密／解密候選引擎可能使用 WASM 執行 AES 及 PDF 結構重寫。

#### 3.4 OCR 語言模型

此處「語言模型」是 Tesseract 的字形辨識資料，不是大型語言模型或雲端 AI。所有模型可與網站一起部署並離線載入。

### 4. 單一 HTML 適合度

此處「單一 HTML」是指只有一個實體 `.html`，使用者下載後直接開啟；不是只有一個操作頁面的 SPA。

| 功能 | 單一 HTML 適合度 | 原因 |
| :--- | :---: | :--- |
| 圖片 PNG／JPG／WebP 格式轉換 | 高 | Canvas 原生處理 |
| 圖片壓縮與縮放 | 高 | Canvas 原生處理 |
| 圖片合併轉 PDF | 高 | 可內嵌 jsPDF |
| PDF 合併 | 高 | 可內嵌 pdf-lib |
| PDF 拆分 | 高 | 可內嵌 pdf-lib 與 JSZip |
| Metadata 清除／修改 | 高 | 可與合併／拆分共用 pdf-lib |
| Markdown 轉 PDF | 中 | 瀏覽器列印適合單檔；jsPDF 一鍵輸出需處理繁中字型與分頁 |
| PDF 轉 JPG／PNG | 中 | 需要 PDF.js 與 Worker；強制內嵌會增加體積及相容性成本 |
| PDF 文字層擷取 | 中 | 可與 PDF 轉圖片共用 PDF.js |
| 掃描 PDF OCR | 低 | 需要 Worker、WASM 與大型語言模型 |
| PDF 加密／解密 | 低 | 需要專用引擎或 WASM，且必須完整相容性測試 |

### 5. 建議工具分組

#### A. `image-tools.html`：適合單一 HTML

- PNG／JPG／WebP 格式轉換。
- 圖片壓縮與縮放。
- 多張圖片排序並合併成 PDF。

共用流程：

```text
選取圖片
  → 格式與尺寸調整
  → 壓縮
  → 排序
  → 合併 PDF 或下載圖片
```

#### B. `pdf-page-tools.html`：適合單一 HTML

- PDF 合併。
- PDF 拆分。
- Metadata 讀取、修改與清除。

共用 pdf-lib、頁碼範圍解析、檔案排序、預覽及下載流程。

#### C. `markdown-to-pdf.html`：可獨立為單一 HTML

- Markdown 編輯。
- 即時 HTML 預覽。
- 瀏覽器列印／另存 PDF。
- 視繁中字型與分頁驗證結果，再提供 jsPDF 一鍵下載模式。

#### D. PDF 解析與 OCR：搭配本機靜態資產

- PDF 轉 JPG／PNG。
- PDF 文字層擷取。
- 無文字層時啟動 OCR。
- TXT／Markdown 輸出。

此組應使用 `index.html + PDF.js Worker + Tesseract Worker + WASM + OCR 語言模型`，不強求單一實體 HTML。

#### E. PDF 資安工具：搭配專用引擎

- PDF 設定密碼與 AES 加密。
- 使用正確密碼解密並輸出無密碼版本。
- Metadata 清除可作為加密前處理。

建議順序：

```text
PDF 合併／拆分
  → Metadata 清除
  → PDF 設定密碼
  → 下載
```

加密應放在最後一步；若加密後還要修改 PDF，通常必須再次提供密碼並解密。

### 6. 最終交付型態建議

本專案可同時提供兩種發行方式：

1. **單檔迷你工具**
   - `image-tools.html`
   - `pdf-page-tools.html`
   - `markdown-to-pdf.html`

2. **完整 GitHub Pages PWA**
   - 單一操作入口 `index.html`。
   - 搭配 PDF.js Worker、OCR Worker、WASM、語言模型、字型與 Service Worker。
   - 所有資產由 GitHub Pages 靜態託管，不使用後端，不上傳使用者文件。
   - 首次載入並快取後支援斷網使用。

建議靜態資產結構：

```text
index.html
assets/
  app.js
workers/
  pdf.worker.mjs
  tesseract.worker.js
wasm/
  tesseract-core.wasm
  pdf-crypto.wasm
tessdata/
  chi_tra.traineddata.gz
  eng.traineddata.gz
sw.js
```

---
*（本階段確認移除 BMP，保留 TXT／Markdown 文字輸出，並採「單檔迷你工具 + 完整靜態 PWA」雙軌交付方向。）*

---

## 📌 階段九：三合一單一 HTML 工具箱實作決策

- **時間**：2026-07-29
- **短名稱**：`unified-document-tools`
- **需求類型**：新功能
- **SDD**：`sdd/unified-document-tools/proposal.md`、`sdd/unified-document-tools/tasks.md`

### 1. 決策

將先前規劃的三個單檔迷你工具合併成一個實體檔案：

```text
document-tools.html
```

頁面提供三個彼此隔離但共用一致操作介面的工作區：

1. 圖片工具：PNG／JPG／WebP 格式轉換、縮放、壓縮、批次 ZIP、圖片排序轉 PDF。
2. PDF 頁面工具：未加密 PDF 合併、拆分、基本 Metadata 讀取／修改／清除。
3. Markdown 工具：載入、編輯、儲存、安全預覽、匯出 HTML、瀏覽器列印／另存 PDF。

### 2. 跨工具流程

圖片工具產生的 PDF 可直接傳給 Metadata 工作區，不需要先下載再重新載入。PDF 合併或拆分結果亦可在下載前修改 Metadata。

### 3. 單檔原則

- 最終 HTML 內嵌 CSS、JavaScript 與固定版本套件。
- 不使用 CDN、遠端 API、後端、遙測或廣告。
- 支援直接雙擊及 GitHub Pages。
- 第一版不加入 OCR、PDF.js、Tesseract、WASM、語言模型、PDF 加密／解密、Service Worker 或 PWA。

### 4. 開發紀律

本功能依「提案 → 實作 → 歸檔」執行。實作階段由 `tasks.md` 第一條開始，一次完成並驗證一條；完成後才勾選並進入下一條。所有文件與程式修改必須留下紀錄，`discuss.md` 維持 append-only。

---
*（本階段開始依已確認 SDD 實作，後續結果只在檔案末端追加。）*

---

## 📌 階段十：單一離線 HTML 最終內嵌與驗證

- **時間**：2026-07-29
- **對應任務**：`unified-document-tools` 第 9 條

### 1. 最終建置

- 新增 `scripts/embed-dependencies.mjs` 與 `npm run build:single`，在寫入前核對套件實際版本。
- 將 JSZip 3.10.1、jsPDF 4.2.1、pdf-lib 1.17.1、marked 16.4.1、DOMPurify 3.4.12 直接內嵌於 `document-tools.html`。
- 建置會移除 `sourceMappingURL`、安全轉義 literal `</script>`、辨識已內嵌狀態並重新整理固定版本內容；相鄰套件標籤間也會正規化，避免舊版字串替換留下殘片。
- 最終 `document-tools.html` 約 1.22 MB，不含 `script src`、外部 stylesheet、CSS `url()` 或其他執行時相對資產，因此直接 `file://` 開啟及放在 GitHub Pages repository 子路徑都不依賴同目錄其他檔案。

### 2. 離線與 Markdown 安全決策

- 主文件加入 `default-src 'none'`、`connect-src 'none'` 等 CSP；圖片工作區只允許本機產生的 `blob:`／`data:` 圖片。
- Markdown 預覽與匯出共用同一份 DOMPurify 結果，只允許文字排版、表格與連結所需的最小標籤／屬性。
- `img`、`video`、`source`、`style`、`iframe`、`object`、`embed`、`src`、`srcset` 及事件屬性不會進入預覽或匯出，避免使用者貼入內容後自動請求遠端資源；一般安全連結仍保留，只有使用者主動點擊才會導覽。
- 內嵌 jsPDF 發行檔包含未被本工具呼叫的選用載入工具程式碼，但應用程式本身沒有呼叫 `fetch`、XHR、WebSocket、EventSource 或 `importScripts`，而 CSP 亦禁止連線。

### 3. 記憶體與錯誤清理

- 暫存下載 Object URL 依工作區追蹤，計時自動釋放；清除工作區及離開頁面時也會立即釋放。
- Canvas 圖片轉換改以 `finally` 縮回尺寸，失敗時也不保留大型像素緩衝區。
- 圖片內容、順序或 PDF 版面設定變動時，舊的圖片 PDF 暫存會失效，避免把過期結果帶到 Metadata。

### 4. 驗證結果與限制

- 五個內嵌套件內容逐一與固定版本本機檔比對，僅套用預定的 source map 移除及 `</script>` 轉義，內容完全一致。
- 六個 inline script 均通過 JavaScript 語法解析；61 個 HTML `id` 全部唯一。
- JSZip 建立／重載、jsPDF 產生兩頁 PDF、pdf-lib 重載／拆頁、marked 解析及 DOMPurify 清理 smoke tests 均通過。
- 使用既有 `/tmp/pdftools-sanitizer-test` 的 jsdom 完成整份 HTML 啟動與惡意 Markdown 測試：五套件全數載入、外部請求 0、執行錯誤 0。
- 靜態離線稽核確認外部資源元素 0、應用程式網路 API 呼叫 0、CSS 外部 URL 0、source map 指向 0，且 CSP 明確禁止連線。
- 本次環境沒有可用的互動式瀏覽器，因此 Chrome、Edge、Firefox、Safari 的實際點擊、檔案選取、下載及 Network 面板檢查尚未執行；目前結論為標準 Web API、jsdom 啟動與靜態 GitHub Pages 子路徑相容性檢查通過，仍需使用者在目標瀏覽器進行最終人工驗收。

---
*（本階段完成第 9 條的單一 HTML 內嵌、離線安全及可執行性檢查；未進行歸檔。）*

---

## 📌 階段十一：PDF 頁面工具精簡決策

- **時間**：2026-07-29
- **短名稱**：`simplify-pdf-tools`
- **需求類型**：重構
- **SDD**：`sdd/simplify-pdf-tools/proposal.md`、`sdd/simplify-pdf-tools/tasks.md`

### 1. 合併行為

- PDF 合併至少需要兩個來源檔案。
- 尚未加入或只有一個 PDF 時，合併按鈕維持停用。
- 只有一個 PDF 時明確提示「至少需要加入 2 個 PDF」，避免產生內容沒有變化的輸出檔。

### 2. 拆分頁碼驗證

- 頁碼輸入會依目前所選 PDF 的實際總頁數即時驗證。
- 空白、格式錯誤、反向範圍或超出總頁數時，畫面立即顯示原因並停用輸出。
- 有效範圍仍保留選頁合成、每頁分檔及多範圍 ZIP。

### 3. Metadata 移除

- 依實際使用需求，移除 PDF 工作區的 Metadata 表單、讀取、修改、清除及下載。
- 同步移除圖片工具的「編輯 Metadata」按鈕、圖片 PDF 暫存與跨工作區交接。
- pdf-lib 仍保留，繼續負責 PDF 合併與拆分。
- 先前 Metadata 的設計、實作與驗證紀錄不改寫；本節作為功能移除的後續決策依據。

---
*（本階段精簡目前操作介面，保留歷史紀錄並以新的 SDD 追蹤變更。）*

---

## 📌 階段十二：`simplify-pdf-tools` 歸檔

- **時間**：2026-07-29
- **歸檔位置**：`sdd/archive/2026-07-29-simplify-pdf-tools/`
- **歸檔內容**：`proposal.md`、`tasks.md`

### 歸檔確認

- 六條實作任務均已完成並標記為 `[x]`。
- PDF 合併的兩檔門檻、拆分頁碼即時驗證及 Metadata 移除已完成驗收。
- 最終單一離線 HTML 已完成回歸檢查。
- 原始提案、任務與歷史討論均保留，可由歸檔路徑回溯。

---
*（`simplify-pdf-tools` 已完成「提案 → 實作 → 歸檔」流程。）*
