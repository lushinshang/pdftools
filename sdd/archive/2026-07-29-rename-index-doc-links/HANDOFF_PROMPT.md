你接手一個已經幾乎完成的任務，專案在 `/Users/lanss/projects/2_Practice/tools/pdftools`（沒有 git repo 初始化在這層要注意，實際是純目錄，git 操作前請自行確認）。

請先讀這一份交接檔，裡面有完整背景、狀態與必跑驗證清單，不要跳過：
`sdd/rename-index-doc-links/HANDOFF.md`

再讀任務的完整實作紀錄（9 條任務、逐條驗證細節）：
`sdd/rename-index-doc-links/proposal.md`
`sdd/rename-index-doc-links/tasks.md`

## 現況一句話總結

任務是「把 document-tools.html 改名 index.html + 加規格文件連結 + 加離線下載按鈕」，實作已完成並自驗證，獨立驗收（背景 agent）也已回報「全部通過」。但那是背景 agent 的自動回報，不是使用者本人確認過的結果——**你不能直接當作最終定論去歸檔**。

## 請你依序做這幾件事

1. **重新抽查驗收結果**：至少挑其中 2-3 項親自重跑一次（`HANDOFF.md` 裡有完整指令），尤其是「下載按鈕真實瀏覽器離線回歸」這項風險最高——因為這個功能直接抄自 `github.com/lushinshang/img-to-png` 曾經真實出過 bug 的地方（下載按鈕跟被移除的文件連結共用同一個 CSS class，導致 `addEventListener` 對已被移除的 null 元素拋錯，讓同一個 `<script>` 區塊裡後面所有的 `addEventListener` 都沒註冊成功，下載版整個工具就壞了）。這個專案的設計是刻意讓下載按鈕 `#download-page-btn` 用自己獨立的 class，不共用 `.doc-links-removable`，理論上不會重蹈覆轍，但務必實際跑一次驗證，不要只看 HANDOFF.md 的描述就相信。
2. 把你重新驗證的結果，用中文（繁體中文台灣用語）簡短回報給我（一般使用者），讓我確認是否可以歸檔。**不要自己決定歸檔**，這步一定要停下來等我明確說「可以」或「驗收通過」。
3. 我確認之後，你才繼續做：
   - git add / commit（尚未做過任何 commit，這批改動都還只在 working tree）
   - 補 `readme.md`「開發流程」目前規格清單裡的 `rename-index-doc-links` 條目
   - 在 `discuss.md` 檔案**最末端 append** 一段歸檔紀錄（`discuss.md` 是 append-only，絕對不能改動或刪除既有內容，只能加在最後）
   - 把 `sdd/rename-index-doc-links/` 整個資料夾搬到 `sdd/archive/2026-07-29-rename-index-doc-links/`
   - push 到 GitHub 前，再跟我確認一次（repo 是 `lushinshang/pdftools`，public，GitHub Pages 已啟用）

## 這個專案的規矩（不是我隨口說的，是專案自己寫在 `readme.md` 開頭與 `~/.claude/CLAUDE.md` 的規範，你必須照做）

- 改規格或程式前要有經使用者確認的 `sdd/<短名稱>/proposal.md` + `tasks.md`（這次已經有了，不用重做）
- 每次修改都要**實際執行驗證**（跑指令、看真實輸出），不接受「應該沒問題」這種純推論式的結論
- 只做使用者要求範圍內的事，自己造成的孤兒 import/變數要清，但既有的 dead code 不要動
- `discuss.md` 嚴格 append-only
- 不能刪除既有檔案、需求或歷史紀錄；改名只在改動當下的敘述段落更新，`readme.md` 裡「## 變更紀錄」這種歷史段落**絕對不能**回頭改成新名字
- 任何看起來像刪除、force push、reset --hard 之類破壞性操作，一律先問我
