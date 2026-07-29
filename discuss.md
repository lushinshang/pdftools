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

---

## 📌 階段十三：圖片自動壓縮至 1 MB 以下

- **時間**：2026-07-29
- **短名稱**：`compress-images-under-1mb`
- **需求類型**：新功能
- **SDD**：`sdd/compress-images-under-1mb/proposal.md`、`sdd/compress-images-under-1mb/tasks.md`

### 1. 實作前備份

- 依使用者要求建立 `backup/2026-07-29-before-new-features/`。
- 備份包含 `document-tools.html`、`readme.md`、`discuss.md`、套件與鎖定檔、建置腳本及完整 SDD；排除可由套件鎖定檔重建的 `node_modules`。
- HTML、README、討論紀錄、`package.json` 與 `package-lock.json` 的 SHA-256 已逐一與備份版本比對一致。

### 2. 目標壓縮決策

- 介面顯示「1 MB」，實際上限固定為 1 MiB（1,048,576 bytes）。
- 原檔已達標時直接保留原 Blob、格式與解析度，避免沒有必要的重新編碼及降質。
- 原檔超標時，先在原始解析度嘗試目前選擇的 PNG／JPG／WebP 與逐級品質；所有原尺寸候選均失敗後，才依實際 Blob 大小估算比例並等比例縮圖。
- 透明圖片輸出 JPG 時使用既有背景色設定；每次編碼都核對 Blob MIME，不能只依副檔名判斷。
- 目標壓縮結果與原有一般轉換結果分開保存，不覆蓋原本的格式轉換、ZIP 或圖片轉 PDF 流程。

### 3. 操作與結果

- 圖片工作區新增「全部壓縮至 1 MB 以下」及「下載達標結果 ZIP」。
- 每張圖片新增「壓縮 1 MB 並下載／下載 1 MB 結果」。
- 每項結果顯示達標狀態、實際格式、輸出尺寸、輸出大小，以及原檔保留、維持原始尺寸或已等比例縮小。
- 批次中部分圖片失敗時繼續處理其他圖片；ZIP 只包含達標項目，失敗原因保留在對應圖片項目中。
- 損壞圖片的錯誤不再被批次載入完成訊息覆蓋。

### 4. 驗證結果

- 本機 Chrome 實測 PNG、JPG、WebP、透明 PNG、已達標原檔、超標原檔、原尺寸壓縮及必要縮圖。
- 透明 PNG 轉 JPG 後取樣像素符合使用者設定的 `#12ab34` 背景色。
- 強制原尺寸候選超標的 2600 × 2600 測試圖會縮至 2340 × 2340，輸出 1,006,653 bytes。
- 單張下載與 ZIP 內容均逐檔確認不超過 1,048,576 bytes。
- 批次一張成功、一張編碼失敗時，成功結果仍可使用，失敗項目顯示明確原因。
- 損壞圖片、清除工作區、頁面啟動及下載流程通過；頁面執行錯誤 0、外部 HTTP／HTTPS 請求 0。
- `npm audit --offline --omit=dev` 回報 0 個漏洞。
- 重新建置後 `document-tools.html` 為 1,221,134 bytes，SHA-256：`ecfb7bd5f0b0d2ef54f1308ba1fd1e530a05baed9db5aee647973ae9465afa3f`。

---
*（`compress-images-under-1mb` 已完成實作，等待使用者驗收；尚未歸檔。）*

---

## 📌 階段十四：`compress-images-under-1mb` 歸檔

- **時間**：2026-07-29
- **歸檔位置**：`sdd/archive/2026-07-29-compress-images-under-1mb/`
- **歸檔內容**：`proposal.md`、`tasks.md`

### 歸檔確認

- 七條實作任務均已完成並標記為 `[x]`。
- 圖片 1 MiB 自動壓縮、原尺寸優先、必要縮圖、透明背景色、單張下載、達標 ZIP 與逐項錯誤提示已完成驗收。
- 單一離線 HTML、本機 Chrome 情境測試、離線請求檢查及文件紀錄均已完成。
- 原始提案、任務、實作前備份及歷史討論均保留，可由歸檔路徑回溯。

---
*（`compress-images-under-1mb` 已完成「提案 → 實作 → 歸檔」流程。）*

---

## 📌 階段十五：PDF 轉 JPG／PNG

- **時間**：2026-07-29
- **短名稱**：`pdf-to-images`
- **需求類型**：新功能
- **SDD**：`sdd/pdf-to-images/proposal.md`、`sdd/pdf-to-images/tasks.md`

### 1. 功能與介面

- 在既有「PDF 頁面工具」新增「PDF 轉圖片」，直接沿用已載入的未加密 PDF，不要求重複上傳。
- 可選來源、頁碼、JPG／PNG、1×、1.5×、2×、3×倍率與 JPG 品質；頁碼留白代表全部。
- 頁碼驗證沿用拆分規則，格式錯誤、反向範圍或超過總頁數時立即說明原因並停用轉換。
- 單頁直接下載圖片；多頁按輸出順序加入 3 位序號，並以補零來源頁碼打包 ZIP。

### 2. 單一 HTML 與 Worker

- 固定使用 `pdfjs-dist` 6.1.200；建置期固定使用 `esbuild` 0.25.12。
- PDF.js 主程式建置為頁內 IIFE；Worker 建置為 classic Worker 後以 Base64 內嵌，執行時只建立本機 Blob Worker。
- classic Worker 是為了避免直接雙擊 `file://` 時 module Worker 被 PDF.js 降級為假 Worker。
- CSP 只將 `worker-src` 從 `'none'` 調整為 `blob:`；`connect-src` 仍為 `'none'`，沒有加入外部資源或網路權限。
- 建置腳本改用明確的第三方依賴區邊界重建內嵌內容，連續建置可得到相同雜湊。

### 3. 渲染、輸出與清理

- PDF.js 取得的 viewport 會套用頁面旋轉；JPG 在渲染前鋪白底，PNG 保留透明能力，輸出後核對實際 MIME。
- 來源位元組會先複製再交給 Worker，避免資料傳輸後破壞原有合併與拆分。
- 頁面依序渲染，狀態列顯示目前輸出頁、來源頁與 ZIP 百分比。
- 完成、失敗、取消、清除工作區或離開頁面時，清理 Canvas、page、LoadingTask、Worker、Worker Blob URL 與下載暫存網址。

### 4. 驗證結果

- Chrome `file://` 實測單頁 PNG、3 頁 JPG ZIP、JPG 白底、90° 旋轉、全頁、選頁、頁碼超界與反向範圍。
- 損壞 PDF 與密碼加密 PDF 均顯示明確原因，且不移除原本已載入的有效 PDF。
- 24 頁、640×900 PDF 完成逐頁轉換，ZIP 共 24 項，首頁至末頁檔名與順序正確。
- 24 頁、3× 轉換途中清除工作區後，控制項重設，活動 Worker 與 Blob URL 最終均為 0。
- 同一來源完成轉圖後，既有 PDF 合併仍依序得到 3 頁；拆分 `2,1` 維持指定頁序；只剩一個 PDF 時合併按鈕維持停用。
- 測試期間頁面錯誤與外部 HTTP／HTTPS 請求均為 0。

---
*（`pdf-to-images` 已完成實作，等待使用者驗收；尚未歸檔。）*

### 最終建置補充

- 最終 `document-tools.html` 為 3,260,078 bytes。
- SHA-256：`3121f8f6dc211d29db1855639acc8f06d4ecbb7fc584974b6cab648d6b6745c4`。
- 連續兩次 `npm run build:single` 產物完全一致；production dependency 離線稽核為 0 個已知漏洞。
- PDF 全套與既有圖片 1 MiB 全套 Chrome 測試均再次通過，兩者的外部 HTTP／HTTPS 請求皆為 0。

---

## 📌 階段十六：`pdf-to-images` 歸檔

- **時間**：2026-07-29
- **歸檔位置**：`sdd/archive/2026-07-29-pdf-to-images/`
- **歸檔內容**：`proposal.md`、`tasks.md`

### 歸檔確認

- 七條實作任務均已完成並標記為 `[x]`。
- PDF 轉 JPG／PNG、選頁、倍率、JPG 品質、單頁下載、多頁 ZIP、進度與資源清理已完成驗收。
- PDF 合併、拆分與圖片 1 MiB 功能回歸均通過；離線 Worker 與外部請求檢查已完成。
- 原始提案、任務、實作紀錄、測試與歷史討論均保留，可由歸檔路徑回溯。

---
*（`pdf-to-images` 已完成「提案 → 實作 → 歸檔」流程。）*

---

## 📌 階段十七：PDF 圖片化壓縮

- **時間**：2026-07-29
- **短名稱**：`compress-pdf`
- **需求類型**：新功能
- **SDD**：`sdd/compress-pdf/proposal.md`、`sdd/compress-pdf/tasks.md`

