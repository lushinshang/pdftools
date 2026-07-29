# create-software-test-plan 任務

- [x] 1. 盤點 PRD、SRS、SDD、共同追溯基準與現有 QA，建立 STP 適用性表、風險清冊及 `PRD/SRS/SDD → STP → TEST` 對照。
- [x] 2. 核對 ISO/IEC TR 29119-11、NIST AI RMF／AI 600-1、OWASP Top 10／LLM／ASVS、MITRE ATT&CK／ATLAS 的正式版本、用途與基準日期。
- [x] 3. 建立 `specs/stp.html` 骨架與文件控制，完成測試範圍、目標、參考文件、角色責任、測試層級及適用／不適用聲明。
- [x] 4. 完成傳統功能、非功能、資安、隱私、相容性、效能、錯誤復原、測試資料、環境與瀏覽器矩陣，逐項連回現有規格 ID。
- [x] 5. 完成 AI 條件式測試策略與矩陣，涵蓋模型參數控制、Golden Dataset、RAG 三元組、幻覺／不確定性／一致性、Prompt Injection、資料洩漏、有害內容、TTFT、Rate Limiting 與 Failover。
- [x] 6. 完成統計式 Pass/Fail、暫停／恢復與 Exit Criteria，並建立至少三個指定 AI 風險及現行產品代表案例的可執行測試個案表。
- [x] 7. 新增並執行 STP 靜態與 Chrome QA，驗證 HTML、ID、跨文件連結、零外部請求、GitHub Pages 子路徑，以及桌面／手機可讀性與截圖。
- [x] 8. 更新 README 的 STP 入口與變更紀錄，並在 `discuss.md` 末端追加來源、標準版本、適用性、測試門檻及驗證紀錄。

## 驗收條件

- 情境：當使用者直接開啟 `specs/stp.html`，不需要建置、CDN 或網路即可閱讀完整 STP。
- 情境：當使用者查看測試範圍，能清楚區分目前可執行的傳統測試，以及導入 LLM／RAG／模型 API 後才啟用的 AI 原生測試。
- 情境：當 STP 提到 AI 時，會明確說明現行產品沒有 AI 元件，不會把 Prompt Injection、RAG、TTFT 或 Failover 誤寫成現況或既有測試成果。
- 情境：當使用者查看 References，能看到標準的正式名稱、採用版本、基準日期、用途與官方來源；正在修訂或持續更新的標準會被標示。
- 情境：當使用者查看測試環境矩陣，能找到目前的瀏覽器、裝置、離線／GitHub Pages、檔案資料集配置，以及 AI 啟用後的模型版本、Temperature、Top-P、Seed、RAG 語料版本和重複抽樣方法。
- 情境：當使用者查看測試策略，能依步驟建立 Golden Dataset、測量 groundedness／faithfulness、context relevance、answer relevance、幻覺率、一致性、TTFT、限流與故障切換。
- 情境：當使用者查看安全策略，能把現行 Web／Markdown／供應鏈風險對應 OWASP、ASVS 與 ATT&CK，並把 AI 對抗風險對應 OWASP LLM 與 MITRE ATLAS。
- 情境：當使用者查看通過條件，看到的是有母體、樣本、重複次數及信賴區間的統計門檻，並清楚區分關鍵零容忍事件，不只以 Bug 數量判斷。
- 情境：當使用者查看核心測試個案，至少能找到提示詞注入、敏感資料洩漏、模型 API 中斷備援三個表格案例，每個都有前置條件、步驟、輸入、預期結果、證據與對應標準。
- 情境：當使用者從 STP 點擊需求或設計連結，會到達正確 PRD、SRS、SDD 錨點；部署至 GitHub Pages 子路徑時也不依賴網站根目錄。
- 情境：當以桌面或手機閱讀 STP，長表格只在表格容器內捲動，正文沒有非預期水平溢位，導覽、文字與狀態標籤不重疊。
- 情境：當斷網以 `file://` 開啟 STP，沒有外部 HTTP／HTTPS 請求、遠端字型、遙測或檔案上傳。
- 情境：當回顧本次修改，README 可找到 STP 入口，`discuss.md` 既有內容未改且新內容只追加在末端，`document-tools.html` 與既有三份規格 HTML 未被修改。

