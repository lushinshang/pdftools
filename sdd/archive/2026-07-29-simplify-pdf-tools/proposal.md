# simplify-pdf-tools 提案

- 類型：重構
- 日期：2026-07-29

## 為什麼做

目前 PDF 頁面工具在只有一個 PDF 時仍可執行合併，這個操作不具實際意義；拆分雖然已有頁碼上限檢查，但提示只在開始輸出後出現，不夠即時。Metadata 功能目前也不符合實際使用需求，連帶讓 PDF 與圖片工作區顯得複雜。

這次要把 PDF 工作區精簡為「多檔合併」與「單檔拆分」兩項核心功能，讓按鈕狀態與錯誤提示更符合使用情境，並移除不再需要的 Metadata 操作。

## 要改什麼

- PDF 合併必須至少加入兩個 PDF 才能執行。
- 只有一個 PDF 時停用合併按鈕，並顯示至少需要兩個 PDF 的提示。
- PDF 拆分會依目前所選來源 PDF 的總頁數即時檢查頁碼範圍。
- 頁碼格式錯誤、反向或超出總頁數時顯示明確提示、停用輸出，且不產生檔案。
- 保留有效頁碼的選頁合成、每頁分檔、多範圍分檔及 ZIP 下載。
- 從 PDF 工作區移除 Metadata 表單、讀取、修改、清除與下載行為。
- 從圖片工作區移除「編輯 Metadata」按鈕及圖片 PDF 的 Metadata 交接暫存。
- 保留 pdf-lib，供 PDF 合併與拆分使用。
- 重新產生最終單一離線 `document-tools.html`，維持直接雙擊及 GitHub Pages 子路徑可用。
- 在 `readme.md` 與 `discuss.md` 末端追加本次精簡紀錄；既有需求與歷史紀錄不刪除、不改寫。

## 影響範圍

- 修改：`document-tools.html`
- 修改：`readme.md`，更新目前功能說明並追加變更紀錄；保留既有歷史
- 修改：`discuss.md`，僅在檔案末端追加決策紀錄
- 使用：`scripts/embed-dependencies.mjs`，重新內嵌固定版本套件
- 新增：`sdd/simplify-pdf-tools/proposal.md`
- 新增：`sdd/simplify-pdf-tools/tasks.md`
