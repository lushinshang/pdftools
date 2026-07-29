# Document Tools — 單一 HTML 離線文件工具箱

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

建立一個可直接雙擊開啟、可放到 GitHub Pages、完全在瀏覽器本機處理檔案的 `document-tools.html`。第一版整合圖片、PDF 頁面與 Markdown 三個工作區。

## 隱私原則

- 不設後端，不上傳使用者檔案。
- 不使用 CDN、遠端 API、遙測或廣告。
- 必要套件固定版本並內嵌於最終 HTML。
- 檔案只存在當次頁面記憶體；清除工作區時釋放暫存下載網址及大型物件。

## 第一版功能

### 圖片工具

- PNG、JPG／JPEG、WebP 格式轉換。
- 調整尺寸、維持長寬比、品質與背景色。
- 圖片壓縮、單張下載、批次 ZIP。
- 多張圖片排序後轉成 PDF。

### PDF 頁面工具

- 兩個以上未加密 PDF 排序與合併。
- 頁碼範圍即時驗證、選頁合成、每頁分檔及多範圍 ZIP。

### Markdown 工具

- 載入、編輯與儲存 Markdown。
- 經安全清理的即時 HTML 預覽。
- 匯出 HTML。
- 使用瀏覽器列印／另存 PDF。

## 第一版不包含

- OCR。
- PDF 轉圖片或 PDF 文字擷取。
- PDF 頁面縮圖。
- PDF 加密／解密。
- PDF.js、Tesseract Worker、WASM 或 OCR 語言模型。
- Service Worker 或 PWA。

## 單一 HTML 架構

最終使用者交付物為：

```text
document-tools.html
```

頁面以 Hash 切換工作區：

```text
document-tools.html#image
document-tools.html#pdf
document-tools.html#markdown
```

開發時可使用必要的模組化原始碼與建置腳本，但最終 HTML 必須內嵌 CSS、JavaScript 與固定版本依賴，不得在執行時下載外部資源。

## 技術選型

| 技術 | 用途 |
| :--- | :--- |
| HTML5 Canvas | 圖片轉換、縮放及壓縮 |
| jsPDF | 圖片合併成 PDF |
| pdf-lib | PDF 合併及拆分 |
| JSZip | 批次圖片及拆分 PDF 打包 |
| marked | Markdown 解析 |
| DOMPurify | Markdown HTML 安全清理 |

## 使用方式

完成實作後可直接雙擊 `document-tools.html`，或將它放到 GitHub Pages。所有操作都在目前瀏覽器分頁中完成。

## 已知限制

- 瀏覽器記憶體會限制可處理的檔案大小與頁數。
- 上游 pdf-lib 不支援加密 PDF；第一版會拒絕並顯示錯誤。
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

## 驗收方式

- 直接雙擊開啟並測試三個工作區。
- 斷網後確認沒有任何外部請求。
- 驗證圖片實際 MIME、PDF 合併頁數／順序及拆分範圍。
- 驗證 Markdown 中的危險 HTML 不會執行。
- 驗證損壞檔案、錯誤格式及加密 PDF 會顯示明確錯誤。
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