### 1. 最終功能決策

- 採用已確認的「圖片化有損壓縮」：PDF.js 逐頁渲染成白底 JPG，再由 jsPDF 依來源頁面尺寸、方向及順序重建 PDF。
- 只提供清晰、平衡、較小三種固定預設，不加入進階倍率、品質、無損最佳化、QPDF WASM 或 Ghostscript WASM。
- 壓縮不保證一定變小，主要適合掃描型或以圖片為主的 PDF；已充分壓縮的向量或文字 PDF 可能反而變大。

### 2. 強制提醒與結果

- 壓縮按鈕之前常駐顯示圖片化警告，明列文字可能無法選取或搜尋，以及連結、表單、註解、附件、書籤、數位簽章與無障礙結構不保留。
- 使用者必須勾選「我了解輸出會圖片化，並已保留原始 PDF」才能執行；更換來源、清除工作區或重新載入會重設確認。
- 完成後顯示來源大小、輸出大小、比例、頁數及「此檔案為圖片化 PDF」。
- 只有輸出小於來源時使用完成樣式；相等或較大時以中性橘色明列「輸出未縮小」，但仍允許使用者自行下載新檔。

### 3. 處理與清理

- 壓縮與 PDF 轉圖片共用 PDF.js 文件載入、Worker、逐頁渲染及取消機制，同時間只執行一項 PDF 重型操作。
- 每頁加入 PDF 後立即釋放 JPG Blob、位元組參照及 Canvas；完成、錯誤或取消後銷毀 PDF.js 文件、Worker 與 Worker Blob URL。
- 下載檔名加入 `-image-compressed.pdf`，不會修改或覆寫來源。
- 記憶體不足、畫布超限、損壞、加密及零頁 PDF 顯示明確錯誤，且不提供不完整下載。

### 4. 驗證結果

- 高雜訊掃描 PDF 在清晰／平衡／較小預設下的受控輸出分別為 635,185、219,856、56,165 bytes，三者均小於來源。
- 文字型 PDF 輸出已無可擷取文字；三頁直式、橫式、正方形混合文件的頁序與尺寸保持一致。
- 十二頁文件完成首末頁進度及頁數驗證；模擬記憶體不足後，結果隱藏、下載停用且 Worker 已釋放。
- 損壞、加密及零頁 PDF 均在載入階段拒絕；小型向量 PDF 的較大輸出會明列「輸出未縮小」。
- PDF 轉圖片、合併、拆分與圖片 1 MiB 自動壓縮回歸測試均通過；頁面錯誤與外部 HTTP／HTTPS 請求皆為 0。
- 連續兩次建置結果一致：`document-tools.html` 3,276,670 bytes，SHA-256 `31f6cdcee7cf446813dd5966fbc6829ab819a7a56e549b183a33d938f6ac8959`。
- `npm audit --offline --omit=dev` 回報 0 個已知漏洞。

---
*（`compress-pdf` 已完成實作，等待使用者驗收；尚未歸檔。）*

---

## 📌 階段十八：`compress-pdf` 歸檔

- **時間**：2026-07-29
- **歸檔位置**：`sdd/archive/2026-07-29-compress-pdf/`
- **歸檔內容**：`proposal.md`、`tasks.md`

### 歸檔確認

- 七條實作任務均已完成並標記為 `[x]`。
- PDF 圖片化壓縮、三種預設、強制提醒、結果摘要、未縮小提示、下載及錯誤處理已完成驗收。
- PDF 轉圖片、合併、拆分與圖片 1 MiB 功能回歸，以及單一離線 HTML 檢查均已完成。
- 原始提案、任務、實作紀錄、測試與歷史討論均保留，可由歸檔路徑回溯。

---
*（`compress-pdf` 已完成「提案 → 實作 → 歸檔」流程。）*

---

## 📌 階段十九：歸檔後文件同步

- **時間**：2026-07-29
- **更新檔案**：`readme.md`、`discuss.md`

### 同步內容

- README 的「第一版功能」改為「目前功能」，避免把後續新增的圖片 1 MiB 壓縮、PDF 轉圖片及 PDF 圖片化壓縮誤標為原始第一版。
- 補充目前專案狀態：可交付物仍是單一離線 `document-tools.html`，四個後續 SDD 均已完成並歸檔。
- `unified-document-tools` 九條基礎任務均已完成，繼續保留於原路徑作為現行工具箱基準。
- 目前沒有實作中或等待驗收的新功能 SDD。
- OCR、PDF 文字擷取、PDF 頁面縮圖、PDF 加密／解密、Service Worker 與 PWA 僅列為未納入目前核准範圍，不視為已排程需求；後續若要開發仍須重新提案。
- 本次只同步文件狀態，沒有修改 `document-tools.html` 或任何功能行為。

---
*（README 與討論紀錄已同步至 `compress-pdf` 歸檔後狀態。）*

---

## 📌 階段二十：PRD／SRS／SDD 互相追溯文件

- **時間**：2026-07-29
- **短名稱**：`create-linked-spec-docs`
- **需求類型**：新功能
- **SDD**：`sdd/create-linked-spec-docs/proposal.md`、`sdd/create-linked-spec-docs/tasks.md`
- **輸出**：`specs/prd.html`、`specs/srs.html`、`specs/sdd.html`

### 1. 來源判定與範圍

- 文件內容依「README 目前狀態 → 較晚的 discuss 決策 → SDD 演進紀錄 → 程式與 QA 證據」判定；若歷史描述衝突，以較晚且有實作證據的現況為準。
- 建立 23 條現行功能追溯，涵蓋共通、圖片、PDF、Markdown 與非功能需求。
- 另列 7 條歷史／非範圍狀態：Metadata 已移除；OCR、PDF 文字擷取、頁面縮圖、加密／解密與 Service Worker／PWA 未核准或未排程；BMP 已取消。
- 本次只建立規格文件、產生器與 QA，沒有修改 `document-tools.html` 的功能或交付內容。

### 2. 三份文件與追溯設計

- PRD 說明產品願景、角色、使用情境、範圍、限制及產品驗收。
- SRS 把每條產品需求展開為可測的前置、必要行為、輸出、錯誤邊界與驗收。
- SDD 說明架構、元件、資料模型、資料流、依賴、Worker／Canvas／Blob 清理、安全、建置與測試設計。
- 三份文件使用固定的 `PRD → SRS → SDD → TEST` ID、雙向相對連結及穩定 anchor；可由 PDF 圖片化壓縮的 PRD 一路前往 SRS、SDD，再反向返回。
- 三份文件皆為 standalone HTML，內嵌樣式與禁止外部連線的 CSP，不依賴 CDN、網站根目錄或本機絕對路徑。

### 3. 多 subagent 分工

- PRD subagent 分析產品範圍、角色、需求層級與追溯完整性。
- SRS subagent分析可測行為、錯誤邊界與資訊損失描述，並審查需求一致性。
- SDD subagent分析技術架構、元件、資源生命週期與依賴，並完成 SDD 產生邏輯。
- 主代理整合共同術語、來源優先順序、固定 ID、三文件視覺、跨文件連結、產生器及完整 QA。

### 4. 驗證結果

- 23 條主追溯均具有 PRD、SRS、相關 SDD 及 TEST 對應；必要的 30 個 SDD 設計 anchor 全部存在，沒有孤立需求或孤立設計。
- 三份文件的重複 ID、失效頁內錨點、失效跨文件連結、外部資源、本機絕對路徑顯示、外部 HTTP／HTTPS 請求及頁面錯誤均為 0。
- Chrome 以原始 `file://` 路徑及多層 GitHub Pages 模擬子路徑完成 PRD ↔ SRS ↔ SDD 實際點擊導覽。
- PRD、SRS、SDD 各完成 `1440×1000` 桌面及 `390×844` 手機首屏與代表內容截圖，共 12 張；正文沒有非預期水平溢位。
- QA 截圖保存在 `qa/spec-docs/`；重建指令為 `node scripts/build-spec-docs.mjs`，驗證指令為 `node qa/spec-docs.browser.mjs`。

---
*（`create-linked-spec-docs` 已完成實作，等待使用者驗收；尚未歸檔。）*

---

## 📌 階段二十一：`create-linked-spec-docs` 歸檔

- **時間**：2026-07-29
- **歸檔位置**：`sdd/archive/2026-07-29-create-linked-spec-docs/`
- **歸檔內容**：`proposal.md`、`tasks.md`、`requirements-map.md`

### 歸檔確認

- 八條實作任務均已完成並標記為 `[x]`。
- PRD、SRS、SDD 三份 standalone HTML、23 條主追溯、7 條歷史／非範圍狀態、雙向連結及離線導覽已完成驗收。
- 桌面／手機視覺檢查、`file://`、GitHub Pages 多層子路徑、外部請求及斷鏈檢查均已完成。
- 原始提案、任務、需求對照、實作紀錄、測試與歷史討論均保留，可由歸檔路徑回溯。
- README 的目前狀態與規格連結已同步改為歸檔位置；`document-tools.html` 未修改。

