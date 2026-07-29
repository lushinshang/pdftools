# create-str 任務清單

- **英文短名稱**：`create-str`
- **建立日期**：2026-07-29

## 任務清單

- [x] **STR-T1**：建立 `sdd/create-str/proposal.md`（本次提案）
  - 驗收：proposal.md 存在，說明為什麼做、要改什麼、影響範圍。
  - 實作紀錄：2026-07-29 17:07 建立，已記錄目的、影響範圍與資料完整性原則。

- [x] **STR-T2**：建立 `sdd/create-str/tasks.md`（本清單）
  - 驗收：tasks.md 存在，包含所有任務與驗收條件。
  - 實作紀錄：2026-07-29 17:07 建立本檔。

- [x] **STR-T3**：取得執行環境基線資料
  - 驗收：記錄 Node 版本、Chrome 版本、document-tools.html SHA-256。
  - 實作紀錄：
    - Node: v26.5.0
    - Chrome: 150.0.7871.187
    - SHA-256: `36b40fd69aaa72665f0d5b927b962c2d690d64a5bb9bbf7ac6a9ca708435c9af`（執行 `shasum -a 256 document-tools.html` 取得）

- [x] **STR-T4**：依序實際執行 11 支 QA 腳本並記錄完整輸出
  - 驗收：每支腳本的完整 stdout、exit code、開始時間戳記如實記錄。
  - 實作紀錄：2026-07-29 17:01 至 17:07 執行，全部 11 支 exit code 0（PASS）。
    - pdfjs-embed.browser.mjs：17:01:23 START，exit 0
    - pdf-compress.browser.mjs：17:04:22 START，exit 0
    - std.browser.mjs：17:04:34 START，exit 0
    - std-com.browser.mjs：17:05:03 START，exit 0
    - std-img-convert.browser.mjs：17:05:16 START，exit 0
    - std-img-resize.browser.mjs：17:05:28 START，exit 0
    - std-img-output.browser.mjs：17:05:37 START，exit 0
    - std-img-to-pdf.browser.mjs：17:05:44 START，exit 0
    - std-pdf-split-err.browser.mjs：17:05:54 START，exit 0
    - std-md.browser.mjs：17:06:11 START，exit 0
    - std-nfr.browser.mjs：17:06:40 START，exit 0

- [x] **STR-T5**：建立 `specs/str.html`
  - 驗收：
    1. 沿用 STP/STD 的 indigo 視覺系統。
    2. 頂部導覽含 PRD/SRS/SDD/STP/STD/STR 六個連結，STR 為 `aria-current="page"`。
    3. 文件控制章節記錄執行日期時間、Node、Chrome、SHA-256 及快照聲明。
    4. 11 支腳本各有完整 stdout 引用（逐字，不美化）、exit code、pass/fail。
    5. STD-MD-004-03 與 STD-NFR-COMP-001-03 標示「人工案例，本次未執行」。
    6. 總覽表格列出本次直接追蹤的 39 個 STD Case 的 pass/fail 狀態。
  - 實作紀錄：2026-07-29 17:30 建立，所有數字（SHA-256、版本號、magic bytes、物件尺寸、Case 計數）均原文引用自 STR-T4 各腳本的終端機輸出，未改寫任何數值或訊息。

- [x] **STR-T6**：discuss.md 末端追加本次執行紀錄
  - 驗收：discuss.md 只有新增內容在末端，沒有修改任何既有文字。
  - 實作紀錄：2026-07-29 以 bash `cat >>` append，確認只追加「階段三十：create-str」一節，既有 29 個階段內容未被修改。

- [x] **STR-T7**：readme.md 新增 STR 入口
  - 驗收：readme.md 的規格文件區塊中新增 STR 相對連結；「目前專案狀態」段落更新說明 create-str 已完成。
  - 實作紀錄：2026-07-29 更新完成；規格文件區塊標題改為「PRD／SRS／SDD／STP／STD／STR 規格與測試文件」，加入 STR 連結，目前狀態段落新增 create-str 說明，不修改既有 prd/srs/sdd/stp/std 文件。

## 驗收總結

所有任務完成後，可執行以下指令重跑並比對 str.html 裡的數字：

```bash
node --version
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --version
shasum -a 256 document-tools.html
node qa/pdfjs-embed.browser.mjs
node qa/pdf-compress.browser.mjs
node qa/std.browser.mjs
node qa/std-com.browser.mjs
node qa/std-img-convert.browser.mjs
node qa/std-img-resize.browser.mjs
node qa/std-img-output.browser.mjs
node qa/std-img-to-pdf.browser.mjs
node qa/std-pdf-split-err.browser.mjs
node qa/std-md.browser.mjs
node qa/std-nfr.browser.mjs
node qa/image-under-1mb.browser.mjs
```

pass/fail 結果、關鍵數值（雜湊、版本號、案例計數、物件尺寸、magic bytes）應與 str.html 記錄一致。

- [x] **STR-T8**（事後補充，2026-07-29）：補齊初次執行遺漏的 `image-under-1mb.browser.mjs`
  - 背景：STR-T4 原本要執行 12 支腳本，實際只跑了 11 支，`image-under-1mb.browser.mjs` 被遺漏；使用者發現後獨立重跑該腳本確認可通過，並詢問是否要補進報告，使用者選擇補齊。
  - 驗收：
    1. 實際執行 `node qa/image-under-1mb.browser.mjs`，捕捉完整終端機輸出（原文引用，不改寫）。
    2. `specs/str.html` 新增「腳本 12」區塊，明確標示這是「事後補充執行」、時間戳記與原始 11 支不同批次（17:01～17:08 vs 17:30），不假裝這 12 支是同一批次跑的。
    3. 覆蓋表格與統計數字全面更新：39→42 個直接追蹤 Case、11→12 支腳本、8→9 支 STD 案例腳本；移除「未含腳本（3）」的舊敘述。
    4. STD-IMG-004-01/02/03 三個案例的實測數值（must-downscale.png 2340×2340／1,006,653 bytes／已等比例縮小）與 `specs/std.html` 既有記錄的歷史數值一致，交叉核對無矛盾。
  - 實作紀錄：2026-07-29 17:30 執行腳本並更新 `str.html`；`node -e` 驗證 18 個 id 無重複、div／table 標籤開合平衡、內部錨點（`#s-image-under-1mb`、`std.html#std-img-004`）均存在對應目標；`grep` 全文確認無殘留的「39」「未納入本次」等舊數字或舊敘述。