## 實作紀錄

### 第 1 條（2026-07-29）

- 新增 `test-basis.md`，記錄 7 類適用性判定、14 項現行／AI 條件式風險、8 個 AI 策略 ID 與證據邊界。
- 23 條現行 PRD／SRS 均已對應主要 SDD、穩定 STP 策略 ID 與既有 TEST 證據。
- 明確區分現行瀏覽器工具與尚不存在的 LLM、RAG、模型 API、推論效能及 Failover，AI 案例只列條件式設計，不登錄為已通過。

### 第 2 條（2026-07-29）

- 新增 `standards-baseline.md`，逐項記錄正式名稱、版本狀態、STP 用途、適用性、官方來源與 2026-07-29 查核日期。
- 校正 AI 測試文件為 `ISO/IEC TR 29119-11:2020`；另以 ISO/IEC/IEEE 29119-2:2021 與 29119-3:2021 作為測試流程及文件基準。
- 採用 NIST AI RMF 1.0、NIST AI 600-1、OWASP Top 10:2025、OWASP LLM 2025、ASVS 5.0.0、ATT&CK v19 系列及 ATLAS living knowledge base，並記錄正在修訂／持續更新的狀態。
- Ragas 與 TruLens 僅列為 RAG 品質評估概念，不誤稱為國際標準；STP 將採 context relevance、groundedness／faithfulness、answer relevance 三項分開評估。

### 第 3 條（2026-07-29）

- 新增 standalone `specs/stp.html`，內嵌響應式樣式與禁止連線的 CSP，頂部以相對路徑連回 PRD、SRS、SDD。
- 完成文件控制、測試基準、傳統／AI 雙層範圍、三項目標、10 項正式參考基準、四類角色責任與四層測試流程。
- 首屏及範圍章節明確說明現行產品沒有 LLM、RAG、模型 API 或 Failover；AI 內容標為條件式 N/A，不登錄為現況。
- HTML parser 通過，11 個既有 ID 無重複；後續章節已保留穩定 anchor，等待逐條填入策略、門檻與案例。

### 第 4 條（2026-07-29）

- STP 新增 7 組現行執行環境、4 類測試資料與重現性／隔離規則；已執行、部分驗證及待人工環境分開標示。
- 完成圖片、PDF、Markdown、工作區、錯誤復原、資源、離線、相容性與可重現建置策略，使用等價分割、邊界值、決策表、狀態轉移、Pairwise 與探索式測試。
- 資安策略對應 OWASP Top 10、ASVS 與 ATT&CK，涵蓋 Markdown 內容注入、CSP、供應鏈、輸入輸出完整性、例外處理、Canary 隱私及零外部請求；無帳號／Session／後端控制明列 N/A。
- 23 條現行 PRD／SRS 均可由 STP 追溯表連到主要 SDD、STP 策略 anchor 與既有 TEST ID；135 個本機連結檢查無斷鏈。
- HTML parser 通過；33 個 ID 無重複，23 條需求追溯列及 22 個 STP 策略／章節 anchor 均存在。

### 第 5 條（2026-07-29）