---
*（`create-linked-spec-docs` 已完成「提案 → 實作 → 歸檔」流程。）*

---

## 📌 階段二十二：AI 專屬軟體測試計畫書（STP）

- **時間**：2026-07-29
- **短名稱**：`create-software-test-plan`
- **需求類型**：新功能
- **SDD**：`sdd/create-software-test-plan/proposal.md`、`sdd/create-software-test-plan/tasks.md`
- **輸出**：`specs/stp.html`

### 1. 產品事實與適用性

- 依 PRD、SRS、SDD、共同追溯基準與既有 QA 判定：現行 `Document Tools` 是純前端、單一離線 HTML，沒有 LLM、RAG、模型 API、模型參數、後端或第三方模型備援。
- STP 分成兩層：圖片／PDF／Markdown／離線／安全／隱私／效能／相容性是目前可執行測試；Prompt Injection、RAG、幻覺、TTFT、Rate Limiting 與 Failover 是導入 AI component 後才啟用的條件式 N/A。
- 不因產品由 AI Vibe Coding 產生就把不存在的 AI 元件或測試成果寫成現況。
- `document-tools.html`、PRD、SRS 與 SDD 均未修改。

### 2. 標準基準

- 測試流程與文件採 ISO/IEC/IEEE 29119-2:2021、29119-3:2021 的精神。
- AI 測試正式文件名稱校正為 `ISO/IEC TR 29119-11:2020`；Part 11 不含 IEEE，且現行產品不符合至少一個 AI component 的適用前提。
- AI 風險採 NIST AI RMF 1.0 與 NIST AI 600-1；AI RMF 1.0 在 2026-07-29 官方狀態為正在修訂。
- 應用與 AI 資安採 OWASP Top 10:2025、OWASP Top 10 for LLM Applications 2025、OWASP ASVS 5.0.0、MITRE ATT&CK v19 系列與 MITRE ATLAS living knowledge base。
- Ragas 與 TruLens／TruEra 只作為 RAG 評估概念，使用 context relevance、groundedness／faithfulness、answer relevance，不誤稱國際標準。

### 3. 測試設計與門檻

- 23 條現行 PRD／SRS 全部連到主要 SDD、穩定 STP 策略與既有 TEST ID。
- 建立環境、測試資料、功能、錯誤復原、OWASP／ASVS／ATT&CK 安全、隱私、資源生命週期、相容性與建置重現策略。
- AI 條件式設計涵蓋模型／Prompt／資料／索引版本、Temperature、Top-P、Seed、重複抽樣、Golden Dataset、雙人標註、RAG Triad、幻覺／拒答／不確定性／一致性、Prompt Injection、Canary、內容安全、TTFT、429、Retry-After、Circuit Breaker 與 Failover。
- 統計門檻同時記錄母體、樣本、重複次數、分子／分母與 95% CI；關鍵集正確度點估計要求至少 95%，有害輸出與資料洩漏採固定關鍵集零容忍，對抗防禦在固定 300-case 集要求觀察值 100%。
- 300 次零事件仍明列約 1% 的 95% 上限，不把測試集 0%／100% 外推為所有未知輸入的絕對保證。
- 完成 6 個案例：Direct／Indirect Prompt Injection、敏感資料／跨租戶洩漏、模型 API 中斷／備援，以及現行 Markdown 惡意內容、PDF 頁碼超界、離線零上傳。

### 4. 驗證結果

- 新增 `qa/stp.browser.mjs` 與 `qa/stp_browser.py`。
- HTML parser 通過；23 條追溯、10 個官方參考連結、47 個 ID 與 6 個案例均存在，重複 ID、失效本機／跨文件連結與外部執行資源為 0。
- Chrome 在原始 `file://` 與多層 GitHub Pages 模擬子路徑完成 STP 內部、PRD、SRS、SDD 導覽；外部 HTTP／HTTPS 請求、頁面錯誤及 resource entries 均為 0。
- 1440×1000 桌面與 390×844 手機各完成首屏、AI 安全策略、Prompt Injection 案例截圖，共 6 張，保存在 `qa/stp/`。
- 桌面與手機沒有全頁水平溢位；長表格只在各自容器內捲動。

---
*（`create-software-test-plan` 已完成實作，等待使用者驗收；尚未歸檔。）*

---

## 📌 階段二十三：`create-software-test-plan` 歸檔

- **時間**：2026-07-29
- **歸檔位置**：`sdd/archive/2026-07-29-create-software-test-plan/`
- **歸檔內容**：`proposal.md`、`tasks.md`、`test-basis.md`、`standards-baseline.md`

### 歸檔確認

- 八條實作任務均已完成並標記為 `[x]`。
- STP 的現行產品測試、AI 條件式策略、23 條追溯、統計式放行門檻與 6 個核心案例已完成驗收。
- ISO／NIST／OWASP／MITRE 標準基準、產品適用性、風險清冊、測試環境及證據邊界均已保留。
- 原始與 GitHub Pages 模擬子路徑導覽、桌面／手機版面、外部請求及連結檢查均已完成。
- README 規格路徑與 STP 文件狀態已同步為歸檔完成；`document-tools.html`、PRD、SRS、SDD 未修改。
- 原始提案、任務、測試基準、標準基準、QA 腳本、截圖與討論紀錄均可回溯。

---
*（`create-software-test-plan` 已完成「提案 → 實作 → 歸檔」流程。）*

---

## 📌 階段二十四：SSDLC 下 STP 與 STD 的文件定位

- **時間**：2026-07-29
- **更新範圍**：`README.md`、`discuss.md`
- **性質**：討論結論與文件同步；沒有啟動新的功能或文件實作

### 1. STP 的責任

- STP（Software Test Plan）是測試治理文件，回答為什麼測、測什麼、採用哪些風險與方法、使用什麼環境、由誰負責，以及達到哪些門檻才可放行。
- 現有 `specs/stp.html` 已包含範圍、環境、策略、風險、統計門檻、Entry／Suspension／Resumption／Exit Criteria、23 條追溯與 6 個案例。
- STP 不以列出所有詳細操作步驟為主要責任，也不能單獨取代完整的測試案例庫。

### 2. STD 的專案定義

- `STD` 不是所有團隊都採用相同全名；本專案若建立，統一定義為 **Software Test Design & Case Specification（軟體測試設計與案例規格書）**。
- STD 回答每項測試實際如何執行，至少包含 Test Case ID、需求／風險／標準追溯、前置條件、環境、資料版本、步驟、Test Oracle、預期結果、清理、證據、Pass／Fail 與自動化狀態。
- 安全案例另需記錄攻擊面、威脅情境、防禦控制、零容忍事件及失敗嚴重度。

### 3. SSDLC 決策

- 為了正式測試、可重跑、交接與未來稽核，完成 STP 後仍建議建立精簡的 STD。
- 不需要重新發明全部內容：SRS 的可測需求、STP 的 23 條追溯與 6 個案例、現有 QA 腳本、測試資料與證據規則都可重用。
- 優先順序為 P0／P1 安全與隱私案例，其次是每條現行需求的正常、邊界與錯誤流程。
- Prompt Injection、敏感資料洩漏、模型中斷等 AI 案例，在產品真正導入 LLM、RAG 或模型 API 前維持條件式 N/A，不建立虛構執行結果。
- 若未建立獨立 STD HTML，自動化測試與案例庫仍必須具備同等的追溯、資料版本、步驟、oracle、證據及可重跑性。

### 4. 目前狀態

- 本次只同步討論結論，沒有建立 `std.html`、STD 提案或任務清單。
- 是否建立 STD-lite 是下一個可獨立提案的需求；開始前仍須完成 `proposal.md` 與 `tasks.md` 並取得確認。
- `document-tools.html`、PRD、SRS、SDD、STP、QA 腳本與已歸檔 SDD 均未修改。

---
*（SSDLC 測試文件定位已記錄；STD 尚未提案或排程。）*

---

## 📌 階段二十五：軟體測試設計與案例規格書（STD）

- **時間**：2026-07-29
- **短名稱**：`create-std`
- **需求類型**：新功能
- **SDD**：`sdd/create-std/proposal.md`、`sdd/create-std/tasks.md`、`sdd/create-std/inventory.md`
- **輸出**：`specs/std.html`、`qa/std.browser.mjs`、`qa/std_browser.py`、`qa/std/`

### 1. 緣起與範圍決策

- 延續階段二十四的結論：STP 負責治理層級，STD 負責把治理決策展開成每個需求可執行的 Test Case。使用者確認本次 STD **涵蓋全部 23 條現行需求**，不分批次、不做 P0/P1 優先範圍限定。
- 依 `sdd-flow` 檢核，全量規模（約 65～75 個案例）超出輕量流程「≤10 條任務、每條 ≤1 小時」的設計邊界；使用者決定維持 9 條任務結構，不強制套用 1 小時指引，實作時如實回報每條實際範圍，不假裝符合原則。

