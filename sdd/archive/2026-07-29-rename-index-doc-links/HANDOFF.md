# 交接紀錄 — rename-index-doc-links（2026-07-29）

> 給接手的其他 AI／session 看。使用者因額度不足中斷，任務**實作已全部完成**，只差最後的獨立驗收與歸檔。

## 目前狀態（2026-07-29 更新：獨立驗收已完成，結論通過）

- **實作**：9 條任務全部完成，`sdd/rename-index-doc-links/tasks.md` 逐條都有實作紀錄（含實際指令與輸出）。
- **驗收**：**已完成，結論「全部通過」**。
  - 第 1 次派 fresh agent 驗收 → 中途因 session 額度耗盡被中斷，只做到一半，**這個不完整結果不算數，已捨棄**。
  - 第 2 次（agentId `a8eff541f088f7357`）已完整跑完，結論摘要：
    - JS 語法、文件連結（header 徽章＋footer 6 連結）、下載按鈕 class 隔離（只有 `download-page-btn`，未混入 `doc-links-removable`）：通過
    - **下載內容真實離線回歸**（用真實 headless Chromium + Playwright，存到全新不含 `specs/` 的暫存目錄、`file://` 重載）：`pageErrors: 0`，上傳圖片功能正常，未重蹈 img-to-png 的 addEventListener-null 坑 — 通過
    - 產生器漂移修復（`build-spec-docs.mjs` 重跑後 diff 0 差異）：通過
    - 14 支 QA 腳本全部 exit 0：通過
    - `readme.md`／`discuss.md` 歷史紀錄完整、未被誤改：通過
    - 殘留 `document-tools` 字樣：0（通過）
    - `tasks.md` 9 條都 `[x]` 且有實作紀錄：通過
    - **唯一備註（不影響結論）**：下載內容裡有 2 處 `doc-badge`／2 處 `footer-doc-links` 字串殘留，逐一定位後確認只是 CSS selector 規則文字本身（如 `.doc-badge { ... }`），不是 DOM 元素或屬性；元素層級檢查（`<a class="doc-badge`、`id="footer-doc-links"`）確認為 0。
- **歸檔**：**尚未開始**——驗收雖已通過，但這是背景 agent 的自動回報，**不是使用者本人確認**。依規則仍需使用者本人明確說「驗收通過」／「歸檔」才能搬移 `sdd/rename-index-doc-links/` → `sdd/archive/`。
- **git**：尚未 commit、未 push。

## 接手時第一步該做什麼

1. 把上面的驗收結論**轉述給使用者**看過，取得使用者本人明確的「可以歸檔」／「驗收通過」之類的確認（背景 agent 的自動回報不能取代使用者確認）。
2. 使用者確認後：
   - `git mv`／`git add` 相關變更，commit（訊息說明本次改動：rename + 文件連結 + 下載按鈕 + 兩個順便修的既有問題）
   - 補上 `readme.md`「開發流程」目前規格清單裡的 `rename-index-doc-links` 條目
   - 在 `discuss.md` 末端 append 歸檔紀錄
   - 搬 `sdd/rename-index-doc-links/` → `sdd/archive/2026-07-29-rename-index-doc-links/`
   - push 前跟使用者確認一次（push 是「他人可見」的動作，屬於需要每次確認的操作類別）
3. 若使用者想在歸檔前再自己抽查，可用下面「必跑驗證清單」重跑一次，親眼看輸出。

## 必跑驗證清單（照著跑一次就知道現狀是否真的沒問題）

