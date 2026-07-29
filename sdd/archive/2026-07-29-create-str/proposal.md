# create-str 提案

- **英文短名稱**：`create-str`
- **需求類型**：新功能
- **提案日期**：2026-07-29

## 為什麼做

目前專案已有 PRD、SRS、SDD、STP、STD 五份規格文件，以及 11 支可重跑的 QA 自動化腳本覆蓋 39 個 STD Case ID（另有兩支整合測試腳本驗證 PDF 工作流程）。但缺少一份能記錄「某次實際執行」結果的軟體測試報告（Software Test Report, STR）。

STR 的目的不同於 STP（治理）或 STD（設計）：它是快照文件，記錄特定執行時間點的環境、輸入、輸出與 pass/fail 狀態，讓任何人在未來某個時間點也能獨立重跑並比對數字。

本次是第一次建立 STR，對應 2026-07-29 當日執行所有 11 支 QA 腳本的真實結果。

## 要改什麼

- 新增 `specs/str.html`，作為可直接離線閱讀、可部署到 GitHub Pages 子路徑的 standalone STR。
- STR 沿用 STP／STD 的 indigo 視覺系統（同類型報告性文件）。
- STR 明確記錄：
  - 執行時間戳記（UTC+8）。
  - 執行環境：Node 版本、Chrome 版本、`document-tools.html` 的 SHA-256。
  - 每支腳本：執行指令、exit code、pass/fail、關鍵實測數值（原封不動引用終端機輸出）。
  - 腳本與 STD Case ID 的對應表。
  - 總覽：69 個 Case 中，本次直接追蹤幾個、通過幾個、哪些未執行。
  - STD-MD-004-03 與 STD-NFR-COMP-001-03 明確標示「本次未執行，屬人工案例」。
- STR 不主張「未來的測試都會通過」，只陳述本次實測結果。
- 頂部導覽加入 PRD／SRS／SDD／STP／STD／STR 六個連結。
- 不修改 prd.html、srs.html、sdd.html、stp.html、std.html 的任何內容。
- 更新 readme.md 的 STR 入口，並在 discuss.md 末端追加本次執行紀錄。

## 影響範圍

### 新增

- `specs/str.html`
- `sdd/create-str/proposal.md`（本檔）
- `sdd/create-str/tasks.md`

### 修改

- `readme.md`：新增 STR 入口、更新目前專案狀態與變更紀錄。
- `discuss.md`：只在末端追加本次 STR 執行紀錄。

### 不修改

- `document-tools.html` 及其現有功能。
- `specs/prd.html`、`specs/srs.html`、`specs/sdd.html`、`specs/stp.html`、`specs/std.html` 的任何內容或導覽。
- 已歸檔的 SDD 及既有 QA 腳本。

## 資料完整性原則

- STR 裡的所有數字、雜湊、訊息文字，只能來自當次實際終端機輸出，不得編造或改寫。
- 腳本 exit code 如實記錄；若有失敗，如實列出錯誤訊息，不重跑到過為止。
- pdfjs-embed.browser.mjs 與 pdf-compress.browser.mjs 是整合測試，不含顯式 STD Case ID，STR 中如實說明其功能驗證範圍與限制。