### 2. 第 1 條：需求與既有證據盤點

- 派 Explore agent 盤點 23 條需求 ↔ TEST-* 代號 ↔ `qa/*.browser.mjs` 佐證強度，結果存入 `sdd/create-std/inventory.md`。
- 確認 `stp.html` 本身沒有 `id="verification"` 區塊，三分類原文實際位於 `srs.html`／`sdd.html`；qa/ 目錄僅有 5 組腳本（image-under-1mb、pdfjs-embed、pdf-compress、spec-docs、stp），沒有 offline／privacy／security／responsive／build 專用腳本。
- 結論：23 條需求中 11 條有獨立自動化腳本佐證，1 條有非瀏覽器形式的建置腳本佐證，其餘 11 條只有 SDD tasks 驗收紀錄或待驗證。

### 3. 第 2 條：文件骨架

- 新增 standalone `specs/std.html`，因內容形態（Test Case 表格）與 STP 案例卡最接近，採用 STP 的視覺系統（indigo 主色）而非 PRD/SRS/SDD 由 `scripts/build-spec-docs.mjs` 產生的共用系統（該產生器只處理 PRD/SRS/SDD 三份，不涵蓋 STP／STD）。
- 完成文件控制（STD／STP 責任分工聲明、誠實回報聲明三態自動化標記）、11 欄位 Test Case 固定格式規範、AI 條件式案例區（純連結 STP 既有案例，不新增內容）。
- 依既有慣例（STP 加入時未回頭修改 PRD/SRS/SDD 導覽），STD 同樣不修改既有四份規格 HTML 的導覽或內容。

### 4. 第 3～6 條：69 個 Test Case 與一次誠實回報的自我修正

- 依需求分組完成共通（3）、圖片（5）、PDF（5）、Markdown（4）、非功能（6）共 23 條需求、69 個 Test Case（每條需求正常／邊界／錯誤各一）。
- 每個需求一張卡片，共用前置條件／測試資料／環境／清理動作寫一次，三案例以表格逐列呈現步驟、Test Oracle 與自動化狀態，避免 11 欄位模板逐案例展開造成篇幅膨脹。
- **自我修正**：撰寫非功能案例前自我覆核前段內容，發現 4 處「已自動化」標記與備註文字矛盾（備註承認是「相鄰佐證」或「非直接證據」，徽章卻仍標已自動化），違反文件開頭訂下的「已自動化＝有具名 `qa/*.browser.mjs` 腳本且已執行通過」定義。逐一修正：
  - STD-COM-002-01（下載檔與來源不同）、STD-IMG-003-02（一般轉換批次部分失敗，原引用 1 MiB 專屬流程的相鄰證據）改標待自動化。
  - STD-MD-002-02、STD-MD-003-03 原引用 STP 案例 TC-WEB-SEC-001 為「已自動化」證據，重新核對 STP 原文用語是「目前可執行」（案例設計已備妥，非已有腳本執行紀錄），且 qa/ 目錄確認沒有任何 Markdown 專屬腳本，改標待自動化。
- 修正後確立規則：連結 STP 案例只作「場景設計一致」的交叉引用，不能當作自動化證據本身；建置期指令（`npm run build:single`、`npm audit --offline`）雖非瀏覽器腳本，但有多次重複執行的具體雜湊／漏洞數紀錄，仍可標已自動化並註明證據形式。
- 最終 69 案例：28 已自動化、39 規格完成待自動化、2 僅人工（Markdown 跨瀏覽器列印、響應式跨瀏覽器相容）。

### 5. 第 7 條：自動化狀態總表與追溯矩陣

- 用 `node` 腳本程式化擷取全部案例狀態（非手動計數），彙總並依需求分組列出「自動化狀態總表」，附「覆蓋缺口一覽」：10 條需求（COM-001、IMG-001／002／003／005、MD-001／002／003、NFR-SEC-001）目前 3 案例全數待自動化，列為後續建立新 QA 腳本的優先候選。
- 完成全 23 條 `PRD → SRS → SDD → STP → STD → TEST` 追溯矩陣，STP 欄逐一核對確實存在對應策略 ID 才填入，不臆造不存在的 ID。
- 靜態驗證：33 個 HTML id 無重複，172 個跨文件錨點與 46 個內部錨點連結全數核對存在，0 斷鏈。

### 6. 第 8 條：QA 腳本與 Chrome 實測

- 新增 `qa/std_browser.py` 與 `qa/std.browser.mjs`，比照既有 `qa/stp_browser.py` 模式：HTML 靜態檢查 → 內容檢查（追溯 23 列、Test Case 數量與三態計數）→ Chrome 互動導覽 → 桌面／手機視覺與截圖，並驗證 GitHub Pages 模擬子路徑。
- 實際執行 `node qa/std.browser.mjs`（真實 Chrome headless）：`traceRows: 23`、`caseRows: 69`、`done: 28`、`pending: 39`、`manual: 2`，與第 7 條手動核對結果完全一致；`duplicateIds`、`brokenLinks`、`externalRequests`、`pageErrors` 均為 0。
- 桌面 1440×1000 與手機 390×844 均無非預期水平溢位；手機下 27 個長表格皆在各自容器內可水平捲動。6 張截圖（桌面／手機各含首屏、自動化狀態總表、案例聚焦）保存於 `qa/std/`。

### 7. 目前狀態

- STD 首屏與文件控制版本標示更新為「實作完成，等待使用者驗收」。
- README 新增 STD 入口、五份規格文件清單、`qa/std.browser.mjs` 使用說明，並更新 SSDLC 測試文件定位章節反映 STD 已建立的事實（原「目前尚未提案或建立 STD」已由本階段取代，原文字保留於階段二十四作為歷史紀錄，不刪除）。
- `document-tools.html`、PRD、SRS、SDD、STP 均未修改；`create-std` 尚未歸檔，等待使用者驗收後再移至 `sdd/archive/`。

---
*（`create-std` 已完成實作，等待使用者驗收；尚未歸檔。）*

---

## 📌 階段二十六：`create-std` 獨立驗收與歸檔

- **時間**：2026-07-29
- **歸檔位置**：`sdd/archive/2026-07-29-create-std/`
- **歸檔內容**：`proposal.md`、`tasks.md`、`inventory.md`

### 1. 獨立驗收結果

- 依「驗證不自驗」規則，派 fresh general-purpose agent（不告知實作過程，只給驗收條件與檔案位置）逐條判定 `sdd/create-std/tasks.md` 的驗收條件。
- 結論：8/9 條件一次通過（離線可讀、69 案例含具體 Test Oracle、AI 章節無假造、跨文件連結 0 斷鏈、追溯矩陣 23 條、README／discuss.md 同步、QA 腳本實測通過）。
- 1 條不通過：`specs/std.html` 開頭把「已自動化」定義死為「有對應 `qa/*.browser.mjs` 腳本」，但 STD-NFR-MAINT-001-01／-03 標「已自動化」時證據其實是 `npm run build:single`／`npm audit --offline` 建置指令，定義文字與實際用法字面矛盾。驗收 agent 確認除此 2 案例外，其餘全部「已自動化」案例都確實對應 `qa/` 目錄裡真實存在的腳本檔案。

### 2. 修正

- 更新 `specs/std.html` 的「誠實回報聲明」段落，明確把「建置期可重跑指令」列為第二種合法的已自動化證據形式，要求逐案例備註寫明是哪一種形式；不改變任何案例內容或統計數字。
- 修正後重跑 `node qa/std.browser.mjs`：`traceRows:23`、`caseRows:69`、`done:28`、`pending:39`、`manual:2`，外部請求／頁面錯誤／斷鏈均為 0，與修正前完全一致。

### 3. 教訓寫回

- 本案的定義與用法不一致問題已依 `MAINTENANCE.md` 第 3 節格式寫入 `ops/LESSONS.md`（2026-07-29 條目：「在文件裡寫死一個狀態標籤的定義後，做例外決策要當場回頭改定義文字」），供未來撰寫類似含自訂狀態標籤的規格文件時參考。

### 4. 歸檔確認

- 9 條實作任務均已完成並標記為 `[x]`。
- `specs/std.html` 全 23 條需求、69 個 Test Case、自動化狀態總表與追溯矩陣已完成並通過獨立驗收。
- `qa/std.browser.mjs`、`qa/std_browser.py` 與 6 張桌面／手機截圖（`qa/std/`）已完成並實測通過。
- README 的 STD 入口已同步更新為歸檔位置；`document-tools.html`、PRD、SRS、SDD、STP 全程未被修改。
- 原始提案、任務、盤點紀錄、實作紀錄、自我修正與驗收紀錄均保留，可由歸檔路徑回溯。

