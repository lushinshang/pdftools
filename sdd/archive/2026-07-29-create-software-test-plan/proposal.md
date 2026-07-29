# create-software-test-plan 提案

- **英文短名稱**：`create-software-test-plan`
- **需求類型**：新功能
- **提案日期**：2026-07-29

## 為什麼做

目前專案已有互相追溯的 PRD、SRS、SDD 與既有 QA 證據，但缺少一份能指導正式測試、風險判定、版本放行與未來 AI 能力驗證的軟體測試計畫書（Software Test Plan, STP）。

本需求要把現有規格、實作限制與測試證據整合成可執行的測試治理文件，避免只以「Bug 數量」判斷品質，並預先建立 AI 系統導入後可啟用的安全、品質、非確定性、效能、隱私與彈性測試框架。

現行 `Document Tools` 是純前端、單一離線 HTML，沒有 LLM、RAG、模型 API、模型參數、後端服務或第三方模型備援。因此 STP 必須清楚區分：

1. **目前適用且可執行**：圖片、PDF、Markdown、離線、CSP、輸入輸出安全、隱私、瀏覽器相容、資源釋放與既有回歸測試。
2. **目前不適用、導入 AI 後啟用**：Prompt Injection、模型資料洩漏、RAG 三元組、幻覺率、Temperature／Top-P、TTFT、Rate Limiting、有害輸出與模型 API Failover。

不得因產品被稱為「AI Vibe 原型」就把不存在的 AI 元件、後端或控制措施寫成已實作或已通過。

## 要改什麼

- 新增 `specs/stp.html`，作為可直接離線閱讀、可部署到 GitHub Pages 子路徑的 standalone STP。
- STP 至少包含：
  - 文件控制、測試基準、名詞與適用性判定。
  - 測試範圍與目標，分開描述傳統功能／非功能測試與 AI 原生特性測試。
  - 參考標準與文件，列出正式名稱、採用版本、用途、適用狀態及基準日期。
  - 測試環境與配置矩陣，涵蓋瀏覽器、裝置、離線／GitHub Pages、檔案類型與大小；另提供 AI 啟用後的模型版本、Temperature、Top-P、Seed、RAG 語料版本與重複抽樣矩陣。
  - 測試策略與方法，涵蓋需求追溯、風險導向、功能、錯誤復原、相容性、效能、資源、資安、隱私、AI 對抗、Golden Dataset、幻覺與一致性、TTFT、Rate Limiting、Failover。
  - 測試資料、工具、角色責任、缺陷／AI 失效分類、證據保存、排程與風險。
  - 統計式通過／失敗與結束準則，不以「Bug 數為零」作為唯一標準；各門檻同時標示母體、樣本量、重複次數、信賴區間或零容忍事件。
  - 核心測試個案表格，至少包含提示詞注入、敏感資料洩漏、模型中斷備援三項 AI 條件式案例，並補入現行產品可執行的代表案例。
- STP 使用固定 `STP-*` 測試 ID，連回 `PRD-*`、`SRS-*`、`SDD-*` 與既有 `TEST-*` 證據；不改寫原始需求的狀態。
- STP 頂部提供 PRD、SRS、SDD 的相對連結；除非使用者另行要求，不修改三份既有規格 HTML 的導覽或內容。
- 參考標準以 2026-07-29 可確認的正式來源為基準：
  - ISO/IEC TR 29119-11:2020（AI-based systems testing guidance）。
  - NIST AI RMF 1.0 與 NIST AI 600-1 Generative AI Profile；註明 AI RMF 1.0 正在修訂。
  - OWASP Top 10:2025。
  - OWASP Top 10 for LLM Applications 2025。
  - OWASP ASVS 5.0.0。
  - MITRE ATT&CK 與 MITRE ATLAS 的基準日期／版本或 living knowledge base 狀態。
- AI 品質部分採 RAG Triad 概念：groundedness／faithfulness、context relevance、answer relevance，並規定 Golden Dataset、人工複核、重複抽樣與結果分布。
- 產出可重複執行的靜態與 Chrome QA，驗證 HTML、錨點、跨文件連結、外部請求、桌面／手機版面及 GitHub Pages 子路徑。
- 更新 README 的 STP 入口與變更紀錄，並在 `discuss.md` 末端追加來源、適用性、標準版本、門檻與驗證紀錄。

## 影響範圍

### 新增

- `specs/stp.html`
- `qa/stp.browser.mjs`
- `qa/stp/`：桌面與手機 QA 截圖
- `sdd/create-software-test-plan/proposal.md`
- `sdd/create-software-test-plan/tasks.md`

### 修改

- `README.md`：新增 STP 入口、目前規格與變更紀錄。
- `discuss.md`：只在末端追加 STP 規劃、來源與實作驗證紀錄。

### 不修改

- `document-tools.html` 及其現有功能。
- `specs/prd.html`、`specs/srs.html`、`specs/sdd.html` 的內容與導覽。
- 已歸檔的 SDD 與既有 QA 紀錄。

## 標準適用原則

- OWASP Top 10、ASVS、MITRE ATT&CK 用於現有瀏覽器應用與軟體供應鏈風險；無伺服器、帳號、Session 或資料庫的控制項標示不適用。
- ISO/IEC TR 29119-11、NIST AI RMF、NIST AI 600-1、OWASP LLM 與 MITRE ATLAS 用於 AI 條件式測試；目前不能宣稱符合或測試通過。
- Ragas、TruLens 是評估概念與工具參考，不宣稱為國際標準。
- 「有害輸出率 0%」及「對抗防禦率 100%」只適用於預先定義的關鍵零容忍測試集；報告必須同時揭露樣本量與信賴區間，不外推為所有未知輸入的絕對安全。

