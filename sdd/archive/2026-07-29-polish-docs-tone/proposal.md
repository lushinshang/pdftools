# 提案：polish-docs-tone

## 為什麼做

使用者要求：`readme.md` 開頭加入吸睛簡短的介紹，並「重整所有文件」（`readme.md` 與 `specs/*.html`），要求「語氣通順，前後文用詞一致」。

目前狀況：`readme.md` 與六份規格文件（PRD/SRS/SDD/STP/STD/STR）是在多次「提案→實作→歸檔」任務中分批寫成，執筆時間點不同、可能有用詞不一致（例如同一概念有時寫「工作區」有時寫「分頁」、「離線」與「本機」交替使用、標點與贅字風格不統一等），且 `readme.md` 目前開頭直接是專案名稱＋AI 編輯規範，沒有給新讀者一眼看懂「這是什麼」的簡短介紹。

## 要改什麼

**範圍限定為純文字語氣潤飾，不改變任何結構、ID、需求內容或功能敘述的實質意義**：

1. `readme.md`：在標題與「AI 編輯與維護規範」之間，加入一段 3-5 句的吸睛簡短介紹（一句話說明這是什麼、給誰用、核心賣點：單一 HTML、離線、不上傳檔案）。不改動既有章節結構與「變更紀錄」歷史段落。
2. `specs/prd.html`、`srs.html`、`sdd.html`、`stp.html`、`std.html`、`str.html`：逐份通讀，修順不通順或贅字的句子，統一以下用詞（以目前多數文件既有用法為準，實際盤點後才定案）：
   - 「工作區」vs「分頁」→ 統一
   - 「離線」vs「本機」→ 依語境保留兩者但避免同一句中混用造成歧義
   - 標點與語氣詞的一致性（例如條列句尾是否加句號）
   - **不改動**：所有 `PRD-FR-*`、`SRS-FR-*`、`SDD-CMP-*`、`STP-*`、`STD-*`、`TEST-*` 等追溯 ID、錨點 `id`、章節標題文字（除非該標題本身有明顯語病）、CSP、需求的「是否要做」判斷、Test Case 的步驟/資料/oracle 實質內容
3. 這 3 份文件（`scripts/build-spec-docs.mjs` 產生 `srs.html`／`sdd.html`）：若潤飾內容落在產生器管理的範圍內，必須同步修改產生器的資料結構，再重新產生比對，避免產生下一次漂移（重蹈先前 `rename-index-doc-links` 任務發現的漂移問題）。

## 影響範圍

- 修改：`readme.md`、`specs/prd.html`、`specs/srs.html`、`specs/sdd.html`、`specs/stp.html`、`specs/std.html`、`specs/str.html`、`scripts/build-spec-docs.mjs`（若 srs/sdd 的潤飾字句落在產生器管理範圍）
- 不修改：`discuss.md`（append-only，本次不追加）、`sdd/archive/` 底下任何歷史紀錄、任何 QA 腳本邏輯、任何追溯 ID 或需求判定
- 風險：規格文件有既有的錨點連結、追溯矩陣與 QA 腳本用文字比對（例如 `check_traceability` 會抓文件內的固定字串），純文字潤飾若不慎動到這些被程式依賴的固定字串會造成 QA 腳本失敗；每次潤飾後都要重跑對應 QA 腳本確認