---
*（`create-std` 已完成「提案 → 實作 → 歸檔」流程。）*

---

## 2026-07-29 — STD 自動化迴圈（create-std-fixes）

**執行者**：Copilot CLI 代理（claude-sonnet-4.6）
**目標**：為 specs/std.html 中 39 個「規格完成待自動化」案例撰寫 Playwright 測試腳本，並修正過程中發現的實作 bug。

### 迴圈摘要

**共跑 2 輪，停止原因：第 2 輪全部通過（39 案例皆有腳本且通過）。**

#### 第 1 輪（測試建立階段）

- **基準測試**：`image-under-1mb` ✅、`pdfjs-embed` ✅、`pdf-compress` ✅、`std` ✅（28 done/39 pending/2 manual）
- **新建腳本（8 對 .mjs + .py）**：
  - `std-com`（COM-001/002、ERR-COM）
  - `std-img-convert`（IMG-001）
  - `std-img-resize`（IMG-002）
  - `std-img-output`（IMG-003）
  - `std-img-to-pdf`（IMG-005）
  - `std-pdf-split-err`（PDF-002-03）
  - `std-md`（MD-001/002/003/004 共 11 個）
  - `std-nfr`（PRIV/OFF/SEC/PERF/COMP/MAINT 共 9 個）
- **修正的實作 bug（document-tools.html）**：
  - `updateImageButtons()` 新增 dimension 有效性驗證；width=0 或負數時停用「轉換全部」按鈕（STD-IMG-002-02）
  - 相關事件監聽新增 `input` 事件，即時更新按鈕狀態與 `aria-invalid`
- **記錄的規格疑慮**（`sdd/create-std-fixes/findings.md`）：
  - F-001：Chrome 以 magic bytes 嗅探格式，BMP 偽裝 PNG 被接受（STD-IMG-001-02 規格與瀏覽器行為不符）
  - F-002：CSP `script-src 'unsafe-inline'` 為單一 HTML 架構必要，與 STD-NFR-SEC-001-02 的描述有架構張力

#### 第 2 輪（完整重跑驗證）

- 全部 12 支腳本（原有 4 + 新建 8）：**全部通過**
- `node qa/std.browser.mjs`：caseRows=69, done=28, pending=39, manual=2（badges 未改，specs/std.html 禁止修改）

### 本次新增/修改檔案

- **新增**：`qa/std-com.*`、`qa/std-img-convert.*`、`qa/std-img-resize.*`、`qa/std-img-output.*`、`qa/std-img-to-pdf.*`、`qa/std-pdf-split-err.*`、`qa/std-md.*`、`qa/std-nfr.*`（共 16 個）、`.github/agents/test-author.md`、`.github/agents/impl-fixer.md`、`.github/agents/spec-auditor.md`、`sdd/create-std-fixes/proposal.md`、`sdd/create-std-fixes/findings.md`
- **修改**：`document-tools.html`（`updateImageButtons` + dimension 驗證）

---

## 📌 階段二十七：`resolve-std-findings`——處理 F-001／F-002，並把 create-std-fixes 的實際覆蓋率併入 STD

- **時間**：2026-07-29
- **短名稱**：`resolve-std-findings`
- **需求類型**：修 bug（F-001）＋規格文字修正（F-002）
- **SDD**：`sdd/resolve-std-findings/proposal.md`、`sdd/resolve-std-findings/tasks.md`

### 1. F-001：圖片 magic bytes 驗證

- `document-tools.html` 新增 `detectImageMagicBytes()`，在 `decodeImageFile()` 建立 Object URL 之前先比對 PNG／JPEG／WebP 簽章，不符時立即拒絕、不建立任何 `imageEntries` 項目。
- 更新 `qa/std_img_convert_browser.py` 的 `img_001_02` 斷言：從「接受或拒絕都算過」的寬鬆判定，改為嚴格要求拒絕（`itemCount == 0`）。
- `specs/srs.html` 的 `SRS-FR-IMG-001` 新增對應的 shall 敘述。

### 2. F-002：CSP／DOMPurify 防禦分工文字修正

- 核對 `qa/std_nfr_browser.py` 的 `test_nfr_sec_001_02` 實際程式碼，確認它只驗證 `worker-src` 限制（`blob:` only），沒有誤斷言「CSP 攔截 inline script」，因此**只需改規格文字，不需要改測試腳本**。
- `specs/std.html` 的 `STD-NFR-SEC-001-02` Oracle 改寫為準確描述；`specs/srs.html` 的 `SRS-NFR-SEC-001` 與 `specs/sdd.html` 的 `SDD-SEC-CSP-001` 補充 DOMPurify／CSP 分工說明，並記錄「不追求 hash-based CSP」的判斷理由（低邊際效益、額外建置複雜度）。

### 3. 範圍擴大：把 create-std-fixes 8 支腳本的實際覆蓋率併入 STD（經使用者確認）

- 原提案只範圍限定在 F-001／F-002 兩個案例；實作中途發現 `create-std-fixes` 的 8 支腳本實際涵蓋了原本 39 個「規格完成待自動化」案例中的絕大多數。詢問使用者是否要一併更新反映實際覆蓋率，使用者確認「一起更新」。
- 逐一核對每支腳本的實際程式碼（不只看測試名稱與回傳的 `status: pass`），確認斷言真的驗證了對應 STD Case 的 Oracle。過程中發現並如實處理兩個真實問題：
  - **F-003**（新發現）：`test_nfr_maint_001_02` 的程式碼註解與實作不一致——註解說要改「不影響安裝的欄位」，實際改的是 `package.json` 的 `version` 欄位（不是任何依賴的版本），因此重建雜湊必然不變，測試「通過」但沒有驗證 Oracle 宣稱的「雜湊隨依賴版本差異改變」。此案例維持「規格完成待自動化」，未跟其他案例一起標記已自動化，發現記錄進 `sdd/create-std-fixes/findings.md`。
  - **NFR-OFF-001-02**：一開始懷疑腳本只測 specs 文件本身，實際讀程式碼後確認它真的把 `document-tools.html` 複製到模擬 `owner/repository/docs/` 巢狀路徑並用 `file://` 開啟驗證，屬於有效證據。
- 最終 `specs/std.html` 全 69 個 Test Case：66 已自動化、1 待自動化（STD-NFR-MAINT-001-02）、2 僅人工（MD-004-03、NFR-COMP-001-03 跨瀏覽器情境）。22 張需求卡片的徽章與備註、`#automation` 總表全部逐一核對更新，不是批次替換。

### 4. 意外發現並修正一個真實回歸

- 完成上述修改後執行全量回歸（12 支腳本），`qa/image-under-1mb.browser.mjs` 逾時失敗。追查發現 F-001 新增的拒絕訊息拿掉了既有測試依賴的字面子字串「無法讀取」，導致既有的損壞圖片測試等不到預期狀態文字。
- 修正拒絕訊息為 `${file.name} 無法讀取：內容不是支援的圖片格式（PNG／JPG／WebP）。`，恢復與既有錯誤訊息慣例一致，重跑全部 12 支腳本後零失敗。
- 教訓：修改任何被既有測試依賴字面文字比對的訊息前，必須先確認有哪些測試斷言那段文字。

### 5. 治理債補齊

- 新增 `sdd/create-std-fixes/tasks.md`（原本沒有，不符合本專案「提案先行」流程），回溯記錄任務拆解與驗收條件，並在文件內明確聲明這是事後補齊、不掩蓋流程缺口。

### 6. 驗證結果

- `node -e` 靜態檢查：`specs/std.html` 33 個 id 無重複、23 組 card 與 27 組 table 開合平衡、171 個跨文件錨點連結全數核對存在。
- `node qa/std.browser.mjs` 實測：`traceRows:23`、`caseRows:69`、`done:66`、`pending:1`、`manual:2`，與靜態分析完全吻合。
- 全部 12 支既有＋新增 QA 腳本（`image-under-1mb`、`pdfjs-embed`、`pdf-compress`、`std`、`std-com`、`std-img-convert`、`std-img-resize`、`std-img-output`、`std-img-to-pdf`、`std-pdf-split-err`、`std-md`、`std-nfr`）全部 `exit code 0`。
- `specs/prd.html`、`specs/stp.html` 全程未修改；`document-tools.html`、`specs/srs.html`、`specs/sdd.html`、`specs/std.html` 依提案範圍修改，修改內容均可對照 `sdd/resolve-std-findings/tasks.md` 逐條追溯。

---
*（`resolve-std-findings` 已完成實作，等待使用者驗收；尚未歸檔。`create-std-fixes` 與 `resolve-std-findings` 將於驗收通過後一起歸檔。）*

---

## 📌 階段二十八：F-003 修正（使用者授權直接修）

- **時間**：2026-07-29
- **範圍**：`sdd/resolve-std-findings/` 第 9 條（驗收後追加）

### 內容

