# Document Tools — 單一 HTML 離線文件工具箱

一個 HTML 檔案就能做圖片格式轉換／縮放／壓到 1 MB 以下、PDF 合併／拆分／轉圖／圖片化壓縮，還有 Markdown 編輯、安全預覽與匯出。特別之處：不是網站，是單一離線檔案——不設後端、不連外部服務、不上傳任何檔案，雙擊 `index.html` 就能用，也能直接放上 GitHub Pages。線上體驗：<https://lushinshang.github.io/pdftools/>

> 本專案功能構想參考自 [jasoncheng7115/jt-doc-tools](https://github.com/jasoncheng7115/jt-doc-tools)，實作為獨立重寫。

> **AI 編輯與維護規範（必須遵守）**
>
> 1. 動手寫程式前，必須先完成並由使用者確認 `sdd/<短名稱>/proposal.md` 與 `tasks.md`。
> 2. AI 可以新增檔案、功能與內容。
> 3. AI 可以修改既有程式，但每次修改都必須在本文件的「變更紀錄」或 `discuss.md` 末端留下日期、原因與範圍。
> 4. 不得無紀錄地覆寫需求、決策或既有行為。
> 5. 不得刪除既有檔案、需求、功能或歷史紀錄。若內容被取代，保留原始紀錄並標示取代日期與替代方案。
> 6. `discuss.md` 嚴格採 append-only，只能在末端追加。
> 7. 不得使用會清除專案歷史的 Git 操作。

## 專案目標

建立一個可直接雙擊開啟、可放到 GitHub Pages、完全在瀏覽器本機處理檔案的 `index.html`。第一版整合圖片、PDF 頁面與 Markdown 三個工作區。

## 隱私原則

- 不設後端，不上傳使用者檔案。
- 不使用 CDN、遠端 API、遙測或廣告。
- 必要套件固定版本並內嵌於最終 HTML。
- 檔案只存在當次頁面記憶體；清除工作區時釋放暫存下載網址及大型物件。

## 目前功能

### 圖片工具

- PNG、JPG／JPEG、WebP 格式轉換。
- 調整尺寸、維持長寬比、品質與背景色。
- 圖片壓縮、單張下載、批次 ZIP。
- 自動壓縮至 1 MiB（介面顯示 1 MB）：先維持原始解析度調整格式與品質，必要時才等比例縮小，並顯示每張圖片的達標狀態。
- 多張圖片排序後轉成 PDF。

### PDF 頁面工具

- 兩個以上未加密 PDF 排序與合併。
- 頁碼範圍即時驗證、選頁合成、每頁分檔及多範圍 ZIP。
- PDF 頁面轉 JPG／PNG，可選來源、頁碼、1×～3× 渲染倍率與 JPG 品質。
- 單頁直接下載圖片；多頁依順序使用補零檔名打包 ZIP。
- PDF 圖片化有損壓縮，提供清晰／平衡／較小三種預設；執行前必須閱讀常駐警告並確認已保留原始 PDF。
- 壓縮結果顯示來源與輸出大小、縮減比例及頁數；若輸出沒有變小會明列「輸出未縮小」，再由使用者決定是否下載新檔。

### Markdown 工具

- 載入、編輯與儲存 Markdown。
- 經安全清理的即時 HTML 預覽。
- 匯出 HTML。
- 使用瀏覽器列印／另存 PDF。

## 目前專案狀態（2026-07-29）

- 可交付成品為單一檔案 `index.html`，可直接雙擊離線使用，也可部署至 GitHub Pages（GitHub Pages 根網址即可直接開啟，不需完整檔名）。原檔名 `document-tools.html` 已於 `rename-index-doc-links` 改名，詳見下方變更紀錄與規格章節。
- `simplify-pdf-tools`、`compress-images-under-1mb`、`pdf-to-images` 與 `compress-pdf` 均已完成「提案 → 實作 → 歸檔」。
- 基礎規格 `unified-document-tools` 的九條任務均已完成；資料保留於 `sdd/unified-document-tools/` 作為現行工具箱基準。
- `create-linked-spec-docs` 已完成「提案 → 實作 → 歸檔」，互相追溯的 PRD、SRS、SDD 離線 HTML 為目前規格文件。
- `create-software-test-plan` 已完成「提案 → 實作 → 歸檔」，現行產品與條件式 AI 測試的 STP 為目前測試計畫基準。
- `create-std` 已完成「提案 → 實作 → 歸檔」；把 STP 展開為全 23 條現行需求、69 個 Test Case 的 STD 為目前測試設計基準。
- `create-std-fixes` 與 `resolve-std-findings` 均已完成「提案 → 實作 → 歸檔」：把 STD 的 39 個待自動化案例補齊為可重跑腳本，修正圖片 magic bytes 驗證（BMP 偽裝檔現在會被正確拒絕）與 CSP／DOMPurify 防禦分工的規格文字；`specs/std.html` 目前 69 個案例中 67 已自動化、0 待自動化、2 僅人工（跨瀏覽器情境）。
- `create-str` 已完成「提案 → 實作 → 歸檔」：建立 `specs/str.html`，記錄 2026-07-29 執行 12 支 QA 腳本的真實結果（其中 1 支因初次遺漏於同日補跑，時間戳記如實區分）；12 支全數 exit code 0、42 個直接追蹤的 STD Case 全部 pass。
- OCR、PDF 文字擷取、PDF 頁面縮圖、PDF 加密／解密、Service Worker 與 PWA 未列入目前已核准的功能範圍；若要開發，需另行提出單一需求。

## PRD／SRS／SDD／STP／STD／STR 規格與測試文件

- [PRD：產品需求文件](specs/prd.html)
- [SRS：軟體需求規格](specs/srs.html)
- [SDD：軟體設計文件](specs/sdd.html)
- [STP：軟體測試計畫書](specs/stp.html)
- [STD：軟體測試設計與案例規格書](specs/std.html)
- [STR：軟體測試報告（2026-07-29 快照）](specs/str.html)
- 六份文件皆為可直接離線開啟的 standalone HTML，使用相對連結，可放在 GitHub Pages 子路徑。
- 23 條現行需求以固定的 `PRD → SRS → SDD → TEST` ID 串接；歷史移除、取消及未排程項目另外標示，不混入目前功能。
- STP 以 `PRD／SRS／SDD → STP → TEST` 延伸追溯，區分現行可執行測試與導入 LLM／RAG／模型 API 後才啟用的 AI 條件式測試。
- STP 涵蓋 ISO/IEC 29119、NIST AI RMF、OWASP Top 10／LLM／ASVS、MITRE ATT&CK／ATLAS、Golden Dataset、RAG Triad、統計門檻、TTFT、Rate Limiting 與 Failover。
- STD 把 STP 的治理決策展開為 `PRD／SRS／SDD／STP → STD → TEST` 全 23 條追溯與 69 個 Test Case（每條需求正常／邊界／錯誤各一），並逐案例標示自動化狀態（已自動化／規格完成待自動化／僅人工），不假稱未執行的案例已通過。
- `specs/prd.html` 是共用視覺基準；修改規格資料後，可執行 `node scripts/build-spec-docs.mjs` 重新產生 SRS 與 SDD。
- 可執行 `node qa/spec-docs.browser.mjs` 驗證錨點、跨文件連結、追溯、離線資源、GitHub Pages 子路徑及桌面／手機版面。
- 可執行 `node qa/stp.browser.mjs` 驗證 STP 的必要內容、官方參考網域、23 條追溯、跨文件導覽、零外部請求及桌面／手機版面。
- 可執行 `node qa/std.browser.mjs` 驗證 STD 的必要 ID、23 條追溯、69 個 Test Case 與三態自動化計數、跨文件導覽、零外部請求及桌面／手機版面。

## SSDLC 測試文件定位

- STP（Software Test Plan）負責測試治理：範圍、目標、風險、策略、環境、角色、統計門檻、暫停／恢復與版本放行條件。
- STD（Software Test Design & Case Specification，軟體測試設計與案例規格書）負責把 STP 展開成每個需求的測試資料、前置條件、步驟、Test Oracle、預期結果、證據與自動化狀態；已於 `specs/std.html` 建立，涵蓋全部 23 條現行需求。
- 兩份文件缺一不可：STP 不重複列出所有詳細操作步驟，STD 不重寫 STP 的風險清冊、統計門檻與放行準則，只連結引用。
- STD 內 67 個案例已由既有或新增的 `qa/*.browser.mjs` 或建置腳本驗證通過；2 個因性質（跨瀏覽器列印與相容性比對）維持僅人工，不建議勉強自動化；`specs/std.html#automation` 章節列出完整覆蓋狀態。
- AI 條件式案例（Prompt Injection、資料洩漏、模型中斷等）在產品真正導入 LLM、RAG 或模型 API 前，STD 只連結 STP 既有案例，不新增、不假造可執行結果。

## 原始第一版不包含（歷史基準）

- OCR。
- PDF 轉圖片或 PDF 文字擷取。PDF 轉圖片已於 2026-07-29 後續新增；PDF 文字擷取仍未加入。
- PDF 頁面縮圖。
- PDF 加密／解密。
- PDF.js、Tesseract Worker、WASM 或 OCR 語言模型。現已為 PDF 轉圖片內嵌 PDF.js 與其 Worker；Tesseract、OCR WASM 與語言模型仍未加入。
- Service Worker 或 PWA。

## 單一 HTML 架構

最終使用者交付物為：

```text
index.html
```

頁面以 Hash 切換工作區：

```text
index.html#image
index.html#pdf
index.html#markdown
```

開發時可使用必要的模組化原始碼與建置腳本，但最終 HTML 必須內嵌 CSS、JavaScript 與固定版本依賴，不得在執行時下載外部資源。

## 技術選型

| 技術 | 用途 |
| :--- | :--- |
| HTML5 Canvas | 圖片轉換、縮放及壓縮 |
| jsPDF | 圖片合併成 PDF |
| pdf-lib | PDF 合併及拆分 |
| PDF.js | PDF 頁面讀取與 Canvas 渲染 |
| JSZip | 批次圖片及拆分 PDF 打包 |
| marked | Markdown 解析 |
| DOMPurify | Markdown HTML 安全清理 |

## 使用方式

完成實作後可直接雙擊 `index.html`，或將它放到 GitHub Pages。所有操作都在目前瀏覽器分頁中完成。頁面本身的 header／footer 也提供 PRD／SRS／SDD／STP／STD／STR 六份文件連結，並有「下載此頁面」按鈕可產生不含這些連結、可離線單獨使用的自包含版本。

- GitHub 儲存庫（公開）：<https://github.com/lushinshang/pdftools>
- GitHub Pages 線上版：<https://lushinshang.github.io/pdftools/>
- 規格與測試文件線上版：<https://lushinshang.github.io/pdftools/specs/std.html>（其餘 PRD／SRS／SDD／STP／STR 同目錄）

## 已知限制

- 瀏覽器記憶體會限制可處理的檔案大小與頁數。
- 圖片「壓縮至 1 MB 以下」的實際上限是 1,048,576 bytes；輸出可能改為 JPG／WebP 或縮小解析度。若瀏覽器無法編碼或最低安全尺寸仍未達標，工具會明確顯示失敗而不提供錯誤宣稱。
- 上游 pdf-lib 不支援加密 PDF；第一版會拒絕並顯示錯誤。
- PDF 轉圖片是點陣化輸出，不保留可選取文字、向量圖或互動表單；倍率越高，所需記憶體與處理時間越多。
- PDF 轉圖片會逐頁渲染並清理 Canvas，但多頁 ZIP 在完成打包前仍需保留各頁 Blob，實際上限受瀏覽器與裝置記憶體限制。
- PDF 圖片化壓縮會把每頁重建為白底 JPG：文字可能無法選取或搜尋，連結、表單、註解、附件、書籤、數位簽章與無障礙結構不保留，且輸出不保證一定較小。
- PDF 圖片化壓縮會逐頁釋放 Canvas，但 jsPDF 在輸出前仍需保留已嵌入的圖片資料；大型多頁文件仍可能受瀏覽器記憶體限制。
- PDF Metadata 功能已於 2026-07-29 依實際使用需求移除。
- Markdown 轉 PDF 使用瀏覽器列印，輸出檔案會由瀏覽器直接下載或儲存。
- 第一版不顯示 PDF 頁面縮圖。

## 開發流程

每個需求依序經過：

```text
提案 → 實作 → 歸檔
```

- 提案：建立 `sdd/<短名稱>/proposal.md` 與 `tasks.md`，等待使用者確認。
- 實作：由上到下逐條完成任務，驗證後才勾選。
- 歸檔：使用者驗收後，移至 `sdd/archive/YYYY-MM-DD-<短名稱>/`。

目前規格：

- 初始工具箱：[proposal.md](sdd/unified-document-tools/proposal.md)、[tasks.md](sdd/unified-document-tools/tasks.md)
- PDF 工具精簡（已歸檔）：[proposal.md](sdd/archive/2026-07-29-simplify-pdf-tools/proposal.md)、[tasks.md](sdd/archive/2026-07-29-simplify-pdf-tools/tasks.md)
- 圖片壓縮至 1 MB 以下（已歸檔）：[proposal.md](sdd/archive/2026-07-29-compress-images-under-1mb/proposal.md)、[tasks.md](sdd/archive/2026-07-29-compress-images-under-1mb/tasks.md)
- PDF 轉 JPG／PNG（已歸檔）：[proposal.md](sdd/archive/2026-07-29-pdf-to-images/proposal.md)、[tasks.md](sdd/archive/2026-07-29-pdf-to-images/tasks.md)
- PDF 圖片化壓縮（已歸檔）：[proposal.md](sdd/archive/2026-07-29-compress-pdf/proposal.md)、[tasks.md](sdd/archive/2026-07-29-compress-pdf/tasks.md)
- PRD／SRS／SDD 互相追溯文件（已歸檔）：[proposal.md](sdd/archive/2026-07-29-create-linked-spec-docs/proposal.md)、[tasks.md](sdd/archive/2026-07-29-create-linked-spec-docs/tasks.md)
- 軟體測試計畫書 STP（已歸檔）：[proposal.md](sdd/archive/2026-07-29-create-software-test-plan/proposal.md)、[tasks.md](sdd/archive/2026-07-29-create-software-test-plan/tasks.md)
- 軟體測試設計與案例規格書 STD（已歸檔）：[proposal.md](sdd/archive/2026-07-29-create-std/proposal.md)、[tasks.md](sdd/archive/2026-07-29-create-std/tasks.md)、[inventory.md](sdd/archive/2026-07-29-create-std/inventory.md)
- STD 待自動化案例補齊（已歸檔）：[proposal.md](sdd/archive/2026-07-29-create-std-fixes/proposal.md)、[tasks.md](sdd/archive/2026-07-29-create-std-fixes/tasks.md)、[findings.md](sdd/archive/2026-07-29-create-std-fixes/findings.md)
- STD findings 處理：圖片 magic bytes 驗證與 CSP／DOMPurify 規格文字修正（已歸檔）：[proposal.md](sdd/archive/2026-07-29-resolve-std-findings/proposal.md)、[tasks.md](sdd/archive/2026-07-29-resolve-std-findings/tasks.md)
- 軟體測試報告 STR（已歸檔）：[proposal.md](sdd/archive/2026-07-29-create-str/proposal.md)、[tasks.md](sdd/archive/2026-07-29-create-str/tasks.md)
- 主頁改名 index.html、加入規格文件連結與離線下載按鈕（已歸檔）：[proposal.md](sdd/archive/2026-07-29-rename-index-doc-links/proposal.md)、[tasks.md](sdd/archive/2026-07-29-rename-index-doc-links/tasks.md)
- readme.md 與六份規格文件語氣潤飾（已歸檔）：[proposal.md](sdd/archive/2026-07-29-polish-docs-tone/proposal.md)、[tasks.md](sdd/archive/2026-07-29-polish-docs-tone/tasks.md)

## 驗收方式

- 直接雙擊開啟並測試三個工作區。
- 斷網後確認沒有任何外部請求。
- 驗證圖片實際 MIME、PDF 合併頁數／順序及拆分範圍。
- 驗證圖片 1 MiB 上限、原尺寸優先、必要時縮圖、透明 PNG 的 JPG 背景色、部分失敗批次及達標 ZIP。
- 驗證 Markdown 中的危險 HTML 不會執行。
- 驗證損壞檔案、錯誤格式及加密 PDF 會顯示明確錯誤。
- 驗證 PDF 轉 JPG／PNG 的全頁、選頁、補零檔名、旋轉、JPG 白底、逐頁進度、ZIP 與 Worker 清理。
- 驗證 PDF 圖片化壓縮的三種預設、常駐警告與確認門檻、混合頁面尺寸、確實縮小及未縮小結果、下載、錯誤處理與 Worker 清理。
- 驗證 GitHub Pages 子路徑可正常使用。

## 變更紀錄

### 2026-07-29

- 新增第一版專案規劃、隱私原則、功能範圍、限制及 AI 維護規範。
- 建立 `unified-document-tools` SDD，準備依任務清單逐步實作單一 HTML。
- 新增 `document-tools.html` 共用骨架，包含三工作區切換、響應式版面、狀態列及清除工作區事件。
- 新增固定版本的本機套件設定，供開發期間載入並於最終步驟內嵌至單一 HTML。
- 完成圖片工作區的 PNG／JPG／WebP 多檔載入、拖放預覽、Canvas 格式轉換、等比縮放、品質與 JPG 背景色設定，以及單張下載與批次 ZIP；暫以本機 JSZip 載入，待最終建置再內嵌。
- 完成圖片清單的原生拖放排序與可存取的上移／下移控制，並加入 A4、Letter、依圖片尺寸、方向、邊界、符合頁面／填滿頁面的圖片轉 PDF 下載；暫以本機 jsPDF 載入，待最終建置再內嵌。
- 完成 PDF 工作區的未加密 PDF 多檔選取與拖放、格式及頁數檢查、檔案排序、依序合併與下載；損壞或加密檔會顯示明確錯誤，暫以本機 pdf-lib 載入，待最終建置再內嵌。
- 完成 PDF 頁碼範圍解析與拆分輸出，可將選頁合成單一 PDF，或將每頁、多個逗號分組結果打包 ZIP 下載；所有範圍會先檢查格式、順序及來源頁數。
- 完成 PDF Document Info Metadata 的讀取、修改、真正清除、重新載入驗證及下載，支援 Title、Author、Subject、Keywords、Creator、Producer 與建立／修改日期；圖片轉 PDF 結果可直接帶入 Metadata 工作區，無須重新選檔。
- 完成 Markdown 檔案載入、編輯、下載儲存、安全即時預覽、完整 HTML 匯出與瀏覽器列印／另存 PDF；開發階段固定使用 marked 16.4.1 與 DOMPurify 3.4.12 本機套件，並驗證 script、事件屬性及 `javascript:` URL 會從預覽與匯出內容移除。
- 完成最終單檔離線建置：新增可重現的 `scripts/embed-dependencies.mjs` 與 `npm run build:single`，把 JSZip 3.10.1、jsPDF 4.2.1、pdf-lib 1.17.1、marked 16.4.1、DOMPurify 3.4.12 內嵌至 `document-tools.html`；同時加入禁止連線的 CSP、Markdown 資源標籤白名單、分工作區暫存網址釋放及 Canvas 例外清理。
- 依 `simplify-pdf-tools` 決策精簡 PDF 工作區：合併改為至少需要兩個 PDF，拆分頁碼提供即時上限與格式提示，並移除 PDF Metadata 及圖片 PDF 的 Metadata 交接；原始實作紀錄保留於上述歷史條目。
- `simplify-pdf-tools` 已完成驗收並歸檔至 `sdd/archive/2026-07-29-simplify-pdf-tools/`，README 規格連結同步更新為歸檔位置。
- 在 `backup/2026-07-29-before-new-features/` 建立新功能實作前備份；HTML、README、討論紀錄、套件檔、建置腳本與 SDD 均已保存，主要檔案 SHA-256 與備份來源一致。
- 完成 `compress-images-under-1mb`：加入獨立的 1 MiB 自動壓縮、原檔達標直接保留、原尺寸格式／品質嘗試、必要時等比例縮圖、實際 MIME 核對、單張下載、達標 ZIP、逐項結果與失敗訊息。
- 新增 `qa/image-under-1mb.browser.mjs` 與 `qa/image_under_1mb_browser.py` 本機 Chrome 驗證；涵蓋 PNG、JPG、WebP、透明背景色、原尺寸與縮圖、單張與 ZIP、批次部分失敗、損壞圖片、清除工作區及外部請求稽核。
- 重新內嵌五個固定版本套件；最終 HTML 為 1,221,134 bytes，SHA-256 為 `ecfb7bd5f0b0d2ef54f1308ba1fd1e530a05baed9db5aee647973ae9465afa3f`，靜態檢查及本機 Chrome 測試均未發現外部請求。
- `compress-images-under-1mb` 完成使用者驗收並歸檔至 `sdd/archive/2026-07-29-compress-images-under-1mb/`；README 規格連結已同步改為歸檔位置。
- 完成 `pdf-to-images` 實作：在既有 PDF 清單加入選頁轉 JPG／PNG、1×～3× 倍率、JPG 品質、單頁下載、多頁補零檔名 ZIP 與逐頁進度。
- 鎖定並內嵌 PDF.js 6.1.200 與 classic Worker；CSP 只新增 `worker-src blob:`，`connect-src` 維持 `'none'`，直接 `file://` 執行不需 CDN 或外部檔案。
- 新增 `qa/pdfjs-embed.browser.mjs` 與 `qa/pdfjs_embed_browser.py`；Chrome 驗證 JPG、PNG、旋轉、超界、損壞、加密、24 頁 PDF、中途清除、合併與拆分回歸，活動 Worker 與 Blob URL 最終均為 0。
- 最終 `document-tools.html` 為 3,260,078 bytes，SHA-256 為 `3121f8f6dc211d29db1855639acc8f06d4ecbb7fc584974b6cab648d6b6745c4`；連續兩次建置結果一致，production dependency 離線稽核為 0 個已知漏洞。
- `pdf-to-images` 完成使用者驗收並歸檔至 `sdd/archive/2026-07-29-pdf-to-images/`；README 規格連結同步更新為歸檔位置。
- 完成 `compress-pdf`：重用內嵌 PDF.js 逐頁渲染，以白底 JPG 及原始頁面尺寸／方向重建 PDF，並提供清晰、平衡、較小三種固定預設。
- PDF 壓縮區塊常駐顯示圖片化限制；使用者必須確認已保留原始 PDF 才能執行，更換來源、清除或重新載入時會重設確認。
- 壓縮結果顯示來源／輸出大小、比例、頁數與圖片化提醒；輸出沒有變小時改用中性提示並明列「輸出未縮小」，不宣稱壓縮成功。
- 新增 `qa/pdf-compress.browser.mjs` 與 `qa/pdf_compress_browser.py`；驗證掃描型、文字型、混合頁面、三種預設、12 頁文件、損壞／加密／零頁 PDF、輸出變大及記憶體不足。
- PDF 轉圖片、合併、拆分及圖片 1 MiB 功能完成回歸；所有 Chrome 測試的頁面錯誤與外部 HTTP／HTTPS 請求均為 0。
- 連續兩次建置的 `document-tools.html` 均為 3,276,670 bytes，SHA-256 為 `31f6cdcee7cf446813dd5966fbc6829ab819a7a56e549b183a33d938f6ac8959`；production dependency 離線稽核為 0 個已知漏洞。
- `compress-pdf` 完成使用者驗收並歸檔至 `sdd/archive/2026-07-29-compress-pdf/`；README 規格連結同步更新為歸檔位置。
- 歸檔後同步 README 與 `discuss.md`：將功能區標示為目前狀態，補充所有後續 SDD 已歸檔、目前沒有進行中的新功能，以及尚未核准開發的功能範圍。
- 完成 `create-linked-spec-docs` 實作：新增可離線閱讀且互相連結的 `specs/prd.html`、`specs/srs.html` 與 `specs/sdd.html`，涵蓋 23 條現行需求及 7 條歷史／非範圍狀態。
- 建立固定的 PRD → SRS → SDD → TEST 追溯 ID、共同術語與來源判定規則；Metadata 標示為已移除，OCR、文字擷取、縮圖、加密／解密及 PWA 不誤列為目前功能。
- 新增 `scripts/build-spec-docs.mjs` 與 `qa/spec-docs.browser.mjs`；三份文件的重複 ID、失效連結、外部資源、外部請求及頁面錯誤均為 0，並通過 `file://` 與 GitHub Pages 多層子路徑導覽。
- PRD、SRS、SDD 各完成桌面與手機首屏及代表內容視覺檢查，共 12 張 QA 截圖保存在 `qa/spec-docs/`；本次沒有修改 `document-tools.html`。
- 本次依使用者要求採多 subagent 分工：分別分析 PRD、SRS 與 SDD，再由主代理統整追溯、跨文件連結、版面及最終驗證。
- `create-linked-spec-docs` 完成使用者驗收並歸檔至 `sdd/archive/2026-07-29-create-linked-spec-docs/`；README 的現況與規格連結同步更新為歸檔位置。
- 完成 `create-software-test-plan` 實作：新增 standalone `specs/stp.html`，把 23 條現行需求延伸為可執行的功能、資安、隱私、效能、相容性、錯誤復原與放行策略。
- STP 依 2026-07-29 基準採 ISO/IEC/IEEE 29119-2／3、ISO/IEC TR 29119-11、NIST AI RMF／AI 600-1、OWASP Top 10:2025／LLM 2025／ASVS 5.0.0、MITRE ATT&CK v19／ATLAS；Ragas／TruLens 僅列評估概念。
- 現行產品沒有 LLM、RAG、模型 API 或 Failover；AI 部分明列為條件式 N/A，但已提供模型參數矩陣、Golden Dataset、RAG Triad、幻覺／一致性、Prompt Injection、資料洩漏、有害內容、TTFT、Rate Limiting 與備援方法。
- 新增統計式 Pass／Fail 與 Exit Criteria，要求揭露樣本量與 95% CI；建立 3 個 AI 指定案例及 3 個現行產品案例，不以「Bug 數為零」作為唯一放行標準。
- 新增 `qa/stp.browser.mjs` 與 `qa/stp_browser.py`；23 條追溯、10 個官方參考連結、47 個 ID、跨文件連結、原始／子路徑導覽、外部請求及頁面錯誤均通過，6 張桌面／手機截圖保存在 `qa/stp/`。
- 本次沒有修改 `document-tools.html`、`specs/prd.html`、`specs/srs.html` 或 `specs/sdd.html`。
- `create-software-test-plan` 完成使用者驗收並歸檔至 `sdd/archive/2026-07-29-create-software-test-plan/`；README 規格連結及 STP 文件狀態同步更新。
- 補充 SSDLC 測試文件決策：STP 管理「為何、測什麼、如何治理與何時放行」，STD 負責「每項案例用什麼資料、步驟與 oracle 執行」；本專案建議後續建立 STD-lite，但目前尚未提案或排程。
- 完成 `rename-index-doc-links`：`document-tools.html` 改名為 `index.html`（讓 GitHub Pages 根網址可直接開啟），頁面加入連到 `specs/prd.html`、`srs.html`、`sdd.html`、`stp.html`、`std.html`、`str.html` 六份規格文件的連結（header 徽章＋footer 區塊），並新增「下載此頁面」按鈕，下載時動態移除文件連結區塊，產生自包含的離線版本。
- 參考 `lushinshang/img-to-png` 曾出現的 addEventListener-對-null 錯誤（下載按鈕與被移除元素共用 class，導致下載版整支腳本監聽器全數失效），本次刻意讓下載按鈕使用獨立 class、不共用 `.doc-links-removable`，並以真實瀏覽器離線回歸測試（全新不含 `specs/` 資料夾的暫存目錄、`file://` 重新載入）驗證 0 個 page error 且上傳功能正常，避免重蹈覆轍。
- 過程中意外發現並修復兩個與本任務無關的既有問題：`scripts/build-spec-docs.mjs`（SRS／SDD 產生器）與現行 `specs/srs.html`／`specs/sdd.html` 內容已漂移（先前 `resolve-std-findings` 手動修改文件但未同步回產生器）；`qa/spec-docs.browser.mjs` 有一個 `create-linked-spec-docs` 歸檔後未更新的殘留路徑，導致該腳本自歸檔後即無法執行。
- `rename-index-doc-links` 完成使用者驗收並歸檔至 `sdd/archive/2026-07-29-rename-index-doc-links/`；README 規格連結同步更新為歸檔位置。
- 完成 `polish-docs-tone`：`readme.md` 標題下加入 3 句吸睛簡短介紹；通讀 `readme.md` 與六份規格文件，於 `specs/srs.html` 的 `SRS-FR-COM-001` 修正「分頁」與「工作區」被當同義詞混用之處，統一為「工作區」，並同步修改 `scripts/build-spec-docs.mjs` 對應資料結構避免產生器漂移；其餘文件通讀後文字已通順一致，未做改動。
- `polish-docs-tone` 完成使用者驗收並歸檔至 `sdd/archive/2026-07-29-polish-docs-tone/`；README 規格連結同步更新為歸檔位置。
- 六份規格文件頂端導覽構型統一（已歸檔）：[proposal.md](sdd/archive/2026-07-30-unify-spec-nav-style/proposal.md)、[tasks.md](sdd/archive/2026-07-30-unify-spec-nav-style/tasks.md)
- 應使用者要求，補充開頭簡介內容：加入具體功能清單（圖片轉換／縮放／1 MB 壓縮、PDF 合併／拆分／轉圖／圖片化壓縮、Markdown 編輯／預覽／匯出）、單一離線檔案的特別之處，以及 GitHub Pages 線上網址。
- 修正 `specs/prd.html`／`srs.html`／`sdd.html` 文件導覽列缺少 STP／STD／STR 連結的問題：這三份文件在 STP/STD/STR 陸續加入後未回頭補上連結，導致從 PRD/SRS/SDD 頁面無法直接跳到 STP/STD/STR。已在 `prd.html` 與 `scripts/build-spec-docs.mjs`（`srs.html`／`sdd.html` 產生器）補齊六份文件互連；重新產生後全部 14 支 QA 腳本 exit 0，`spec-docs` 追溯與連結數量不變。
- 應使用者要求盤查全專案隱私資料：`qa/*_browser.py` 裡的 `/Users/` 只是斷言頁面內容不含本機路徑的防護檢查，非洩漏，不動；已內嵌套件授權標頭裡的第三方作者 email 屬開源授權附帶資訊，非使用者隱私，不動；唯一真正洩漏是 `sdd/archive/2026-07-29-rename-index-doc-links/HANDOFF.md`、`HANDOFF_PROMPT.md` 兩份 AI 交接筆記裡寫死的本機使用者名稱與目錄路徑，已改為通用寫法，內容原意不變。
- 應使用者要求，在開頭簡介後補上一句參考來源說明：本專案功能構想參考自 [jasoncheng7115/jt-doc-tools](https://github.com/jasoncheng7115/jt-doc-tools)，實作為獨立重寫。

### 2026-07-30

- 完成 `unify-spec-nav-style`：使用者發現六份規格文件頂端導覽構型不一致（`prd/srs/sdd` 藍色系全名連結 vs `stp/std/str` 紫色系短碼連結），確認後把 `stp.html`／`std.html`／`str.html` 的 `<nav class="doc-nav">`（aria-label、品牌元素、doc-links 全名連結、六份互連）與對應 CSS 配色統一為 `prd/srs/sdd` 現有風格；範圍刻意排除內文其他視覺元件（如 STP/STD 特有的四態徽章系統，A 組沒有對應設計）。
- 同步修改 `qa/std_browser.py`、`qa/stp_browser.py` 依賴舊 aria-label／連結文字的既有斷言；過程中發現並修復兩個因新增連結而浮現的既有限制：`DOCUMENT_NAMES` 未涵蓋全部六份文件、手機版導覽因全名連結換行撐高超過既有高度門檻（已改採與 A 組一致的水平捲動）。
- 全部 14 支 QA 腳本重跑 exit 0；獨立驗收（fresh agent 實際瀏覽器渲染核對）確認 `aria-current` 連結背景色為 `#2457a7`（非原紫色），`prd/srs/sdd` 三檔案未被誤動。
- `unify-spec-nav-style` 完成使用者驗收並歸檔至 `sdd/archive/2026-07-30-unify-spec-nav-style/`；README 規格連結同步更新為歸檔位置。