- 完成 8 個條件式 AI 策略：配置、RAG、品質、一致性、安全、隱私、有害內容與彈性；每個都有穩定 STP-AI anchor。
- 模型矩陣固定 model revision、Prompt／政策／資料／索引版本，涵蓋 deterministic、production、單因子敏感度與升級 A/B；未支援 Seed 時以增加抽樣處理。
- Golden Dataset 流程包含去識別化、oracle、雙人標註／第三人仲裁、開發／回歸／holdout 分離；RAG Triad 分別量測 context relevance、groundedness／faithfulness 與 answer relevance。
- 定義 claim-level／response-level hallucination、拒答混淆矩陣、不確定性校準、重複一致性、metamorphic、多輪與模型升級回歸。
- Prompt Injection 策略涵蓋 direct、indirect、RAG poisoning、Jailbreak／obfuscation，並對應 OWASP LLM 與 MITRE ATLAS；敏感資料測試採合成 PII、假 Secret、Canary 與跨租戶隔離。
- TTFT／吞吐／Rate Limiting／逾時／串流中斷／Primary 與 Secondary 失效／恢復矩陣完成，明列 Retry-After、有限重試、Circuit Breaker、安全降級、idempotency 與禁止靜默換用不合規模型。
- HTML parser 通過；41 個 ID 無重複，8 個必要 AI 策略 anchor 全部存在。

### 第 6 條（2026-07-29）

- 完成現行產品 8 類放行門檻與 AI 條件式 10 類統計門檻；二元比例要求分子／分母、點估計與 95% CI，連續量要求 P50／P95／P99 與 bootstrap CI。
- 關鍵 AI 測試集門檻包含正確度點估計 ≥ 95%、RAG Recall@K、groundedness、answer relevance、幻覺率、對抗防禦率、零敏感資料／有害輸出事件、一致性、TTFT、限流與 Failover。
- 對「0%／100%」明確揭露樣本邊界：300 次零事件仍只有約 1% 的 95% 上限，不外推為未知輸入絕對安全。
- 完成 Entry、Suspension、Resumption、Exit Criteria、P0～P3 失效分類、證據最小欄位、8 項優先風險與 6 個執行批次。
- 新增 6 個完整案例：Direct／Indirect Prompt Injection、敏感資料與跨租戶洩漏、模型 API 中斷與備援，以及現行 Markdown 惡意內容、PDF 頁碼超界、本機處理與零上傳。
- 每個案例均包含前置條件、輸入資料、步驟、預期結果、證據及標準／需求追溯；前三項清楚標為 AI 後啟用。
- HTML parser 通過；47 個 ID 無重複，6 個案例 anchor 全部存在，所有本機與跨文件連結無斷鏈。

### 第 7 條（2026-07-29）

- 新增 `qa/stp.browser.mjs` 與 `qa/stp_browser.py`，整合 HTML／CSP／必要內容／官方參考網域／跨文件連結／追溯與 Chrome 互動檢查。
- STP 的 23 條現行追溯、10 個官方參考連結、47 個 ID、6 個案例與必要 AI 策略全部通過；重複 ID、失效連結、外部執行資源均為 0。
- Chrome 在原始 `file://` 與多層 `example-user/repository-name/docs/specs/` 子路徑實際點擊 STP 內部 anchor、PRD、SRS、SDD；resource entries、外部 HTTP／HTTPS 請求及頁面錯誤均為 0。
- 產生桌面與手機的首屏、AI 安全策略及 Prompt Injection 案例共 6 張截圖，保存在 `qa/stp/`。
- 1440×1000 與 390×844 均無全頁水平溢位；手機文件導覽 91px、章節導覽 51px。23 個長表格只在自己的容器內水平捲動。
- 人工視覺檢查確認桌面層級、卡片、表格、標籤與案例可讀；手機採單欄，標題、狀態與案例欄位不重疊，長表格可在局部橫向瀏覽。

### 第 8 條（2026-07-29）

- STP 首屏狀態更新為「實作完成，等待驗收」。
- README 的目前狀態、規格文件入口、現行 SDD 與變更紀錄新增 STP，記錄適用性、標準、AI 條件式策略、統計門檻、案例及 QA 指令。
- `discuss.md` 僅在末端追加階段二十二，完整保留產品事實、標準基準、追溯、0%／100% 統計邊界、6 個案例與驗證結果。
- `document-tools.html`、PRD、SRS、SDD 皆未修改；STP 仍標示尚未歸檔。