- 派 fresh agent 對 `resolve-std-findings` 做獨立驗收，8/9 條件通過，1 項發現真實遺漏：`readme.md` 第 58 行（目前專案狀態）與第 83 行（SSDLC 測試文件定位）數字互相矛盾，前者已更新為新數字、後者仍是舊的「28／39」。已修正第 83 行使兩處一致。
- 詢問使用者 F-003（`test_nfr_maint_001_02` 測試邏輯缺陷，改錯 `package.json` 欄位導致沒有真正驗證雜湊會隨依賴改變）要如何處理，使用者選擇「直接修」。
- 重寫該測試函式：改為直接改動實際嵌入建置產物的 `node_modules/jszip/dist/jszip.min.js`（附加註解位元組）而非無效的 `package.json` 版本欄位，並用 `try/finally` 確保無論成功與否都先還原依賴原始碼、再用原始依賴重建一次，斷言「改動後雜湊≠原雜湊」且「還原後雜湊=原雜湊」。
- 執行前備份 `document-tools.html`，執行後逐位元組比對 SHA-256（`36b40fd6...`）確認完全還原，`node_modules/jszip` 與 `package.json` 均未被污染。
- 途中連帶發現 `qa/std_browser.py` 有一條過時的保護性斷言（「pending 不可為 0」），因為現在 0 待自動化是合法真實狀態而觸發誤報；移除該斷言，改為「三態總和必須等於案例總數」的等價把關邏輯。
- `specs/std.html` 更新為 67 已自動化／0 待自動化／2 僅人工（全部 69 案例中，除 2 個性質上不適合自動化的跨瀏覽器案例外，其餘全數已自動化）。
- `sdd/create-std-fixes/findings.md` 以追加方式記錄「F-003 已解決」，原始 F-003 內容不變。

### 驗證結果

- `node qa/std-nfr.browser.mjs` 實測：`originalHash: 36b40fd69aaa7266, rebuiltHash: 7b36e47e5c4fd614, restoredHash: 36b40fd69aaa7266`。
- `node qa/std.browser.mjs` 實測：`traceRows:23, caseRows:69, done:67, pending:0, manual:2`。
- 全部 12 支既有＋新增 QA 腳本重跑，`exit code 0`；`document-tools.html` 最終雜湊與修正前一致，確認未被測試過程污染。

---
*（`resolve-std-findings` 第 9 條完成，等待使用者最終驗收；`create-std-fixes` 與 `resolve-std-findings` 仍待歸檔。）*

---

## 📌 階段二十九：`create-std-fixes` 與 `resolve-std-findings` 歸檔

- **時間**：2026-07-29
- **歸檔位置**：`sdd/archive/2026-07-29-create-std-fixes/`、`sdd/archive/2026-07-29-resolve-std-findings/`

### 歸檔前發現並修正一處疏漏

- 歸檔前照例確認 `tasks.md` 每條都是 `[x]`，發現 `resolve-std-findings/tasks.md` 第 7、8 條實際工作早已完成（`create-std-fixes/tasks.md` 已補齊、`discuss.md`／`readme.md` 也已更新），但 checkbox 忘了打勾，只有內部任務追蹤器標記完成、markdown 檔案本身沒同步。已補打勾，`grep -c` 確認 9/9 全數 `[x]`。

### 歸檔確認

- `create-std-fixes`：6 條任務全數 `[x]`，8 對 QA 腳本、`isDimensionInputValid()` 修正、findings.md（F-001／F-002／F-003 已解決）均已完成驗收。
- `resolve-std-findings`：9 條任務全數 `[x]`，F-001 圖片 magic bytes 驗證、F-002 CSP／DOMPurify 規格文字修正、STD 全 69 案例狀態更新（67 已自動化／0 待自動化／2 僅人工）、F-003 測試邏輯缺陷修正均已完成並通過獨立驗收。
- README 的 STD 相關入口已同步更新為歸檔位置；`document-tools.html`、`specs/srs.html`、`specs/sdd.html`、`specs/std.html` 的修改內容均可對照兩份 `tasks.md` 逐條追溯，`specs/prd.html`、`specs/stp.html` 全程未被修改。
- 原始提案、任務、盤點紀錄、findings、實作紀錄、自我修正與獨立驗收紀錄均保留，可由歸檔路徑回溯。

---
*（`create-std-fixes` 與 `resolve-std-findings` 已完成「提案 → 實作 → 歸檔」流程。）*


---

## 📌 階段三十：`create-str` — 建立軟體測試報告（STR）

- **時間**：2026-07-29
- **對話主題**：實際執行 11 支 QA 腳本並建立 STR 快照文件

### 執行環境

| 項目 | 值 |
|------|-----|
| Node.js | v26.5.0 |
| Google Chrome | 150.0.7871.187 |
| document-tools.html SHA-256 | `36b40fd69aaa72665f0d5b927b962c2d690d64a5bb9bbf7ac6a9ca708435c9af` |
| 執行時間 | 2026-07-29 17:01–17:07 (UTC+8) |

### 腳本執行結果（11 支全數 PASS）

| 腳本 | 開始時間 | Exit Code | 結果 |
|------|---------|-----------|------|
| pdfjs-embed.browser.mjs | 17:01:23 | 0 | PASS |
| pdf-compress.browser.mjs | 17:04:22 | 0 | PASS |
| std.browser.mjs | 17:04:34 | 0 | PASS |
| std-com.browser.mjs | 17:05:03 | 0 | PASS |
| std-img-convert.browser.mjs | 17:05:16 | 0 | PASS |
| std-img-resize.browser.mjs | 17:05:28 | 0 | PASS |
| std-img-output.browser.mjs | 17:05:37 | 0 | PASS |
| std-img-to-pdf.browser.mjs | 17:05:44 | 0 | PASS |
| std-pdf-split-err.browser.mjs | 17:05:54 | 0 | PASS |
| std-md.browser.mjs | 17:06:11 | 0 | PASS |
| std-nfr.browser.mjs | 17:06:40 | 0 | PASS |

### STD 案例覆蓋摘要

- **直接以 Case ID 追蹤**：39 個（8 支 std-xxx 腳本）→ 全部 pass
- **整合測試功能驗證**：pdfjs-embed + pdf-compress 提供 PDF 工作流程功能層級驗證（27 個案例的驗證意圖），但不以 Case ID 逐案追蹤
- **未執行（人工）**：STD-MD-004-03、STD-NFR-COMP-001-03（跨瀏覽器人工案例，不適合自動化）
- **未納入本次清單**：STD-IMG-004-01/02/03（由 image-under-1mb.browser.mjs 覆蓋）
- **std.browser.mjs 文件驗證確認**：traceRows=23, caseRows=69, done=67, pending=0, manual=2, duplicateIds=0, brokenLinks=0, externalRequests=0

### 新增與修改檔案

- **新增**：`specs/str.html`（STR 快照文件，沿用 STP/STD indigo 視覺系統，頂部導覽含 PRD/SRS/SDD/STP/STD/STR）
- **新增**：`sdd/create-str/proposal.md`、`sdd/create-str/tasks.md`
- **修改**：`readme.md`（新增 STR 入口、更新規格文件區塊標題為六份、更新目前專案狀態說明）
- **不修改**：`prd.html`、`srs.html`、`sdd.html`、`stp.html`、`std.html`、`document-tools.html`

### 驗證方式

- 所有數字均來自終端機 stdout，未改寫：pdfjs version 6.1.200、workerBytes 1197383、scanSizes [635185,219856,56165]、largeMdCharCount 560000、htmlFileSize 2739 等可直接重跑驗收
- `specs/str.html` 的 SHA-256 或結果數字可與上述腳本輸出逐字比對

---

## 📌 階段三十一：補齊 STR 遺漏的 `image-under-1mb.browser.mjs`

- **時間**：2026-07-29
- **範圍**：`sdd/create-str/`（尚未歸檔）第 8 項任務

### 內容

- Copilot CLI 執行 `create-str` 時原本要跑 12 支腳本，實際只完成 11 支，`image-under-1mb.browser.mjs` 被遺漏；但它在 `specs/str.html` 裡誠實揭露了這個缺口（多處寫明「未納入本次執行清單」），沒有隱瞞。
- Claude 獨立重跑全部 12 支腳本查核，確認 11 支結果逐字元與 `str.html` 記錄相符（含具體雜湊值 `36b40fd6...`→`7b36e47e...`→`36b40fd6...`），也確認遺漏的那支腳本本身能通過（exit 0）。
- 使用者確認要把遺漏的腳本結果補進報告。實際執行 `node qa/image-under-1mb.browser.mjs`，把真實輸出（must-downscale.png 2340×2340／1,006,653 bytes／已等比例縮小，與 `specs/std.html` STD-IMG-004-02 既有記錄數值一致）補進 `specs/str.html`：
  - 新增「腳本 12」區塊，明確標示為「事後補充執行」，時間戳記（17:30）與原始 11 支（17:01～17:08）分開標示，不假裝是同一批次。
  - 全文統計數字同步更新：11→12 支腳本、39→42 個直接追蹤 STD Case、8→9 支 STD 案例腳本，移除「未含腳本（3）」的舊敘述。