```bash
cd /Users/lanss/projects/2_Practice/tools/pdftools

# 1. JS 語法
node -e "const fs=require('fs'); const html=fs.readFileSync('index.html','utf8'); const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]); scripts.forEach((s,i)=>{try{new Function(s);console.log(i,'OK')}catch(e){console.log(i,'FAIL',e.message)}})"

# 2. 全部 14 支 QA 腳本（最花時間，也最重要）
for f in qa/image-under-1mb.browser.mjs qa/pdfjs-embed.browser.mjs qa/pdf-compress.browser.mjs qa/std.browser.mjs qa/std-com.browser.mjs qa/std-img-convert.browser.mjs qa/std-img-resize.browser.mjs qa/std-img-output.browser.mjs qa/std-img-to-pdf.browser.mjs qa/std-pdf-split-err.browser.mjs qa/std-md.browser.mjs qa/std-nfr.browser.mjs qa/spec-docs.browser.mjs qa/stp.browser.mjs; do
  node "$f" > /tmp/verify-$(basename "$f").log 2>&1; echo "$f: exit $?"
done

# 3. 建置冪等性（確認我加的 header/footer/下載邏輯沒被建置流程動到）
cp index.html /tmp/index-check.html
node scripts/embed-dependencies.mjs
diff /tmp/index-check.html index.html   # 應該 0 差異
rm /tmp/index-check.html

# 4. 產生器漂移修復確認
cp specs/srs.html /tmp/srs-check.html
cp specs/sdd.html /tmp/sdd-check.html
node scripts/build-spec-docs.mjs
diff /tmp/srs-check.html specs/srs.html   # 應該 0 差異
diff /tmp/sdd-check.html specs/sdd.html   # 應該 0 差異
rm /tmp/srs-check.html /tmp/sdd-check.html

# 5. 殘留字樣檢查
grep -rn "document-tools" .github/agents/ qa/*.py   # 應該是空的
```

**還沒做過的驗證**（上一輪 agent 被中斷前排定但未確認完成）：
- 下載按鈕真實瀏覽器回歸：點擊「下載此頁面」→ 攔截下載內容 → 確認不含 `doc-badge`／`footer-doc-links` 字樣但保留 `download-page-btn` 本身 → 把下載內容存到一個**全新、不含 `specs/` 資料夾**的暫存目錄，用 `file://` 重新載入 → 確認 0 個 page error 且上傳圖片功能正常。這是全案風險最高的一項，因為 `lushinshang/img-to-png` 專案第一次做同樣功能時，就是這裡出過真正讓下載版整個工具壞掉的 bug（下載按鈕跟被移除元素共用 class，導致 `addEventListener` 對 null 拋錯）。**我在第 7 條任務實作時已經用臨時 Playwright 腳本驗證過一次、通過**（見 `tasks.md` 第 7 條實作紀錄），但正式的獨立驗收（別人重新驗證一次）還沒完整跑完。

## 這次任務做了什麼（脈絡背景）

參考 `github.com/lushinshang/img-to-png`（同一個 GitHub 帳號的另一個專案）的既有做法，做了三件事：
1. `document-tools.html` 改名為 `index.html`（讓 `https://lushinshang.github.io/pdftools/` 根網址可直接開啟）
2. 頁面加入連到 `specs/*.html`（PRD/SRS/SDD/STP/STD/STR）六份文件的連結（header 徽章＋footer 區塊）
3. 新增「下載此頁面」按鈕，下載時動態移除文件連結區塊，產生自包含離線版本

過程中意外發現並修復了兩個**跟這次任務無關**的既有問題（都有詢問過使用者、使用者同意「順便修」）：
- `scripts/build-spec-docs.mjs`（SRS/SDD 產生器）與現行 `specs/srs.html`／`specs/sdd.html` 內容已經漂移（`resolve-std-findings` 任務手動改過文件但沒同步回產生器）
- `qa/spec-docs.browser.mjs` 有一個 `create-linked-spec-docs` 歸檔後沒更新的殘留路徑，導致這支腳本從歸檔後到現在都跑不動

完整提案、9 條任務逐一的實作紀錄與驗證細節都在 `sdd/rename-index-doc-links/proposal.md` 與 `tasks.md`，接手前建議先讀這兩份。

## 專案的鐵律（任何 AI 接手都要遵守，不是只給我看的）

見 `/Users/lanss/.claude/CLAUDE.md`（全域）與本專案 `readme.md` 開頭「AI 編輯與維護規範」：
- 動手改規格/程式前，先有 `sdd/<短名稱>/proposal.md`＋`tasks.md` 並經使用者確認
- `discuss.md` 嚴格 append-only，只能在末端追加，不能改動既有內容
- 不得刪除既有檔案、需求、功能或歷史紀錄
- 修改後必須實際執行驗證（跑指令看輸出），不接受「應該沒問題」這種推論
- `sdd/archive/*`、`sdd/unified-document-tools/` 都是歷史記錄，不要碰
