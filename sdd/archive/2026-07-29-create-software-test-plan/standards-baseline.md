# STP 標準基準

> 查核日期：2026-07-29。正式標準、living knowledge base 與工具概念分開列示；「參考」不代表產品已取得認證或完全符合。

## 1. 軟體測試與 AI 測試

| 基準 | 正式名稱／版本 | STP 用途 | 現行適用性 | 官方來源 |
| :--- | :--- | :--- | :--- | :--- |
| ISO/IEC/IEEE 29119-2:2021 | Software and systems engineering — Software testing — Part 2: Test processes | 測試治理、規劃、監控、執行與結束流程 | 適用；採風險導向但不宣稱認證 | https://www.iso.org/standard/79428.html |
| ISO/IEC/IEEE 29119-3:2021 | Software and systems engineering — Software testing — Part 3: Test documentation | STP 結構、測試紀錄與報告證據 | 適用；本文件依其精神裁剪 | https://www.iso.org/standard/79429.html |
| ISO/IEC TR 29119-11:2020 | Software and systems engineering — Software testing — Part 11: Guidelines on the testing of AI-based systems | AI 非確定性、test oracle、情境與環境設計 | 條件式 N/A；現行系統沒有 AI component | https://www.iso.org/standard/79016.html |

### 名稱校正

- Part 2、Part 3 的正式前綴包含 ISO／IEC／IEEE。
- Part 11 的正式文件是 **ISO/IEC TR 29119-11:2020**，屬 Technical Report，正式名稱不含 IEEE。
- Part 11 將 AI-based system 定義為至少包含一個 AI component 的系統；現行 `Document Tools` 不符合此前提。

## 2. AI 風險管理

| 基準 | 版本狀態 | STP 用途 | 現行適用性 | 官方來源 |
| :--- | :--- | :--- | :--- | :--- |
| NIST AI RMF 1.0（NIST AI 100-1） | 2023-01-26 發布；截至基準日官方標示正在修訂 | 以 Govern、Map、Measure、Manage 組織 AI 風險與 TEVV | 條件式 N/A；作為未來治理框架 | https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10 |
| NIST AI 600-1 | Generative Artificial Intelligence Profile，2024-07-26 發布 | 生成式 AI 的風險、測量、內容安全、隱私與供應鏈補充 | 條件式 N/A | https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence |

## 3. 應用程式與 AI 資安

| 基準 | 版本狀態 | STP 用途 | 現行適用性 | 官方來源 |
| :--- | :--- | :--- | :--- | :--- |
| OWASP Top 10:2025 | 2025 正式版 | Web 風險導向檢查：供應鏈、注入、不安全設計、完整性、例外處理等 | 部分適用；無帳號／Session／後端者標 N/A | https://owasp.org/Top10/ |
| OWASP Application Security Verification Standard | v5.0.0，2025-05 穩定版 | 驗證要求與嚴謹度基線；控制 ID 必須帶 `v5.0.0-` 前綴 | 部分適用；不宣稱整體 Level 合規 | https://github.com/OWASP/ASVS/tree/v5.0.0 |
| OWASP Top 10 for LLM Applications | 2025／v2.0 | LLM01 Prompt Injection、LLM02 Sensitive Information Disclosure、供應鏈、資料／模型污染、輸出處理等 | 條件式 N/A | https://genai.owasp.org/resource/owasp-top-10-for-llm-applications-2025/ |
| MITRE ATT&CK Enterprise | v19 系列，2026-04 發布；官方知識庫持續更新 | 傳統威脅建模、攻擊路徑與防禦驗證 | 部分適用；聚焦供應鏈、執行、蒐集、外洩、影響 | https://attack.mitre.org/ |
| MITRE ATLAS | Living knowledge base；以 2026-07-29 網站快照為基準 | AI／LLM／RAG／Agentic AI 對抗技術、Red Team 情境與緩解 | 條件式 N/A | https://atlas.mitre.org/ |

### 版本使用規則

- OWASP ASVS 引用需求時固定寫成 `v5.0.0-章.節.條`，避免未來 bleeding-edge 內容改號。
- ATT&CK 與 ATLAS 為持續更新知識庫；測試報告除 URL 外必須記錄查核日期、矩陣版本或 Technique ID。
- OWASP Top 10 是風險 awareness 文件，不替代 ASVS 的可驗證要求。
- OWASP LLM 與 ATLAS 只在產品真的有模型、Prompt、RAG、工具呼叫或模型 API 時啟用。

## 4. AI 品質評估概念

| 參考 | 性質 | 採用概念 | 使用限制 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| Ragas | 開源評估框架／概念，不是國際標準 | Faithfulness、Answer Relevancy 與 Context 相關評估 | 評分器需校準，不能只靠 LLM-as-a-Judge | https://docs.ragas.io/ |
| TruLens／TruEra RAG Triad | 評估方法／工具概念，不是國際標準 | Context relevance、Groundedness、Answer relevance | 三項分開報告並由人工樣本複核 | https://truera.com/ai-quality-education/generative-ai-rags/what-is-the-rag-triad/ |

## 5. STP 採用方式

| 測試面向 | 主要基準 | 實施方式 |
| :--- | :--- | :--- |
| 測試流程與文件 | ISO/IEC/IEEE 29119-2、29119-3 | 風險導向規劃、可追溯測試條件、執行證據、結束報告 |
| 現行 Web／離線工具安全 | OWASP Top 10:2025、ASVS 5.0.0、ATT&CK | 只套用與 standalone browser app 有關的控制；N/A 要附理由 |
| AI 測試方法 | ISO/IEC TR 29119-11、NIST AI RMF／AI 600-1 | 模型與資料版本、test oracle、重複抽樣、風險治理 |
| AI 對抗安全 | OWASP LLM 2025、MITRE ATLAS | Prompt Injection、Data Leakage、Jailbreak、RAG 污染與 DoS 情境 |
| RAG 品質 | Ragas／TruLens 概念 | Golden Dataset、三指標分開評分、人工仲裁與統計區間 |

## 6. 基準維護

- 每次重大版本、AI 元件導入或正式測試週期開始前重新查核標準版本。
- 標準更新不會自動改變既有通過結果；必須完成差異分析後建立新的測試基準。
- STP 只引用足以操作測試的摘要，不大量複製受著作權保護的標準內容。