- 驗證：`node -e` 確認 18 個 id 無重複、div／table 標籤開合平衡；`grep` 全文確認無殘留舊數字（39、11 支腳本清單等）；內部錨點與 `specs/std.html` 的跨文件錨點均核對存在。
- `sdd/create-str/tasks.md` 追加 STR-T8 記錄本次補充；`readme.md` 同步更新為 12 支／42 個 Case 的最新數字。

---
*（`create-str` 的 STR-T8 完成，`specs/str.html` 現已涵蓋完整 12 支腳本；`sdd/create-str/` 仍待使用者最終驗收與歸檔。）*

---

## 📌 階段三十二：`create-str` 歸檔

- **時間**：2026-07-29
- **歸檔位置**：`sdd/archive/2026-07-29-create-str/`
- **歸檔內容**：`proposal.md`、`tasks.md`

### 歸檔確認

- 8 條任務（STR-T1～T8）全數完成並標記為 `[x]`，含事後補齊 `image-under-1mb.browser.mjs` 的 STR-T8。
- `specs/str.html` 記錄 2026-07-29 執行 12 支 QA 腳本的真實結果：12 支全數 exit code 0、42 個直接追蹤的 STD Case 全部 pass；事後補跑的第 12 支腳本已誠實標示與原始 11 支不同批次的時間戳記。
- `readme.md` 的「開發流程」清單原本漏列 create-str 條目，歸檔時一併補上，連結指向歸檔位置。
- `document-tools.html`、`specs/prd.html`、`specs/srs.html`、`specs/sdd.html`、`specs/stp.html`、`specs/std.html` 全程未被修改。
- 原始提案、任務、實作紀錄、事後補充紀錄均保留，可由歸檔路徑回溯。

---
*（`create-str` 已完成「提案 → 實作 → 歸檔」流程。至此 PRD／SRS／SDD／STP／STD／STR 六份規格與測試文件全數建立並歸檔完成。）*

---

## 📌 階段三十三：目錄整理與上傳 GitHub 公開

- **時間**：2026-07-29

### 目錄整理

- 新增 `archive-unused/` 目錄，把 `backup/2026-07-29-before-new-features/`（新功能實作前的完整快照備份，內容已由後續 `sdd/archive/` 各項目與本檔的完整開發歷程取代）整份搬移進去，改名為 `archive-unused/backup-2026-07-29-before-new-features/`；只搬移，不刪除任何檔案內容，符合 readme.md 第 5 條規範。
- 清除根目錄與 `backup/` 底下的 `.DS_Store`（macOS 系統產生的空資訊檔，非專案內容，不屬於「既有檔案、需求、功能或歷史紀錄」）。
- 新增 `.gitignore`，排除 `node_modules/`、`.DS_Store`、`.claude/settings.local.json`。
- `readme.md` 變更紀錄與本檔前面提到 `backup/2026-07-29-before-new-features/` 的既有段落維持原文不動——那是當時真實發生的事，不回頭改寫；本節只記錄後續搬移這件事。

### 上傳 GitHub

- 帳號：`lushinshang`（已透過 `gh auth status` 確認為作用中帳號）
- Repo 名稱：`pdftools`，公開（public）：<https://github.com/lushinshang/pdftools>
- `git init` → 新增 `.gitignore`（排除 `node_modules/`、`.DS_Store`、`.claude/settings.local.json`）→ 首次 commit（112 個檔案）→ `gh repo create --public --source=. --remote=origin` → `git push -u origin main`
- 啟用 GitHub Pages：`gh api repos/lushinshang/pdftools/pages` 設定 `source.branch=main`、`source.path=/`；狀態確認為 `built`
- 實際驗證（非只信 API 回應）：`curl` 兩個頁面均回 HTTP 200——
  - <https://lushinshang.github.io/pdftools/document-tools.html>
  - <https://lushinshang.github.io/pdftools/specs/std.html>

---
*（目錄整理與 GitHub 公開上傳完成；repo 網址 <https://github.com/lushinshang/pdftools>，Pages 網址 <https://lushinshang.github.io/pdftools/>。）*

---

## 📌 階段三十四：`rename-index-doc-links` —— 改名 index.html、文件連結、離線下載

- **時間**：2026-07-29
- **短名稱**：`rename-index-doc-links`
- **SDD**：`sdd/rename-index-doc-links/proposal.md`、`tasks.md`

### 1. 緣起

參考 `lushinshang/img-to-png` 的既有做法（讀取其完整 README 開發紀錄），使用者要求三件事：`document-tools.html` 改名為 `index.html`（GitHub Pages 根網址可直接開啟）、頁面加入連到 `specs/*.html` 六份文件的連結、提供「下載此頁面」產生自包含離線版本。img-to-png 的 README 明確記載了它的技術衝突（內嵌文件連結會讓單獨下載的檔案連結失效）與解法（下載時動態移除文件連結區塊），也記錄了它第一次實作時踩的坑（下載按鈕與被移除元素共用 class，導致 `addEventListener` 對 null 拋錯、下載版整個工具壞掉）——這正是本專案 `ops/LESSONS.md`（2026-07-28 條目）已經記錄過的同一種坑，實作時從一開始就避開。

### 2. 意外發現並一併處理的兩個既有問題

- **`scripts/build-spec-docs.mjs` 漂移**：這支腳本是 `specs/srs.html`／`specs/sdd.html` 的產生器，但 `resolve-std-findings` 任務直接手動編輯過這兩份文件（F-001 magic bytes、F-002 DOMPurify/CSP 分工），未同步回產生器，導致若重跑產生器會無聲蓋掉這些修正。詢問使用者後確認一併修復：把缺少的文字補進產生器的資料結構，重新產生後用 `diff` 比對確認只有預期的檔名改動，無其他非預期差異。
- **`qa/spec-docs.browser.mjs` 既有 bug**：全量回歸測試時發現這支腳本執行失敗，`FileNotFoundError` 指向 `sdd/create-linked-spec-docs/requirements-map.md`——這是更早之前 `create-linked-spec-docs` 歸檔後就沒更新的殘留路徑，歸檔後到現在都沒被重跑過才沒被抓到。詢問使用者後確認一併修復路徑為歸檔後位置，重跑後 `exit 0`。

### 3. 實作內容

- `git mv document-tools.html index.html`；`scripts/embed-dependencies.mjs` 的 `htmlPath` 與訊息文字同步更新；連續建置雜湊一致（`36b40fd6...`，與改名前完全相同，證實改名沒有意外改動內容）。
- 更新全部 11 支實際引用檔名的 `qa/*_browser.py`（`std_browser.py` 本身不引用）；12 支 `.browser.mjs` 全部重跑通過。
- `.github/agents/test-author.md`、`impl-fixer.md` 的檔名引用同步更新。
- `index.html` 新增：header 的 `doc-badge` 連結（指向 `specs/prd.html`）與「下載此頁面」按鈕；footer 擴充為含 PRD/SRS/SDD/STP/STD/STR 六份文件連結的 `#footer-doc-links` 區塊。下載按鈕**刻意不與**這些文件連結共用 `doc-links-removable` class，避開 img-to-png 踩過的坑。
- 下載邏輯：`cloneNode(true)` → 移除 `.doc-links-removable` → 序列化 → Blob 下載為 `index.html`。CSP 未變動（非 hash-based，不需重算）。

### 4. 驗證（含真實瀏覽器回歸測試，重現並確認未重蹈 img-to-png 的坑）

- 寫一支臨時 Playwright 腳本（用完即刪，不留在專案內）驗證：header／footer 連結 href 正確；點擊下載按鈕攔截下載內容，確認不含文件連結區塊、不含 `specs/` 字串，但保留下載按鈕本身與核心功能元素；**把下載內容單獨存到一個全新、不含 `specs/` 資料夾的暫存目錄，以 `file://` 重新載入，確認 0 個 page error、工作區可切換、實際上傳測試圖片成功**——這正是 img-to-png 第一次踩坑的情境，本次驗證通過。
- 全部 14 支 QA 腳本（12 支既有＋新增＋`spec-docs`＋`stp`）最終 `exit code 0`，零回歸。
- `readme.md` 現行描述段落（專案目標、單一 HTML 架構、使用方式）更新為 `index.html`；**變更紀錄裡描述過去事件的段落維持原文不動**，只在末端新增本階段記錄。

---
*（`rename-index-doc-links` 已完成實作，等待使用者驗收；尚未歸檔。）*

### 5. 驗收與歸檔（2026-07-29 後續補記）

