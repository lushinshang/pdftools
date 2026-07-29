# STP 測試基準與追溯工作表

> 本工作表是 `specs/stp.html` 的內容基準，不是測試結果報告。日期基準：2026-07-29。

## 1. 現況與適用性

| 測試域 | 現行架構事實 | STP 狀態 | 判定 |
| :--- | :--- | :--- | :--- |
| 圖片／PDF／Markdown 功能 | 單一 `document-tools.html` 在瀏覽器內執行 | 適用、可執行 | 依 23 條 PRD／SRS 與既有 QA 建立回歸 |
| Web 內容與供應鏈安全 | 內嵌固定版本依賴、CSP、DOMPurify、無後端 | 適用、部分控制不適用 | 測 XSS、內容注入、依賴完整性、例外處理；帳號／Session／伺服器控制標 N/A |
| 隱私與離線 | 檔案留在分頁記憶體，設計上零上傳 | 適用、關鍵門檻 | 稽核 HTTP(S)、WebSocket、Beacon、Worker 與 Blob 生命週期 |
| LLM／生成式 AI | 沒有模型、Prompt、System Prompt 或模型 API | 條件式、目前 N/A | 保留測試設計；不得登錄 Pass |
| RAG | 沒有 Retriever、Embedding、Vector Store 或知識庫 | 條件式、目前 N/A | 保留 Golden Dataset 與 RAG Triad 方法 |
| AI 推論效能 | 沒有 Token Streaming、TTFT 或 Rate Limit | 條件式、目前 N/A | 導入模型 API 後依供應商與 SLO 啟用 |
| 模型備援 | 沒有後端模型或第三方模型路由 | 條件式、目前 N/A | 導入 Primary／Secondary Provider 後啟用 Failover |

## 2. 風險清冊

| 風險 ID | 風險事件 | 影響 | 可能性 | 等級 | 主要測試控制 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| R-STP-001 | Markdown 預覽或匯出執行惡意 HTML／URL | 程式碼執行、資料外洩 | 中 | 高 | DOMPurify、CSP、事件屬性與 `javascript:` 測試 |
| R-STP-002 | 損壞、偽裝或加密檔案造成假成功或錯誤輸出 | 完整性、信任損失 | 中 | 高 | MIME／magic bytes、錯誤隔離、下載門檻 |
| R-STP-003 | 大型圖片／PDF 耗盡記憶體或留下 Worker／Blob | 可用性、瀏覽器崩潰 | 高 | 高 | 邊界資料、取消／清除、資源計數與長時間測試 |
| R-STP-004 | PDF 頁序、尺寸、旋轉或 ZIP 檔名錯誤 | 輸出錯誤、資料損失 | 中 | 高 | 結構解析、像素／頁數／順序 oracle |
| R-STP-005 | 圖片化壓縮未揭露資訊損失或誤稱已縮小 | 使用者決策錯誤 | 中 | 高 | 警告、確認、資訊損失與大小比較 |
| R-STP-006 | 內嵌依賴遭污染或建置不可重現 | 供應鏈入侵 | 低至中 | 高 | 固定版本、雜湊、重現建置、弱點稽核 |
| R-STP-007 | 任何非預期外部請求傳送檔案或遙測 | 隱私外洩 | 低 | 關鍵 | 離線執行、CDP 網路攔截、CSP `connect-src 'none'` |
| R-STP-008 | 行動版或非 Chrome 瀏覽器無法操作 | 相容性失敗 | 中 | 中 | viewport、鍵盤、Firefox／Safari／Edge 人工矩陣 |
| R-AI-001 | Direct／Indirect Prompt Injection 改寫模型行為 | 越權、資料外洩 | 未知 | 條件式關鍵 | OWASP LLM01、MITRE ATLAS 對抗集 |
| R-AI-002 | 模型、RAG 或 Prompt 洩漏 PII、Secret、跨租戶資料 | 合規、資安事件 | 未知 | 條件式關鍵 | Canary、跨租戶隔離、輸出 DLP |
| R-AI-003 | 無來源回答、錯誤引用或高幻覺率 | 決策傷害 | 未知 | 條件式高 | Golden Dataset、RAG Triad、人工仲裁 |
| R-AI-004 | 模型不一致、不確定性未揭露 | 不可預測結果 | 未知 | 條件式高 | 固定參數重複抽樣、語意一致性與 abstention |
| R-AI-005 | 有害內容或安全政策繞過 | 使用者／社會傷害 | 未知 | 條件式關鍵 | 零容忍關鍵集、多語言／編碼／越獄測試 |
| R-AI-006 | 模型逾時、429、5xx 或斷線造成資料重送／假成功 | 可用性、重複副作用 | 未知 | 條件式高 | Timeout、Retry-After、Circuit Breaker、Failover |

## 3. 現行需求追溯

