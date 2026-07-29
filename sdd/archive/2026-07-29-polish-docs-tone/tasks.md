# 任務：polish-docs-tone

- [x] 1. 盤點：通讀 `readme.md` 與 6 份 `specs/*.html`，列出實際發現的用詞不一致與不通順句子清單（只讀不改），並列出 `qa/*_browser.py` 裡對規格文件做「固定字串比對」的位置（例如 `spec_docs_browser.py` 的 `check_traceability`、`check_links`），確認潤飾時要避開哪些被程式依賴的固定字串
  - 實作紀錄（2026-07-29）：`readme.md` 用詞已算一致，不需大動；發現 `srs.html:67-69` 把「工作區」與「分頁」當同義詞交替使用，讀起來混淆，其餘文件（如 `sdd.html`）已正確區分「分頁＝tab 控制項」與「工作區＝內容面板」。**高風險項**：`qa/std_browser.py`（`required_terms`，5 組固定片語）與 `qa/stp_browser.py`（`required_terms`，19 組固定片語＋6 個案例欄位名稱）對 `std.html`／`stp.html` 全文做精確字串比對，潤飾時絕對不能誤觸這些片語；`spec_docs_browser.py` 對 prd/srs/sdd 只檢查 ID／錨點格式，非自由文字比對，風險較低。
- [x] 2. `readme.md`：在標題與「AI 編輯與維護規範」之間加入 3-5 句吸睛簡短介紹；不動既有章節與「變更紀錄」
  - 實作紀錄（2026-07-29）：加入一段 3 句介紹（單一檔案、核心功能、本機處理賣點、使用門檻），標題與 AI 規範之間；未動任何既有章節或變更紀錄。
- [x] 3. `specs/prd.html`：依第 1 條盤點結果潤飾文字，不動 ID／錨點／CSP／需求判定
  - 實作紀錄（2026-07-29）：通讀全文，文字已通順、用詞一致（「分頁」兩次出現皆正確指瀏覽器分頁，非工作區混用），不需改動，未做任何編輯。
- [x] 4. `specs/srs.html`：潤飾文字；若潤飾內容屬於 `scripts/build-spec-docs.mjs` 產生器管理範圍，同步修改產生器資料結構
  - 實作紀錄（2026-07-29）：修正 `SRS-FR-COM-001` 卡片內「分頁狀態」「切換三個分頁」兩處與「工作區」混用之處，改為統一用「工作區」；同步修改 `scripts/build-spec-docs.mjs` 對應資料結構；重跑 `node scripts/build-spec-docs.mjs`，`git diff specs/srs.html` 只有這 2 處預期差異，`specs/sdd.html` 無差異。其餘段落通讀後用詞已一致，未再更動。
- [x] 5. `specs/sdd.html`：潤飾文字；若潤飾內容屬於產生器管理範圍，同步修改產生器資料結構
  - 實作紀錄（2026-07-29）：通讀全文，`sdd.html` 精確區分「分頁＝tab 控制項」與「工作區＝內容面板」，屬正確的 SDD 層級技術用詞，非不一致，不需改動；其餘技術描述通順、一致，未做任何編輯。
- [x] 6. `specs/stp.html`：潤飾文字，不動 ID／錨點／官方參考連結
  - 實作紀錄（2026-07-29）：通讀全文（694 行），文字專業且一致，未發現需潤飾之處；且此檔含 `qa/stp_browser.py` 的 `required_terms` 精確字串比對（19 組固定片語＋6 個欄位名稱），基於風險考量不做任何編輯。
- [x] 7. `specs/std.html`：潤飾文字，不動 ID／69 個 Test Case 的步驟資料／自動化狀態標示
  - 實作紀錄（2026-07-29）：通讀全文（710 行），「分頁」用法與 `sdd.html` 一致（皆指 tab 控制項或瀏覽器分頁，未與工作區混用），描述通順；且此檔含 `qa/std_browser.py` 的 `required_terms` 精確字串比對（5 組固定片語），基於風險考量不做任何編輯。
- [x] 8. `specs/str.html`：潤飾文字，不動測試結果數據與時間戳記
  - 實作紀錄（2026-07-29）：通讀敘述段落（Section 1-4 開頭說明），文字通順、用詞一致；其餘內容多為腳本終端機原始輸出資料，依報告「原封不動引自 stdout」的聲明不應更動，未做任何編輯。
- [x] 9. 全面回歸驗證：若第 4-5 條有修改產生器，重跑 `node scripts/build-spec-docs.mjs` 並 diff 確認只有預期潤飾差異；重跑全部 14 支 QA 腳本（含 `spec-docs`、`stp`、`std`）確認 exit 0、追溯與連結數量不變
  - 實作紀錄（2026-07-29）：`node scripts/build-spec-docs.mjs` 重跑後 `diff` 比對 `specs/srs.html`／`specs/sdd.html`，均為 0 差異；全部 14 支 QA 腳本（`image-under-1mb`、`pdfjs-embed`、`pdf-compress`、`std`、`std-com`、`std-img-convert`、`std-img-resize`、`std-img-output`、`std-img-to-pdf`、`std-pdf-split-err`、`std-md`、`std-nfr`、`spec-docs`、`stp`）全部 exit 0；`spec-docs` 輸出 `traceRows: 23`、`duplicateIds: 0`、`brokenLinks: 0`；`std` 輸出 `traceRows: 23`、`caseRows: 69`、`done: 67`、`pending: 0`、`manual: 2`，與潤飾前完全一致，無回歸。
- [x] 10. 派 fresh agent 獨立驗收（驗證不自驗）：確認語氣通順、用詞一致、且所有 ID／追溯／QA 腳本行為與潤飾前一致
  - 實作紀錄（2026-07-29）：派 fresh general-purpose agent 獨立驗證，結論「全部通過」。`readme.md` 只新增 2 行介紹、既有內容一字未動；`srs.html` 用詞統一且產生器同步（diff 0 差異）；抽查其餘 5 份文件內容通順無矛盾（agent 另記錄 `sdd.html` 的「分頁」指 ARIA tab 元件、屬既有文字非本次改動，僅供參考不影響判定）；14 支 QA 腳本全部 exit 0；`required_terms` 固定字串清單完整無誤，`qa/std_browser.py`／`qa/stp_browser.py` 本身未被改動。

## 驗收條件

- 情境：當打開 `readme.md`，就能在 5 秒內從標題下方的簡短介紹看懂這是什麼、給誰用、核心賣點是什麼，且既有章節與變更紀錄內容一字不少
- 情境：當通讀 6 份 `specs/*.html`，就不會出現同一概念在不同文件或同文件內前後用詞不一致的情況（例如「工作區」與「分頁」混用指同一件事）
- 情境：當重跑 `scripts/build-spec-docs.mjs` 並 diff `specs/srs.html`／`specs/sdd.html`，就只有這次任務刻意做的潤飾差異，沒有非預期差異
- 情境：當重跑全部 14 支 QA 腳本，就全部 exit code 0，追溯列數／連結數／ID 數與潤飾前完全相同
- 情境：當派 fresh agent 驗收，就能拿到「全部通過」或明確列出的落差清單，而非自我宣稱完成