- 派出獨立 fresh agent 驗收（第一次因 session 額度耗盡中途中斷，結果不完整，不採信；第二次完整跑完），結論「全部通過」，含最高風險項目「下載內容真實離線回歸測試」：`pageErrors: 0`、上傳圖片功能正常、未重蹈 img-to-png 的坑。唯一備註是下載內容中殘留 2 處 `doc-badge`／`footer-doc-links` 字串，逐一定位確認純屬 `<style>` 區塊裡的 CSS selector 規則文字（例如 `.doc-badge { ... }`），不是被移除的 DOM 元素或屬性殘留，不影響結論。
- 由於背景 agent 的自動回報不能取代使用者本人確認，另由接手的 session 獨立重跑 3 項關鍵驗證（JS 語法、建置冪等性、下載按鈕真實離線回歸），結果與獨立驗收 agent 一致，確認驗收結論屬實。
- 使用者本人確認「進入歸檔流程」後，執行：git commit（commit `5cf2193`）、補上 `readme.md`「開發流程」目前規格清單與「## 變更紀錄」條目、本段 `discuss.md` 追加紀錄、移動 `sdd/rename-index-doc-links/` 至 `sdd/archive/2026-07-29-rename-index-doc-links/`。push 前另行與使用者確認。

---

## polish-docs-tone（2026-07-29）

- **時間**：2026-07-29
- **短名稱**：`polish-docs-tone`
- **SDD**：`sdd/polish-docs-tone/proposal.md`、`tasks.md`

### 1. 緣起

使用者要求：`readme.md` 加入吸睛簡短介紹，並「重整所有文件」，語氣通順、前後文用詞一致。經 `AskUserQuestion` 確認範圍限定為 `readme.md` 與六份 `specs/*.html`（不含 `discuss.md`、`sdd/archive/` 底下的歷史紀錄），且走完整「提案 → 實作 → 歸檔」SDD 流程。

### 2. 實作內容

- `readme.md` 標題與「AI 編輯與維護規範」之間加入 3 句吸睛簡短介紹；未動任何既有章節或「變更紀錄」歷史段落。
- 通讀 `prd.html`、`srs.html`、`sdd.html`、`stp.html`、`std.html`、`str.html` 全文（含 CSS 與資料表格）。實際發現的唯一真正用詞不一致：`srs.html` 的 `SRS-FR-COM-001` 卡片把「工作區」與「分頁」當同義詞交替使用（「只有目前工作區顯示，分頁狀態與 Hash 一致」接著「切換三個分頁後」），改為統一用「工作區」。其餘文件（尤其 `sdd.html`）已正確區分「分頁＝tab 控制項」與「工作區＝內容面板」，屬故意的技術用詞層次差異，不是不一致，未改動。
- 因 `srs.html` 由 `scripts/build-spec-docs.mjs` 產生，同步修改該產生器對應資料結構的 `result`／`accept` 欄位，避免重蹈 `rename-index-doc-links` 任務發現過的產生器漂移問題。
- `stp.html`／`std.html` 含 `qa/stp_browser.py`／`qa/std_browser.py` 的 `required_terms` 精確字串比對（分別 19 組與 5 組固定片語），盤點後判定風險較高，通讀確認文字已通順，未做任何編輯，避免誤觸導致 QA 腳本失敗。

### 3. 驗證

- 重跑 `node scripts/build-spec-docs.mjs`，`diff specs/srs.html`／`specs/sdd.html` 均為 0 差異。
- 全部 14 支 QA 腳本（含 `spec-docs`、`stp`、`std`）重跑皆 `exit code 0`；`spec-docs` 輸出 `traceRows: 23`；`std` 輸出 `traceRows: 23`、`caseRows: 69`、`done: 67`、`pending: 0`、`manual: 2`，與潤飾前完全一致。
- 派獨立 fresh agent 驗收（驗證不自驗），agent 自行重新執行上述驗證並額外抽查 5 份文件內容、`grep` 確認 `required_terms` 固定字串完整存在、確認 `qa/std_browser.py`／`qa/stp_browser.py` 本身未被改動，結論「全部通過」。
- 使用者本人確認「歸檔」後，執行：補上 `readme.md`「開發流程」目前規格清單與「## 變更紀錄」條目、本段 `discuss.md` 追加紀錄、移動 `sdd/polish-docs-tone/` 至 `sdd/archive/2026-07-29-polish-docs-tone/`、git commit。push 前另行與使用者確認。

---

## unify-spec-nav-style（2026-07-30）

- **時間**：2026-07-30
- **短名稱**：`unify-spec-nav-style`
- **SDD**：`sdd/unify-spec-nav-style/proposal.md`、`tasks.md`

### 1. 緣起

使用者發現六份規格文件（`prd.html`／`srs.html`／`sdd.html`／`stp.html`／`std.html`／`str.html`）頂端導覽視覺構型不一致，追問後確認差異比連結字樣更深：A 組（`prd/srs/sdd`）用 `aria-label="規格文件導覽"`、不可點擊的「Document Tools 規格中心」品牌文字、全名連結、藍色系 `--brand: #2457a7`；B 組（`stp/std/str`）用 `aria-label="規格文件"`、可點擊的「Document Tools · Specs」品牌連結、短碼連結、紫色系 `--primary: #4338ca`。使用者確認方向：全部統一成 A 組風格。

### 2. 範圍界定（提案階段主動限縮）

提案階段主動排除「內文其他視覺元件一併重做」：B 組有 A 組完全沒有的四態徽章系統（`applicable`／`partial`／`conditional`／`critical`，對應測試計畫／測試設計特有的自動化狀態語意），A 組沒有對應設計可以照抄，硬套等於幫這三份文件重新設計一套新視覺，超出「頂端導覽構型不一致」的原始問題範圍。使用者確認此範圍界定後才動手。

### 3. 實作內容

- `stp.html`／`std.html`／`str.html` 的 `<nav class="doc-nav">`：aria-label 改「規格文件導覽」；品牌元素改為不可點擊的 `<span class="doc-brand">`；`doc-links` 改全名連結，六份文件互連補齊。
- 對應 CSS：`.doc-links a[aria-current="page"]` 背景色從 `var(--primary)` 改為硬編碼 `#2457a7`（A 組藍色數值），hover 從 `#ece9e1` 改為 `#eaf1ff`；**刻意不改** `--primary`／`--ok`／`--warn`／`--danger`／`--na` 這些變數本身，因為它們仍被內文其他元件（卡片、四態徽章、表格）使用，改變數定義會波及範圍外的視覺元件。
- 同步修改 `qa/std_browser.py`、`qa/stp_browser.py` 依賴舊 aria-label／連結文字的既有斷言。

### 4. 過程中發現並修復的兩個既有限制（因新增連結而浮現，非本案直接目標，屬必要的連帶修正）

- `qa/std_browser.py`／`qa/stp_browser.py` 的 `DOCUMENT_NAMES` 元組原本沒把全部六份文件納入解析清單（`std_browser.py` 缺 `str.html`；`stp_browser.py` 缺 `std.html`、`str.html`），導致新增的正當跨文件連結被誤判「文件不存在」。已補齊。
- 手機版面（390px）因 6 個全名連結用 `flex-wrap:wrap` 換行，導覽列撐到 222px，超過既有 110px 高度門檻。比對 A 組手機版做法（`.doc-links{width:100%;overflow-x:auto}` 水平捲動不換行）後，把 B 組三份文件的手機媒體查詢對應改成一致做法；順便修正殘留指向舊 `.brand` class 名稱、改名後已失效的媒體查詢規則。

### 5. 驗證

- 全部 14 支 QA 腳本重跑皆 `exit code 0`；`std` 輸出 `traceRows: 23`、`caseRows: 69`、`done: 67`、`pending: 0`、`manual: 2`、`docNavHeight`（手機）83（≤110 門檻內）；`stp` 輸出 `traceRows: 23`、`officialReferenceLinks: 10`，均與改動前一致，無回歸。
- 派獨立 fresh agent 驗收（驗證不自驗）：以真實瀏覽器渲染核對 `aria-current` 連結 computed background-color 為 `rgb(36, 87, 167)`（即 `#2457a7`，非原紫色）；`git diff` 確認 `prd/srs/sdd` 三檔完全未被誤動，`stp/std/str` 改動集中在 nav 相關區塊；確認 Python 斷言改動屬「配合新設計調整預期值」而非放鬆檢查邏輯。結論「全部通過」，唯一備註是 `std.html`／`str.html` 只做了靜態 diff 比對、沒有各自即時瀏覽器渲染（因三檔 nav 區塊程式碼逐字一致，風險判定為低）。
- 使用者本人確認「歸檔」後，執行：補上 `readme.md`「開發流程」目前規格清單與「## 變更紀錄」條目、本段 `discuss.md` 追加紀錄、移動 `sdd/unify-spec-nav-style/` 至 `sdd/archive/2026-07-30-unify-spec-nav-style/`、git commit。push 前另行與使用者確認。