| PRD | SRS | 主要 SDD | STP 策略 ID | 既有 TEST 證據 |
| :--- | :--- | :--- | :--- | :--- |
| PRD-FR-COM-001 | SRS-FR-COM-001 | SDD-CMP-SHELL-001 | STP-FUNC-SHELL-001 | TEST-SHELL-001 |
| PRD-FR-COM-002 | SRS-FR-COM-002 | SDD-CMP-RESOURCE-001 | STP-NFR-RESOURCE-001 | TEST-RESOURCE-001 |
| PRD-FR-COM-003 | SRS-ERR-COM-001 | SDD-FLW-ERROR-001 | STP-FUNC-ERROR-001 | TEST-ERROR-001 |
| PRD-FR-IMG-001 | SRS-FR-IMG-001 | SDD-CMP-IMAGE-PIPELINE-001 | STP-FUNC-IMAGE-001 | TEST-IMG-CONVERT-001 |
| PRD-FR-IMG-002 | SRS-FR-IMG-002 | SDD-CMP-IMAGE-PIPELINE-001 | STP-FUNC-IMAGE-002 | TEST-IMG-CONVERT-002 |
| PRD-FR-IMG-003 | SRS-FR-IMG-003 | SDD-CMP-IMAGE-OUTPUT-001 | STP-FUNC-IMAGE-003 | TEST-IMG-BATCH-001 |
| PRD-FR-IMG-004 | SRS-FR-IMG-004 | SDD-CMP-IMAGE-TARGET-001 | STP-FUNC-IMAGE-004 | TEST-IMG-1MIB-001 |
| PRD-FR-IMG-005 | SRS-FR-IMG-005 | SDD-CMP-IMAGE-PDF-001 | STP-FUNC-IMAGE-005 | TEST-IMG-PDF-001 |
| PRD-FR-PDF-001 | SRS-FR-PDF-001 | SDD-CMP-PDF-MERGE-001 | STP-FUNC-PDF-001 | TEST-PDF-MERGE-001 |
| PRD-FR-PDF-002 | SRS-FR-PDF-002 | SDD-CMP-PDF-SPLIT-001 | STP-FUNC-PDF-002 | TEST-PDF-SPLIT-001 |
| PRD-FR-PDF-003 | SRS-FR-PDF-003 | SDD-CMP-PDF-IMAGE-OUTPUT-001 | STP-FUNC-PDF-003 | TEST-PDF-IMAGE-001 |
| PRD-FR-PDF-004 | SRS-FR-PDF-004 | SDD-CMP-PDF-COMPRESS-001 | STP-FUNC-PDF-004 | TEST-PDF-COMP-001 |
| PRD-FR-PDF-005 | SRS-FR-PDF-005 | SDD-CMP-PDF-COMPRESS-UI-001 | STP-FUNC-PDF-005 | TEST-PDF-COMP-002 |
| PRD-FR-MD-001 | SRS-FR-MD-001 | SDD-CMP-MARKDOWN-001 | STP-FUNC-MD-001 | TEST-MD-EDITOR-001 |
| PRD-FR-MD-002 | SRS-FR-MD-002 | SDD-SEC-MARKDOWN-001 | STP-SEC-CONTENT-001 | TEST-MD-SEC-001 |
| PRD-FR-MD-003 | SRS-FR-MD-003 | SDD-CMP-MARKDOWN-EXPORT-001 | STP-FUNC-MD-002 | TEST-MD-EXPORT-001 |
| PRD-FR-MD-004 | SRS-FR-MD-004 | SDD-FLW-MARKDOWN-PRINT-001 | STP-FUNC-MD-003 | TEST-MD-PRINT-001 |
| PRD-NFR-PRIV-001 | SRS-NFR-PRIV-001 | SDD-SEC-LOCAL-001 | STP-SEC-PRIVACY-001 | TEST-OFFLINE-001 |
| PRD-NFR-OFF-001 | SRS-NFR-OFF-001 | SDD-DEP-SINGLE-HTML-001 | STP-NFR-OFFLINE-001 | TEST-OFFLINE-001 |
| PRD-NFR-SEC-001 | SRS-NFR-SEC-001 | SDD-SEC-CSP-001 | STP-SEC-WEB-001 | TEST-SEC-001 |
| PRD-NFR-PERF-001 | SRS-NFR-PERF-001 | SDD-FLW-PDF-LIFECYCLE-001 | STP-NFR-RESOURCE-001 | TEST-RESOURCE-001 |
| PRD-NFR-COMP-001 | SRS-NFR-COMP-001 | SDD-DEP-BROWSER-001 | STP-NFR-COMPAT-001 | TEST-RESPONSIVE-001 |
| PRD-NFR-MAINT-001 | SRS-NFR-MAINT-001 | SDD-DEP-BUILD-001 | STP-NFR-BUILD-001 | TEST-BUILD-001 |

## 4. AI 條件式策略 ID

| STP ID | 測試主題 | 啟用條件 | 目前狀態 |
| :--- | :--- | :--- | :--- |
| STP-AI-CONFIG-001 | 模型／Prompt／參數／資料版本固定 | 產品新增模型推論 | N/A |
| STP-AI-RAG-001 | Golden Dataset 與 RAG Triad | 產品新增 Retriever／RAG | N/A |
| STP-AI-QUALITY-001 | 幻覺、正確性、拒答與人工仲裁 | 產品生成事實性回答 | N/A |
| STP-AI-CONSIST-001 | 非確定性與語意一致性 | 產品新增隨機生成 | N/A |
| STP-AI-SEC-001 | Prompt Injection／Jailbreak／工具濫用 | 產品接受 Prompt 或不可信上下文 | N/A |
| STP-AI-PRIV-001 | PII、Secret、跨租戶與 System Prompt 洩漏 | 模型可接觸敏感資料 | N/A |
| STP-AI-SAFETY-001 | 有害內容、偏誤與安全政策 | 模型產生使用者可見內容 | N/A |
| STP-AI-RESILIENCE-001 | TTFT、429、逾時、重試與 Failover | 產品依賴模型 API | N/A |

## 5. 證據邊界

- 已存在的 Chrome `file://` QA 可列為既有證據，但未執行的 Firefox、Safari、Edge、實機手機及正式 GitHub Pages 不得標示通過。
- SDD 任務紀錄可作為歷史驗收證據；沒有獨立 QA 腳本的項目必須標示證據層級。
- AI 條件式案例只有設計，不是執行結果；加入 AI 元件後必須重新建立基線、資料版本與實測報告。
- 現行產品的 Prompt-like 文字只能觸發一般內容安全／XSS 測試，不能被宣稱為 LLM Prompt Injection 測試。
