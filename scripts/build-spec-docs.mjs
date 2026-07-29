import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const projectRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const specsDirectory = path.join(projectRoot, "specs");
const prdHtml = await readFile(path.join(specsDirectory, "prd.html"), "utf8");
const baseStyle = prdHtml.match(/<style>([\s\S]*?)<\/style>/)?.[1];

if (!baseStyle) {
  throw new Error("無法從 specs/prd.html 取得共用內嵌樣式。");
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function docShell({ type, title, description, lead, current, sectionNav, body, next }) {
  const navItems = [
    ["prd", "prd.html", "PRD 產品需求"],
    ["srs", "srs.html", "SRS 系統需求"],
    ["sdd", "sdd.html", "SDD 技術設計"],
    ["stp", "stp.html", "STP 測試計畫"],
    ["std", "std.html", "STD 測試設計"],
    ["str", "str.html", "STR 測試報告"]
  ];
  const nav = navItems.map(([key, href, label]) =>
    `<a href="${href}"${current === key ? ' aria-current="page"' : ""}>${label}</a>`
  ).join("\n        ");
  const localStyle = `
    .spec-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; margin-top:14px; }
    .spec-field { padding:11px 12px; background:#f5f7fa; border-radius:10px; }
    .spec-field strong { display:block; margin-bottom:3px; color:var(--ink); font-size:.76rem; }
    .spec-field span { color:var(--muted); font-size:.88rem; }
    .requirement .shall { color:var(--ink); font-weight:700; }
    .context-strip { display:grid; grid-template-columns:repeat(3,1fr); gap:12px; }
    .context-strip > div { padding:18px; background:var(--surface); border:1px solid var(--line); border-radius:14px; }
    .context-strip strong { display:block; margin-bottom:4px; color:var(--brand); }
    @media (max-width:820px) { .spec-grid,.context-strip { grid-template-columns:1fr; } }
  `;
  const embeddedStyle = `${baseStyle}${localStyle}`.replace(/\s+/g, " ").trim();
  return `<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src 'none'; script-src 'none'; connect-src 'none'; font-src 'none'; object-src 'none'; frame-src 'none'; base-uri 'none'; form-action 'none'">
  <meta name="description" content="${escapeHtml(description)}">
  <title>${escapeHtml(type)}｜${escapeHtml(title)}</title>
  <style>${embeddedStyle}</style>
</head>
<body>
  <nav class="doc-nav" aria-label="規格文件導覽">
    <span class="doc-brand">Document Tools 規格中心</span>
    <div class="doc-links">${nav}</div>
  </nav>
  <main class="page">
    <header class="hero">
      <p class="eyebrow">${escapeHtml(type)}</p>
      <h1>${escapeHtml(title)}</h1>
      <p class="lead">${escapeHtml(lead)}</p>
      <div class="meta-row" aria-label="文件資訊">
        <span>文件 ID：${escapeHtml(type)}-DOC-001</span><span>版本：1.0</span>
        <span>日期：2026-07-29</span><span>狀態：現行基準</span>
      </div>
    </header>
    <nav class="section-nav" aria-label="本頁章節">${sectionNav}</nav>
    ${body}
    <footer>
      <p>文件依據：現行 README、append-only 決策紀錄、已完成 SDD、實作與 QA 證據。需求 ID 建立後不得因章節排序而重編。</p>
      <p><a href="${next.href}">${escapeHtml(next.label)} →</a></p>
    </footer>
  </main>
</body>
</html>
`;
}

const srsRequirements = [
  {
    id: "SRS-FR-COM-001", title: "三工作區與 Hash 導覽",
    prd: "PRD-FR-COM-001", sdd: "SDD-CMP-SHELL-001", sddAnchor: "sdd-cmp-shell-001",
    before: "頁面已開啟。", shall: "系統必須提供圖片、PDF、Markdown 三個工作區，以 #image、#pdf、#markdown 切換且不得重新載入頁面。",
    result: "只有目前工作區顯示，工作區狀態與 Hash 一致。", error: "未知 Hash 必須回到預設工作區。",
    accept: "切換三個工作區後，各工作區資料保持隔離且頁面未重新載入。", test: "TEST-SHELL-001"
  },
  {
    id: "SRS-FR-COM-002", title: "狀態、清除與下載",
    prd: "PRD-FR-COM-002", sdd: "SDD-CMP-RESOURCE-001", sddAnchor: "sdd-cmp-resource-001",
    before: "任一工作區已有檔案、結果或暫存網址。", shall: "系統必須顯示可理解狀態，清除時只重設目前工作區並釋放其暫存；下載必須建立新檔。",
    result: "其他工作區不受影響，來源檔不被覆寫。", error: "沒有結果時不得提供假下載。",
    accept: "清除前後比對其他工作區內容，並確認來源檔仍保持原樣。", test: "TEST-RESOURCE-001"
  },
  {
    id: "SRS-ERR-COM-001", title: "錯誤隔離與禁止假成功",
    prd: "PRD-FR-COM-003", sdd: "SDD-FLW-ERROR-001", sddAnchor: "sdd-flw-error-001",
    before: "輸入損壞、格式錯誤、加密、超界、記憶體不足或批次部分失敗。", shall: "系統必須指出失敗對象與原因，不得宣稱成功或提供不完整產物。",
    result: "有效項目可繼續使用，使用者可修正後重試。", error: "例外路徑仍必須釋放本次建立的資源。",
    accept: "注入各類錯誤時，無頁面崩潰、無不完整下載，其他有效項目仍存在。", test: "TEST-ERROR-001"
  },
  {
    id: "SRS-FR-IMG-001", title: "圖片格式轉換",
    prd: "PRD-FR-IMG-001", sdd: "SDD-CMP-IMAGE-PIPELINE-001", sddAnchor: "sdd-cmp-image-pipeline-001",
    before: "使用者加入有效 PNG、JPG／JPEG 或 WebP。", shall: "系統必須以 Canvas 重新編碼為選定格式並核對輸出 Blob MIME；載入階段必須以 magic bytes 驗證輸入檔案的實際格式，內容與宣稱格式（副檔名或 MIME）不符時一律拒絕，不得僅憑瀏覽器格式嗅探結果視為有效圖片。",
    result: "副檔名、MIME 與實際資料一致。", error: "BMP、損壞圖片或瀏覽器不支援的編碼必須拒絕。",
    accept: "三種支援格式互轉後，以檔頭與 MIME 驗證輸出。", test: "TEST-IMG-CONVERT-001"
  },
  {
    id: "SRS-FR-IMG-002", title: "尺寸、品質、一般壓縮與 JPG 背景",
    prd: "PRD-FR-IMG-002", sdd: "SDD-CMP-IMAGE-PIPELINE-001", sddAnchor: "sdd-cmp-image-pipeline-001",
    before: "圖片已成功解碼。", shall: "系統必須支援指定尺寸、維持比例、有損品質及 JPG 背景色，並顯示輸出尺寸與大小。",
    result: "輸出符合設定；透明區轉 JPG 時使用指定背景。", error: "無效尺寸或 Canvas 編碼失敗不得輸出。",
    accept: "檢查尺寸比例、品質變化及透明角落的背景色。", test: "TEST-IMG-CONVERT-002"
  },
  {
    id: "SRS-FR-IMG-003", title: "單張與批次輸出",
    prd: "PRD-FR-IMG-003", sdd: "SDD-CMP-IMAGE-OUTPUT-001", sddAnchor: "sdd-cmp-image-output-001",
    before: "至少一張圖片處理成功。", shall: "系統必須允許單張下載；多張成功結果必須依清單順序加入 ZIP。",
    result: "下載檔名安全且副檔名正確。", error: "批次個別失敗不得阻止成功項目，ZIP 不得包含失敗項。",
    accept: "以成功與失敗混合批次核對 ZIP 項目與順序。", test: "TEST-IMG-BATCH-001"
  },
  {
    id: "SRS-FR-IMG-004", title: "自動壓縮至 1 MiB",
    prd: "PRD-FR-IMG-004", sdd: "SDD-CMP-IMAGE-TARGET-001", sddAnchor: "sdd-cmp-image-target-001",
    before: "使用者啟動 1 MB 目標處理。", shall: "系統必須以 1,048,576 bytes 為上限；已達標保留原檔，超標先試原尺寸格式／品質，再按比例縮小。",
    result: "逐張顯示格式、尺寸、bytes、是否縮圖與是否達標。", error: "最低安全尺寸仍超標時必須標失敗，不能假稱達標。",
    accept: "每個成功 Blob 必須不超過 1,048,576 bytes；失敗項不進入達標 ZIP。", test: "TEST-IMG-1MIB-001"
  },
  {
    id: "SRS-FR-IMG-005", title: "圖片排序轉 PDF",
    prd: "PRD-FR-IMG-005", sdd: "SDD-CMP-IMAGE-PDF-001", sddAnchor: "sdd-cmp-image-pdf-001",
    before: "至少一張有效圖片已加入並可排序。", shall: "系統必須依目前順序，以 A4、Letter 或圖片尺寸，套用方向、邊界、符合／填滿規則建立 PDF。",
    result: "PDF 頁序與畫面順序一致。", error: "沒有有效圖片或 PDF 產生失敗時不得下載。",
    accept: "調整圖片順序後核對輸出 PDF 頁序與版面設定。", test: "TEST-IMG-PDF-001"
  },
  {
    id: "SRS-FR-PDF-001", title: "未加密 PDF 管理與合併",
    prd: "PRD-FR-PDF-001", sdd: "SDD-CMP-PDF-MERGE-001", sddAnchor: "sdd-cmp-pdf-merge-001",
    before: "使用者加入可解析且未加密的 PDF。", shall: "系統必須顯示頁數並允許排序；只有至少兩檔時才能依清單順序合併。",
    result: "輸出總頁數與頁序正確。", error: "單一檔案、損壞、加密或零頁 PDF 不得執行合併。",
    accept: "兩檔合併後核對頁數與順序；移除至一檔時按鈕停用。", test: "TEST-PDF-MERGE-001"
  },
  {
    id: "SRS-FR-PDF-002", title: "頁碼驗證與拆分",
    prd: "PRD-FR-PDF-002", sdd: "SDD-CMP-PDF-SPLIT-001", sddAnchor: "sdd-cmp-pdf-split-001",
    before: "已選擇來源 PDF。", shall: "系統必須即時解析單頁、範圍與逗號群組，並支援選頁合成、逐頁分檔與多群組 ZIP。",
    result: "輸出依使用者指定頁序建立。", error: "拆分頁碼空白、非法、反向或超過總頁數時必須指出原因並停用；只有 PDF 轉圖片的空白頁碼代表全部頁面。",
    accept: "驗證合法範圍及空白、反向、越界情境；核對 2,1 的輸出順序。", test: "TEST-PDF-SPLIT-001"
  },
  {
    id: "SRS-FR-PDF-003", title: "PDF 轉 JPG／PNG",
    prd: "PRD-FR-PDF-003", sdd: "SDD-CMP-PDF-IMAGE-OUTPUT-001", sddAnchor: "sdd-cmp-pdf-image-output-001",
    before: "已選擇來源 PDF 與有效頁碼。", shall: "系統必須支援 JPG／PNG、1×～3× 與 JPG 品質，套用頁面旋轉並為 JPG 鋪白底，逐頁顯示進度。",
    result: "單頁直接下載；多頁依輸出序號與補零頁碼打包 ZIP。", error: "頁碼錯誤、渲染失敗或操作取消時不得下載不完整輸出。",
    accept: "驗證全頁、選頁、旋轉、白底、檔名、ZIP 與 Worker 清理。", test: "TEST-PDF-IMAGE-001"
  },
  {
    id: "SRS-FR-PDF-004", title: "PDF 圖片化壓縮",
    prd: "PRD-FR-PDF-004", sdd: "SDD-CMP-PDF-COMPRESS-001", sddAnchor: "sdd-cmp-pdf-compress-001",
    before: "已選來源並完成圖片化確認。", shall: "系統必須提供清晰 2×／0.88、平衡 1.5×／0.76、較小 1×／0.60，逐頁白底 JPG 並以 pt 保留頁序、尺寸與方向。",
    result: "建立另名圖片化 PDF，不覆寫來源。", error: "損壞、加密、零頁、Canvas 超限或記憶體不足時不得提供不完整下載。",
    accept: "三預設處理掃描 PDF，並以混合頁面核對順序、尺寸與方向。", test: "TEST-PDF-COMP-001"
  },
  {
    id: "SRS-FR-PDF-005", title: "圖片化警告、確認與結果揭露",
    prd: "PRD-FR-PDF-005", sdd: "SDD-CMP-PDF-COMPRESS-UI-001", sddAnchor: "sdd-cmp-pdf-compress-ui-001",
    before: "使用者進入 PDF 壓縮區塊。", shall: "系統必須常駐警告：文字可能無法選取或搜尋，連結、表單、註解、附件、書籤、數位簽章及無障礙結構不保留；未勾選已保留原始 PDF 前不得執行，更換來源、清除或重載須重設確認。",
    result: "結果顯示來源／輸出大小、比例、頁數及圖片化提示。", error: "輸出未變小時必須明列「輸出未縮小」且不得使用成功語意。",
    accept: "驗證確認門檻、重設、縮小與反而變大兩種結果。", test: "TEST-PDF-COMP-002"
  },
  {
    id: "SRS-FR-MD-001", title: "Markdown 載入、編輯與儲存",
    prd: "PRD-FR-MD-001", sdd: "SDD-CMP-MARKDOWN-001", sddAnchor: "sdd-cmp-markdown-001",
    before: "使用者選擇 Markdown／文字檔或直接輸入。", shall: "系統必須在編輯器載入內容、保留可編輯文字並允許下載 Markdown 新檔。",
    result: "下載內容與目前編輯器一致。", error: "檔案讀取失敗必須保留既有內容並顯示原因。",
    accept: "載入、修改、儲存後比對文字與檔名。", test: "TEST-MD-EDITOR-001"
  },
  {
    id: "SRS-FR-MD-002", title: "安全即時預覽",
    prd: "PRD-FR-MD-002", sdd: "SDD-SEC-MARKDOWN-001", sddAnchor: "sdd-sec-markdown-001",
    before: "編輯器內容變更。", shall: "系統必須以 marked 解析，再以 DOMPurify allowlist 清理，預覽與後續匯出共用清理結果。",
    result: "安全內容即時顯示。", error: "script、事件屬性、javascript URL 與自動遠端資源不得進入結果。",
    accept: "輸入危險 HTML 與 URL，確認不執行且不產生外部請求。", test: "TEST-MD-SEC-001"
  },
  {
    id: "SRS-FR-MD-003", title: "匯出獨立 HTML",
    prd: "PRD-FR-MD-003", sdd: "SDD-CMP-MARKDOWN-EXPORT-001", sddAnchor: "sdd-cmp-markdown-export-001",
    before: "已有安全清理後內容。", shall: "系統必須輸出含必要樣式與安全內容的 standalone HTML。",
    result: "下載 HTML 可獨立開啟。", error: "不得重新使用未清理原始 HTML，也不得加入外部資源。",
    accept: "離線開啟輸出並核對內容及零外部請求。", test: "TEST-MD-EXPORT-001"
  },
  {
    id: "SRS-FR-MD-004", title: "瀏覽器列印／另存 PDF",
    prd: "PRD-FR-MD-004", sdd: "SDD-FLW-MARKDOWN-PRINT-001", sddAnchor: "sdd-flw-markdown-print-001",
    before: "已有安全預覽內容。", shall: "系統必須建立列印用內容並呼叫瀏覽器原生列印流程。",
    result: "由瀏覽器提供列印或另存 PDF。", error: "工具不得宣稱控制瀏覽器實際檔名、儲存位置或跨瀏覽器分頁結果。",
    accept: "現有 SDD 已記錄此流程；仍需另做跨瀏覽器人工驗證。", test: "TEST-MD-PRINT-001"
  },
  {
    id: "SRS-NFR-PRIV-001", title: "本機處理與零上傳",
    prd: "PRD-NFR-PRIV-001", sdd: "SDD-SEC-LOCAL-001", sddAnchor: "sdd-sec-local-001",
    before: "使用者加入任一檔案。", shall: "系統必須只在目前分頁記憶體處理，不得上傳後端、API、遙測或廣告服務。",
    result: "重新載入後檔案內容不持久保存。", error: "任何功能不得以網路服務作降級方案。",
    accept: "阻擋網路並監看請求，全部功能維持本機處理。", test: "TEST-OFFLINE-001"
  },
  {
    id: "SRS-NFR-OFF-001", title: "單檔離線與靜態部署",
    prd: "PRD-NFR-OFF-001", sdd: "SDD-DEP-SINGLE-HTML-001", sddAnchor: "sdd-dep-single-html-001",
    before: "取得 index.html。", shall: "系統必須內嵌 CSS、JavaScript、固定版本依賴與 PDF.js Worker，可由 file:// 或 GitHub Pages 子路徑開啟。",
    result: "執行時 HTTP／HTTPS 請求為 0。", error: "不得依賴網站根目錄、CDN 或外部字型。",
    accept: "Chrome file:// 自動 QA 的外部請求為 0；Pages 子路徑仍需部署檢查。", test: "TEST-OFFLINE-001"
  },
  {
    id: "SRS-NFR-SEC-001", title: "CSP 與內容安全",
    prd: "PRD-NFR-SEC-001", sdd: "SDD-SEC-CSP-001", sddAnchor: "sdd-sec-csp-001",
    before: "頁面或輸出 HTML 開啟。", shall: "系統必須採 default-src none、connect-src none；只為必要 inline 樣式／腳本及 Blob Worker 開最小權限，並驗證輸入與 MIME。CSP 的 script-src unsafe-inline 是單一 HTML 架構讓內嵌應用程式邏輯得以執行的必要設定，本身不攔截合法 inline script 執行；Markdown 內容注入防護必須由 DOMPurify 清理管線負責，不得誤認為由 CSP 提供。",
    result: "無非預期連線或可執行注入。", error: "危險內容必須移除或拒絕。",
    accept: "靜態核對 CSP，並以 QA 稽核外部請求與危險 Markdown。", test: "TEST-SEC-001"
  },
  {
    id: "SRS-NFR-PERF-001", title: "進度、互斥與資源生命週期",
    prd: "PRD-NFR-PERF-001", sdd: "SDD-FLW-PDF-LIFECYCLE-001", sddAnchor: "sdd-flw-pdf-lifecycle-001",
    before: "執行圖片或 PDF 重型操作。", shall: "系統必須防止 PDF 重型操作併發，逐頁顯示進度，並在完成、失敗、取消、清除與離開時釋放資源。",
    result: "不保留不必要的 Canvas、文件、Worker 或 Blob URL。", error: "不得承諾固定檔案大小或固定低記憶體。",
    accept: "大型與中途清除 QA 後活動 Worker／URL 為 0。", test: "TEST-RESOURCE-001"
  },
  {
    id: "SRS-NFR-COMP-001", title: "響應式與瀏覽器相容",
    prd: "PRD-NFR-COMP-001", sdd: "SDD-DEP-BROWSER-001", sddAnchor: "sdd-dep-browser-001",
    before: "以支援 File、Blob、Canvas、Worker 的現代瀏覽器開啟。", shall: "系統必須提供桌面與手機可操作版面，排序亦須有不依賴拖曳的按鈕。",
    result: "主要控制可見、可點擊且狀態可讀。", error: "大型工作在行動裝置可能受限，必須誠實說明。",
    accept: "目前只有 Chrome 桌面功能證據；手機 viewport 與其他瀏覽器列為待驗證。", test: "TEST-RESPONSIVE-001"
  },
  {
    id: "SRS-NFR-MAINT-001", title: "固定版本、可重現建置與留痕",
    prd: "PRD-NFR-MAINT-001", sdd: "SDD-DEP-BUILD-001", sddAnchor: "sdd-dep-build-001",
    before: "維護者重新建置或修改功能。", shall: "系統依賴必須固定版本，連續建置可重現；變更先有 SDD 提案並保留 README／discuss 紀錄。",
    result: "產物可用 hash 比對，歷史紀錄不被清除。", error: "版本漂移、外部依賴或無紀錄修改不得視為完成。",
    accept: "連續兩次建置 hash 一致，離線 audit 無已知漏洞。", test: "TEST-BUILD-001"
  }
];

function requirementCard(item) {
  const id = item.id.toLowerCase();
  const prdAnchor = item.prd.toLowerCase();
  return `<article class="requirement" id="${id}">
    <div class="requirement-head">
      <div><span class="req-id">${item.id}</span><h3>${escapeHtml(item.title)}</h3></div>
      <span class="badge ${item.test === "TEST-RESPONSIVE-001" ? "pending" : "done"}">${item.test === "TEST-RESPONSIVE-001" ? "部分待驗證" : "現行需求"}</span>
    </div>
    <p class="shall">${escapeHtml(item.shall)}</p>
    <div class="spec-grid">
      <div class="spec-field"><strong>前置條件</strong><span>${escapeHtml(item.before)}</span></div>
      <div class="spec-field"><strong>輸出／後置</strong><span>${escapeHtml(item.result)}</span></div>
      <div class="spec-field"><strong>錯誤與邊界</strong><span>${escapeHtml(item.error)}</span></div>
      <div class="spec-field"><strong>可測驗收</strong><span>${escapeHtml(item.accept)}</span></div>
    </div>
    <div class="link-row">
      <a href="prd.html#${prdAnchor}">來源 ${item.prd}</a>
      <a href="sdd.html#${item.sddAnchor}">實作 ${item.sdd}</a>
      <a href="#verification">證據 ${item.test}</a>
    </div>
  </article>`;
}

const srsGroups = [
  ["common", "共通與錯誤需求", srsRequirements.slice(0, 3)],
  ["image-requirements", "圖片工具需求", srsRequirements.slice(3, 8)],
  ["pdf-requirements", "PDF 頁面工具需求", srsRequirements.slice(8, 13)],
  ["markdown-requirements", "Markdown 工具需求", srsRequirements.slice(13, 17)],
  ["nonfunctional", "非功能需求", srsRequirements.slice(17)]
];

const srsCards = srsGroups.map(([anchor, title, items]) => `
  <section id="${anchor}">
    <div class="section-heading"><p class="eyebrow">Requirements</p><h2>${title}</h2></div>
    <div class="cards">${items.map(requirementCard).join("\n")}</div>
  </section>`).join("\n");

const srsMatrixRows = srsRequirements.map((item) => `
  <tr>
    <td><a href="prd.html#${item.prd.toLowerCase()}">${item.prd}</a></td>
    <td><a href="#${item.id.toLowerCase()}">${item.id}</a></td>
    <td><a href="sdd.html#${item.sddAnchor}">${item.sdd}</a></td>
    <td>${item.test}</td>
  </tr>`).join("");

const srsBody = `
  <section id="purpose">
    <div class="section-heading"><p class="eyebrow">01 · Purpose</p><h2>目的與系統邊界</h2>
      <p class="muted">本文件把 PRD 的產品價值轉成可測的系統行為；技術實作由 SDD 負責，不在此指定函式寫法。</p>
    </div>
    <div class="context-strip">
      <div><strong>系統</strong>單一 index.html，包含圖片、PDF、Markdown 三工作區。</div>
      <div><strong>主要角色</strong>在本機瀏覽器選取檔案、調整設定並下載新產物的使用者。</div>
      <div><strong>外部系統</strong>沒有後端、CDN 或 API；檔案系統互動只透過瀏覽器選檔與下載。</div>
    </div>
  </section>
  <section id="terms">
    <div class="section-heading"><p class="eyebrow">02 · Terms</p><h2>規範用語</h2></div>
    <div class="table-wrap"><table><thead><tr><th>用語</th><th>本文件定義</th></tr></thead><tbody>
      <tr><td>必須</td><td>現行強制需求；未符合即不通過驗收。</td></tr>
      <tr><td>本機處理</td><td>資料只在目前分頁記憶體中處理，不上傳任何服務。</td></tr>
      <tr><td>1 MiB</td><td>1,048,576 bytes；介面可顯示為 1 MB。</td></tr>
      <tr><td>圖片化 PDF</td><td>每頁成為白底 JPG 後重建的有損 PDF，不保留原文件互動結構。</td></tr>
      <tr><td>有效產物</td><td>完整建立、格式／MIME／頁數等必要條件通過後才可下載的 Blob。</td></tr>
    </tbody></table></div>
  </section>
  <section id="requirements">
    <div class="section-heading"><p class="eyebrow">03 · Requirement model</p><h2>需求閱讀方式</h2>
      <p class="muted">每張卡片都有前置、強制行為、輸出、錯誤與驗收，並雙向連到 PRD 與 SDD。</p>
    </div>
    <div class="flow"><a href="prd.html#scope">來源 PRD</a><a href="#common">SRS 行為</a><a href="sdd.html#architecture">實作 SDD</a><a href="#verification">TEST 證據</a></div>
  </section>
  ${srsCards}
  <section id="error-catalog">
    <div class="section-heading"><p class="eyebrow">04 · Error recovery</p><h2>錯誤情境目錄</h2></div>
    <div class="notice"><ul class="compact-list">
      <li>合併少於兩檔；拆分頁碼空白、非法、反向或越界。</li>
      <li>圖片副檔名／MIME 不符、損壞、瀏覽器不支援輸出 MIME、Canvas 超限或編碼失敗。</li>
      <li>1 MiB 處理到最低安全尺寸仍超標；批次只有部分項目成功。</li>
      <li>PDF 損壞、加密、零頁、頁面無法渲染、ZIP／PDF 產生失敗或記憶體不足。</li>
      <li>圖片化未勾確認、輸出反而變大、處理中清除或新操作使舊結果失效。</li>
      <li>所有情境共同要求：中文明確提示、無假成功、無不完整下載、既有有效資料不被破壞、finally 清理。</li>
    </ul></div>
  </section>
  <section id="verification">
    <div class="section-heading"><p class="eyebrow">05 · Verification</p><h2>驗收與證據邊界</h2>
      <p class="muted">自動 QA、SDD 驗收紀錄與待驗證項目不可混為一談。</p>
    </div>
    <div class="decision"><ul class="compact-list">
      <li>Chrome 桌面 file:// 自動 QA：圖片 1 MiB、PDF 轉圖／合併／拆分、PDF 圖片化壓縮及外部請求稽核。</li>
      <li>基準 SDD 驗收紀錄但無獨立 QA：一般圖片轉換／ZIP／圖片轉 PDF、Markdown 編輯／安全／匯出／列印。</li>
      <li>待驗證：手機 viewport、Firefox／Safari／Edge、Markdown 列印跨瀏覽器結果與實際 GitHub Pages 部署。</li>
    </ul></div>
  </section>
  <section id="traceability">
    <div class="section-heading"><p class="eyebrow">06 · Traceability</p><h2>SRS 追溯矩陣</h2></div>
    <div class="table-wrap"><table><thead><tr><th>來源 PRD</th><th>系統需求</th><th>實作 SDD</th><th>證據</th></tr></thead><tbody>${srsMatrixRows}</tbody></table></div>
  </section>
  <section id="excluded">
    <div class="section-heading"><p class="eyebrow">07 · Excluded</p><h2>非現行系統需求</h2></div>
    <div class="notice"><p>Metadata 已移除；OCR、PDF 文字擷取、PDF 頁面縮圖、PDF 加密／解密、Service Worker／PWA 未核准／未排程；BMP 已取消。詳見 <a href="prd.html#out-of-scope">PRD 非範圍</a>，這些項目不得出現在現行 SRS-FR。</p></div>
  </section>
`;

const srsHtml = docShell({
  type: "SRS",
  title: "Document Tools 系統需求規格",
  description: "Document Tools 系統需求規格，定義可測的功能、錯誤與非功能需求。",
  lead: "把產品價值轉成可以驗收的系統行為，清楚列出前置、輸出、錯誤與證據，並雙向連接 PRD 與 SDD。",
  current: "srs",
  sectionNav: '<a href="#purpose">目的</a><a href="#terms">用語</a><a href="#requirements">閱讀方式</a><a href="#common">共通</a><a href="#image-requirements">圖片</a><a href="#pdf-requirements">PDF</a><a href="#markdown-requirements">Markdown</a><a href="#nonfunctional">非功能</a><a href="#error-catalog">錯誤</a><a href="#traceability">追溯</a>',
  body: srsBody,
  next: { href: "sdd.html", label: "下一份：SDD 技術設計" }
});

const sddDesigns = [
  {
    group: "common", id: "SDD-CMP-SHELL-001", title: "應用外殼與工作區",
    srs: ["SRS-FR-COM-001"],
    detail: "單一頁面以 data-workspace 分頁與 data-workspace-panel 面板組成；showWorkspace() 同步可見面板、ARIA 狀態、鍵盤焦點、location hash 與共用狀態列。",
    boundary: "圖片、PDF、Markdown 各自保存狀態；未知 Hash 回到 #image，不重新載入頁面。"
  },
  {
    group: "common", id: "SDD-FLW-NAV-001", title: "Hash 導覽流程",
    srs: ["SRS-FR-COM-001"],
    detail: "分頁 click 或方向鍵事件選定工作區，hashchange 再以同一解析規則顯示面板；history.replaceState 避免建立多餘歷史。",
    boundary: "Home／End／左右鍵可切換分頁；目前分頁是唯一 tabindex=0 的 tab。"
  },
  {
    group: "common", id: "SDD-CMP-RESOURCE-001", title: "下載與資源管理",
    srs: ["SRS-FR-COM-002", "SRS-ERR-COM-001", "SRS-NFR-PERF-001"],
    detail: "triggerDownload() 以 Blob 建立 Object URL、安全化檔名並觸發新檔下載；downloadUrlsByWorkspace 依工作區登錄網址，Entry 另保存預覽與處理結果 URL。",
    boundary: "下載後計時 revoke；清除與離開頁面再次回收。來源 File／bytes 不被覆寫，無有效 Blob 時不顯示可用下載。"
  },
  {
    group: "common", id: "SDD-FLW-CLEAR-001", title: "工作區清除流程",
    srs: ["SRS-FR-COM-002"],
    detail: "共用按鈕只向目前面板送出 workspace:clear；各模組清空自己的 Entry、控制值、結果、Object URL 與重型工作。",
    boundary: "其他工作區資料不變；PDF 清除會增加操作序號，使尚未完成的非同步結果失效。"
  },
  {
    group: "common", id: "SDD-FLW-ERROR-001", title: "錯誤隔離流程",
    srs: ["SRS-ERR-COM-001"],
    detail: "輸入先驗證，再建立產物；例外轉為可理解狀態，批次錯誤記在個別 Entry，只有完成且通過 MIME、大小或頁數條件的 Blob 能下載。",
    boundary: "catch 不宣稱成功，finally 一律復原 busy 狀態並釋放本次 Canvas、PDF.js 與暫存參照。"
  },
  {
    group: "image", id: "SDD-CMP-IMAGE-PIPELINE-001", title: "圖片解碼與 Canvas 管線",
    srs: ["SRS-FR-IMG-001", "SRS-FR-IMG-002"],
    detail: "decodeImageFile() 僅接受 PNG、JPEG、WebP；calculateOutputSize() 處理指定尺寸與等比；Canvas 依需要鋪 JPG 背景，再以 toBlob() 重新編碼並核對 Blob MIME。",
    boundary: "不支援 BMP；品質只對有損格式生效。無效尺寸、解碼、Canvas context 或實際 MIME 不符時拒絕結果。"
  },
  {
    group: "image", id: "SDD-CMP-IMAGE-OUTPUT-001", title: "圖片單張與批次輸出",
    srs: ["SRS-FR-IMG-003"],
    detail: "每個 Entry 分開保存一般轉換 Blob、格式、尺寸與 URL；單張使用共用下載器，多張成功結果依清單順序加入 JSZip。",
    boundary: "批次部分失敗仍保留成功項；ZIP 不加入錯誤或過期結果，設定變更會使舊結果失效。"
  },
  {
    group: "image", id: "SDD-CMP-IMAGE-TARGET-001", title: "1 MiB 目標壓縮器",
    srs: ["SRS-FR-IMG-004"],
    detail: "上限固定 1,048,576 bytes。原檔已達標時直接保留；超標先以原解析度嘗試目前格式與品質候選，再依實際 Blob 大小估算比例並逐步縮小，長邊最低安全值為 64 px。",
    boundary: "每次候選都核對 MIME 與 bytes；透明圖轉 JPG 使用選定背景。無候選達標時回報失敗，絕不以最接近結果冒充成功。"
  },
  {
    group: "image", id: "SDD-FLW-IMAGE-TARGET-001", title: "1 MiB 資料流",
    srs: ["SRS-FR-IMG-004"],
    detail: "Entry → 原檔門檻 → 原尺寸格式／品質候選 → 必要時等比縮圖 → MIME／bytes 驗證 → targetResult → 單張或達標 ZIP。",
    boundary: "逐張執行並更新狀態；每次候選 Canvas 在 finally 縮回 1×1，批次失敗不終止其餘圖片。"
  },
  {
    group: "image", id: "SDD-CMP-IMAGE-PDF-001", title: "圖片排序轉 PDF",
    srs: ["SRS-FR-IMG-005"],
    detail: "依 imageEntries 畫面順序建立 jsPDF；支援 A4、Letter、依圖片尺寸、直橫向、邊界，以及 contain／cover 版面。每張圖片先繪成白底 JPEG 再加入對應頁。",
    boundary: "cover 使用暫時裁切 Canvas；頁面建立後立即歸零 Canvas，最後輸出新 PDF Blob。"
  },
  {
    group: "pdf", id: "SDD-CMP-PDF-MANAGER-001", title: "PDF 來源管理器",
    srs: ["SRS-FR-PDF-001"],
    detail: "pdfEntries 保存 id、File、Uint8Array bytes 與 pageCount。載入先檢查 PDF 簽章，再用 pdf-lib 驗證頁數；清單支援拖放與上／下移。",
    boundary: "損壞、加密或零頁 PDF 不進入清單；交給 PDF.js 時先 slice bytes，避免 Worker 傳輸破壞合併／拆分來源。"
  },
  {
    group: "pdf", id: "SDD-CMP-PDF-MERGE-001", title: "PDF 合併",
    srs: ["SRS-FR-PDF-001"],
    detail: "至少兩個 Entry 才啟用；以 pdf-lib 依清單順序載入來源、copyPages() 複製全部頁面，最後 save() 為新 Blob。",
    boundary: "只有一檔時保持停用並顯示門檻；來源 PDF 不被修改。"
  },
  {
    group: "pdf", id: "SDD-CMP-PDF-SPLIT-001", title: "PDF 拆分與封裝",
    srs: ["SRS-FR-PDF-002"],
    detail: "parsePdfPageGroups() 產生零起算 pageIndexes；pdf-lib copyPages() 可將選頁合成單檔、逐頁分檔，或把逗號群組各自建立 PDF 後交給 JSZip。",
    boundary: "輸出遵守使用者指定頁序；任一群組非法時在產生檔案前停止。"
  },
  {
    group: "pdf", id: "SDD-FLW-PAGE-RANGE-001", title: "頁碼解析流程",
    srs: ["SRS-FR-PDF-002", "SRS-FR-PDF-003"],
    detail: "文字切成逗號群組，再解析單頁或起訖範圍，檢查整數、正向及來源頁數上限；拆分空白無效，PDF 轉圖片則由外層把空白展開為全部頁。",
    boundary: "即時驗證控制按鈕狀態；錯誤訊息包含來源總頁數，反向與越界不產生任何輸出。"
  },
  {
    group: "pdf", id: "SDD-CMP-PDF-RASTER-001", title: "PDF.js 點陣化服務",
    srs: ["SRS-FR-PDF-003", "SRS-FR-PDF-004"],
    detail: "loadPdfJsDocument() 使用內嵌 PDF.js 與複製 bytes；renderPdfPageImage() 依倍率及頁面 rotation 建立 viewport，JPG 先鋪白底，等待 renderTask 後以 Canvas.toBlob() 產生並核對 MIME。",
    boundary: "isEvalSupported:false、useWorkerFetch:false；每頁 finally 執行 page.cleanup() 並把 Canvas 歸零。"
  },
  {
    group: "pdf", id: "SDD-CMP-PDF-IMAGE-OUTPUT-001", title: "PDF 轉圖片輸出",
    srs: ["SRS-FR-PDF-003"],
    detail: "有效頁碼依指定順序逐頁呼叫 Raster Service；單頁直接下載，兩頁以上以輸出序號加補零來源頁碼命名並使用 JSZip STORE 封裝。",
    boundary: "狀態列顯示輸出頁與來源頁；清除或新操作使 runId 失效，不下載半成品。ZIP 完成前仍需保留各頁 Blob。"
  },
  {
    group: "pdf", id: "SDD-CMP-PDF-COMPRESS-001", title: "PDF 圖片化壓縮器",
    srs: ["SRS-FR-PDF-004"],
    detail: "固定預設為清晰 2×／JPEG 0.88、平衡 1.5×／0.76、較小 1×／0.60。逐頁渲染白底 JPG，Blob 轉 Uint8Array 後加入 unit=pt 的 jsPDF，依 scale=1 viewport 保存每頁尺寸、方向與原順序。",
    boundary: "這是有損點陣化，不保留可選文字、搜尋、連結、表單、註解、附件、書籤、數位簽章或無障礙結構；輸出不保證較小。"
  },
  {
    group: "pdf", id: "SDD-FLW-PDF-COMPRESS-001", title: "圖片化壓縮資料流",
    srs: ["SRS-FR-PDF-004"],
    detail: "來源與確認 → 載入 PDF.js → 逐頁 viewport／Canvas → 白底 JPEG Blob → Uint8Array → jsPDF addPage/addImage → 完整 Blob → 比較來源與輸出 → 由使用者下載新檔。",
    boundary: "每頁完成即釋放頁面 Canvas 與暫存參照；但 jsPDF 輸出前仍保留已嵌 JPEG，因此大型多頁文件仍受瀏覽器記憶體限制。"
  },
  {
    group: "pdf", id: "SDD-CMP-PDF-COMPRESS-UI-001", title: "圖片化確認與結果 UI",
    srs: ["SRS-FR-PDF-005"],
    detail: "執行按鈕前常駐資訊損失警告；只有勾選已理解並保留原始 PDF 才啟用。更換來源、清除或重載重設確認，切換預設使舊結果失效。",
    boundary: "結果顯示來源／輸出、縮減或增加比例、頁數與圖片化提示；輸出相等或較大時使用中性樣式並明列「輸出未縮小」。"
  },
  {
    group: "markdown", id: "SDD-CMP-MARKDOWN-001", title: "Markdown 編輯器",
    srs: ["SRS-FR-MD-001"],
    detail: "File.text() 載入 .md／.markdown 或文字檔至 textarea；輸入以 requestAnimationFrame 合併預覽更新，原始文字另以 text/markdown Blob 下載。",
    boundary: "讀檔失敗保留既有編輯內容；檔名經 safeBaseName() 正規化。"
  },
  {
    group: "markdown", id: "SDD-CMP-MARKDOWN-SANITIZE-001", title: "Markdown 清理管線",
    srs: ["SRS-FR-MD-002"],
    detail: "marked 以 GFM 同步解析，DOMPurify 再以明確 ALLOWED_TAGS 與 href/title 屬性白名單清理；sanitizedMarkdownHtml 是預覽與匯出的唯一 HTML 來源。",
    boundary: "不允許 img、video、iframe、style、事件屬性或其他自動載入資源。"
  },
  {
    group: "markdown", id: "SDD-SEC-MARKDOWN-001", title: "Markdown 內容安全",
    srs: ["SRS-FR-MD-002", "SRS-NFR-SEC-001"],
    detail: "DOMPurify 禁止未知協定，script、事件處理器與 javascript: URL 不進入 DOM；獨立輸出 HTML 另含 default-src none 與 img-src none CSP。",
    boundary: "一般安全連結可保留，但只有使用者主動操作才可能導覽；不允許預覽或輸出自動連線。"
  },
  {
    group: "markdown", id: "SDD-CMP-MARKDOWN-EXPORT-001", title: "Standalone HTML 匯出",
    srs: ["SRS-FR-MD-003"],
    detail: "createMarkdownExportDocument() 組合語系、viewport、獨立 CSP、內嵌排版 CSS 與已清理內容，產生 text/html Blob。",
    boundary: "不回讀未清理 Markdown HTML、不引用外部字型、圖片、CSS 或腳本。"
  },
  {
    group: "markdown", id: "SDD-FLW-MARKDOWN-PRINT-001", title: "列印／另存 PDF 流程",
    srs: ["SRS-FR-MD-004"],
    detail: "列印前同步安全預覽，套用 markdown-print-mode，呼叫 window.print()；afterprint 或保底計時器移除列印模式並恢復狀態。",
    boundary: "最終檔名、位置、頁面分割與對話框行為由瀏覽器控制，仍需跨瀏覽器人工驗證。"
  },
  {
    group: "security", id: "SDD-SEC-LOCAL-001", title: "本機處理邊界",
    srs: ["SRS-NFR-PRIV-001"],
    detail: "輸入以 File、ArrayBuffer、Blob 與記憶體 Entry 處理；沒有後端、CDN、API、遙測、廣告或網路降級路徑。",
    boundary: "內容不寫入 localStorage、IndexedDB 或 URL；重新載入即失去工作資料。"
  },
  {
    group: "security", id: "SDD-SEC-CSP-001", title: "最小權限 CSP",
    srs: ["SRS-NFR-SEC-001"],
    detail: "主文件 default-src 'none'、connect-src 'none'；只允許必要 inline script/style、blob:/data: 圖片與 blob: Worker，並禁止 object、frame、base 與 form action。",
    boundary: "PDF.js Worker 以外不放寬網路；檔案類型、PDF 簽章、Canvas 輸出 MIME 與安全 HTML 另做應用層驗證。script-src unsafe-inline 是單一 HTML 架構的必要設定（所有應用程式邏輯皆為 inline），不作為攔截惡意 inline script 的機制；防止 Markdown 內容注入變成可執行程式碼的責任在 DOMPurify 清理管線（見 SDD-SEC-MARKDOWN-001），不在 CSP。評估後不追求 hash-based CSP：對這個無後端、無 cookie、無 session 的離線工具，額外建置複雜度換來的邊際安全效益過低。"
  },
  {
    group: "lifecycle", id: "SDD-FLW-PDF-LIFECYCLE-001", title: "PDF.js Worker／Canvas／Blob 生命週期",
    srs: ["SRS-NFR-PERF-001"],
    detail: "ensurePdfJsWorker() 從 template 讀 Base64 classic Worker，解碼為 Blob URL、建立 Worker 並設為 GlobalWorkerOptions.workerPort。pdfBusy 防止 PDF 重型操作併發，pdfOperationRunId 使取消後的舊結果失效。",
    boundary: "完成、錯誤、取消、清除與 beforeunload 會取消 renderTask、destroy document/loadingTask、terminate Worker、清空 workerPort 並 revoke Worker URL；Canvas 逐頁歸零，下載與 Entry URL 各自回收。"
  },
  {
    group: "deployment", id: "SDD-DEP-SINGLE-HTML-001", title: "單一 HTML 封裝",
    srs: ["SRS-NFR-OFF-001"],
    detail: "最終 index.html 內嵌 CSS、應用 JavaScript、六個固定版本執行依賴與 PDF.js Worker；沒有執行時相對資產，可由 file:// 或 GitHub Pages repository 子路徑開啟。",
    boundary: "GitHub Pages 只是靜態託管；檔案仍只在瀏覽器處理。"
  },
  {
    group: "deployment", id: "SDD-DEP-BROWSER-001", title: "瀏覽器與響應式邊界",
    srs: ["SRS-NFR-COMP-001"],
    detail: "介面以原生 File、Blob、Canvas、Worker、URL、Print API 與響應式 CSS 實作；排序同時提供上移／下移按鈕，不強迫拖放。",
    boundary: "現有自動證據僅涵蓋 Chrome 桌面 file://；手機 viewport、Edge、Firefox、Safari 與 Pages 實際部署仍待驗證。"
  },
  {
    group: "deployment", id: "SDD-DEP-BUILD-001", title: "固定版本與可重現建置",
    srs: ["SRS-NFR-MAINT-001"],
    detail: "scripts/embed-dependencies.mjs 先核對 node_modules 實際版本；移除 sourceMappingURL、轉義 script 結束標記，以 esbuild 將 PDF.js 主程式與 classic Worker 打包，再重建明確 vendor region。",
    boundary: "npm run build:single 連續兩次產物雜湊必須一致；版本由 package.json／lock 固定，變更遵循提案、實作、歸檔與 append-only 留痕。"
  }
];

function designCard(item) {
  const srsLinks = item.srs.map((id) =>
    `<a href="srs.html#${id.toLowerCase()}">${id}</a>`
  ).join("");
  return `<article class="requirement" id="${item.id.toLowerCase()}">
    <div class="requirement-head">
      <div><span class="req-id">${item.id}</span><h3>${escapeHtml(item.title)}</h3></div>
      <span class="badge done">現行設計</span>
    </div>
    <p>${escapeHtml(item.detail)}</p>
    <div class="spec-field"><strong>邊界與清理</strong><span>${escapeHtml(item.boundary)}</span></div>
    <div class="link-row">${srsLinks}</div>
  </article>`;
}

const sddGroups = [
  ["common-components", "共通外殼與資源", "common"],
  ["image-components", "圖片元件與流程", "image"],
  ["pdf-components", "PDF 元件與流程", "pdf"],
  ["markdown-components", "Markdown 元件與流程", "markdown"],
  ["security-components", "安全設計", "security"],
  ["resource-lifecycle", "資源生命週期", "lifecycle"],
  ["deployment-components", "建置與部署", "deployment"]
];

const sddCards = sddGroups.map(([anchor, title, group]) => `
  <section id="${anchor}">
    <div class="section-heading"><p class="eyebrow">Design</p><h2>${title}</h2></div>
    <div class="cards">${sddDesigns.filter((item) => item.group === group).map(designCard).join("\n")}</div>
  </section>`).join("\n");

const dependencyRows = [
  ["JSZip", "3.10.1", "批次圖片、PDF 拆分與 PDF 轉圖 ZIP", "執行時"],
  ["jsPDF", "4.2.1", "圖片轉 PDF、圖片化 PDF 重建", "執行時"],
  ["pdf-lib", "1.17.1", "未加密 PDF 驗證、合併與拆分", "執行時"],
  ["marked", "16.4.1", "Markdown 解析", "執行時"],
  ["DOMPurify", "3.4.12", "Markdown HTML 白名單清理", "執行時"],
  ["PDF.js", "6.1.200", "PDF 載入、逐頁 Canvas 渲染", "執行時"],
  ["esbuild", "0.25.12", "PDF.js 主程式與 Worker 單檔打包", "僅建置期"]
].map((row) => `<tr>${row.map((cell) => `<td>${escapeHtml(cell)}</td>`).join("")}</tr>`).join("");

const evidenceRows = [
  ["TEST-RESOURCE-001／TEST-ERROR-001", "三套 qa/*.browser.mjs", "清除、部分失敗、損壞、加密、超界、記憶體與資源回收", "Chrome 桌面 file:// 已通過"],
  ["TEST-IMG-1MIB-001", "qa/image-under-1mb.browser.mjs", "PNG／JPG／WebP、背景、原尺寸、縮圖、下載、ZIP", "已通過"],
  ["TEST-PDF-MERGE-001／SPLIT-001／IMAGE-001", "qa/pdfjs-embed.browser.mjs", "合併門檻與頁序、拆分頁序、轉圖、旋轉、24 頁、中途清除", "已通過"],
  ["TEST-PDF-COMP-001／002", "qa/pdf-compress.browser.mjs", "三預設、混合尺寸、警告確認、未縮小、錯誤與 Worker 清理", "已通過"],
  ["TEST-BUILD-001", "npm run build:single＋離線 audit", "連續兩次相同雜湊、固定依賴、0 個已知漏洞", "已通過"],
  ["TEST-SHELL／IMG-CONVERT／IMG-BATCH／IMG-PDF／MD-*", "完成的 SDD tasks 驗收紀錄", "現行功能完成紀錄", "無獨立瀏覽器 QA"],
  ["TEST-RESPONSIVE-001／MD-PRINT-001", "尚無完整專用證據", "手機、其他瀏覽器、跨瀏覽器列印與 Pages 部署", "待驗證"]
].map((row) => `<tr>${row.map((cell) => `<td>${escapeHtml(cell)}</td>`).join("")}</tr>`).join("");

const sddTraceRows = srsRequirements.map((item) => {
  const design = sddDesigns.find((candidate) => candidate.id === item.sdd);
  return `<tr>
    <td><a href="prd.html#${item.prd.toLowerCase()}">${item.prd}</a></td>
    <td><a href="srs.html#${item.id.toLowerCase()}">${item.id}</a></td>
    <td><a href="#${item.sddAnchor}">${item.sdd}</a>${design ? "" : "（由同流程元件補充）"}</td>
    <td>${item.test}</td>
  </tr>`;
}).join("");

const sddBody = `
  <section id="document-control">
    <div class="section-heading"><p class="eyebrow">01 · Control</p><h2>文件控制與設計邊界</h2>
      <p class="muted">本文件描述 2026-07-29 的現行實作，不把歷史構想或未核准候選寫成已設計功能。</p>
    </div>
    <div class="spec-grid">
      <div class="spec-field"><strong>系統產物</strong><span>index.html，單一離線 HTML。</span></div>
      <div class="spec-field"><strong>實作語言</strong><span>HTML5、CSS、原生 JavaScript 與固定版本瀏覽器套件。</span></div>
      <div class="spec-field"><strong>上游規格</strong><span><a href="prd.html">PRD</a> 定義價值；<a href="srs.html">SRS</a> 定義可測行為。</span></div>
      <div class="spec-field"><strong>證據邊界</strong><span>自動 QA、SDD 驗收紀錄與待驗證環境分開登錄。</span></div>
    </div>
  </section>
  <section id="architecture">
    <div class="section-heading"><p class="eyebrow">02 · Architecture</p><h2>單一 HTML 架構</h2></div>
    <div class="flow"><span>File／Drop</span><span>工作區 Entry</span><span>驗證與設定</span><span>Canvas／PDF／Markdown 引擎</span><span>通過檢查的 Blob</span><span>本機下載</span></div>
    <div class="context-strip">
      <div><strong>表示層</strong>Hash 分頁、設定面板、即時驗證、狀態與下載控制。</div>
      <div><strong>處理層</strong>Canvas、pdf-lib、PDF.js、jsPDF、JSZip、marked、DOMPurify。</div>
      <div><strong>資源層</strong>File、Uint8Array、Blob、Object URL、Canvas、PDF.js Worker；只存在目前分頁記憶體。</div>
    </div>
    <div class="notice"><p>瀏覽器同時是執行環境與安全邊界。沒有後端資料庫、遠端服務、Service Worker 或持久儲存。</p></div>
  </section>
  <section id="data-model">
    <div class="section-heading"><p class="eyebrow">03 · Data</p><h2>主要資料模型</h2></div>
    <div class="table-wrap"><table><thead><tr><th>模型</th><th>主要欄位／狀態</th><th>生命週期</th></tr></thead><tbody>
      <tr><td>imageEntries[]</td><td>id、File、解碼 Image、width/height、originalUrl、一般 result、1 MiB targetResult、錯誤／進度</td><td>加入圖片至圖片工作區清除或離頁；設定變動只使對應結果失效。</td></tr>
      <tr><td>pdfEntries[]</td><td>id、File、Uint8Array bytes、pageCount</td><td>有效未加密 PDF 載入至 PDF 工作區清除；多個工具共用同一來源。</td></tr>
      <tr><td>PDF.js runtime</td><td>Worker、Worker URL、LoadingTask、DocumentProxy、RenderTask、operation runId</td><td>每次 PDF.js 操作建立；完成、失敗、取消、清除或離頁銷毀。</td></tr>
      <tr><td>compressedPdfResult</td><td>Blob、fileName、source/output size、pageCount、preset</td><td>成功處理後至來源／預設變動、清除或新操作。</td></tr>
      <tr><td>Markdown state</td><td>fileName、textarea source、sanitizedMarkdownHtml、render frame</td><td>當次分頁；清除時取消排程並重建空白預覽。</td></tr>
      <tr><td>downloadUrlsByWorkspace</td><td>workspace → Set&lt;Object URL&gt;</td><td>下載後計時、工作區清除或 beforeunload 時 revoke。</td></tr>
    </tbody></table></div>
  </section>
  ${sddCards}
  <section id="flow-summary">
    <div class="section-heading"><p class="eyebrow">04 · Data flow</p><h2>三工作區資料流摘要</h2></div>
    <div class="cards">
      <article class="requirement"><div class="requirement-head"><h3>圖片</h3><span class="badge done">本機</span></div><p>File → 解碼與 MIME 驗證 → imageEntries → Canvas 格式／尺寸／品質或 1 MiB 搜尋 → Blob MIME／bytes 驗證 → 單張、ZIP 或 jsPDF。</p></article>
      <article class="requirement"><div class="requirement-head"><h3>PDF</h3><span class="badge done">本機</span></div><p>File → 簽章與 pdf-lib 驗證 → pdfEntries → 合併／拆分，或複製 bytes 交給 PDF.js Worker → 逐頁 Canvas → 圖片／ZIP 或圖片化 jsPDF。</p></article>
      <article class="requirement"><div class="requirement-head"><h3>Markdown</h3><span class="badge done">本機</span></div><p>文字檔／textarea → marked → DOMPurify allowlist → 共用安全 HTML → 預覽、standalone HTML 或瀏覽器列印；原始 Markdown 可獨立下載。</p></article>
    </div>
  </section>
  <section id="dependencies">
    <div class="section-heading"><p class="eyebrow">05 · Dependencies</p><h2>固定版本依賴</h2></div>
    <div class="table-wrap"><table><thead><tr><th>依賴</th><th>版本</th><th>責任</th><th>階段</th></tr></thead><tbody>${dependencyRows}</tbody></table></div>
  </section>
  <section id="build-deploy">
    <div class="section-heading"><p class="eyebrow">06 · Build</p><h2>建置與部署流程</h2></div>
    <div class="flow"><span>固定 package/lock</span><span>核對 node_modules 版本</span><span>內嵌五套 UMD</span><span>esbuild PDF.js</span><span>Base64 classic Worker</span><span>重建 vendor region</span><span>hash／離線 QA</span></div>
    <div class="decision"><ul class="compact-list">
      <li>建置移除 source map 指向並安全轉義 literal script 結束標記。</li>
      <li>產物 CSP 維持 connect-src none；Worker 僅由同一 HTML 內嵌內容建立 blob: URL。</li>
      <li>部署到 GitHub Pages 時使用相對路徑；index.html 本身不依賴 repository 根目錄。</li>
    </ul></div>
  </section>
  <section id="verification">
    <div class="section-heading"><p class="eyebrow">07 · Verification</p><h2>驗證證據登錄</h2></div>
    <div class="table-wrap"><table><thead><tr><th>TEST</th><th>來源</th><th>涵蓋</th><th>狀態</th></tr></thead><tbody>${evidenceRows}</tbody></table></div>
  </section>
  <section id="limits-decisions">
    <div class="section-heading"><p class="eyebrow">08 · Decisions</p><h2>限制與已核准決策</h2></div>
    <div class="notice"><ul class="compact-list">
      <li>PDF 圖片化壓縮主要適合掃描／圖片型文件，不保證變小；資訊損失與確認流程是設計的一部分。</li>
      <li>Canvas 可逐頁釋放，但多頁 ZIP 在封裝前保留 Blob，jsPDF 在輸出前保留已嵌圖片；大型文件仍受瀏覽器記憶體限制。</li>
      <li>pdf-lib 不支援現行需求所需的 PDF 加密／解密；受密碼保護 PDF 直接拒絕。</li>
      <li>Metadata 已移除；BMP 已取消。OCR、PDF 文字擷取、頁面縮圖、加密／解密、Service Worker／PWA 未核准／未排程。</li>
      <li>Markdown PDF 採瀏覽器列印；工具不控制最終檔名、儲存位置與分頁差異。</li>
    </ul></div>
  </section>
  <section id="traceability">
    <div class="section-heading"><p class="eyebrow">09 · Traceability</p><h2>SDD 視角追溯矩陣</h2>
      <p class="muted">每個現行設計元件以上游 SRS 為責任邊界；補充流程元件可由元件卡片直接回到相同 SRS。</p>
    </div>
    <div class="table-wrap"><table><thead><tr><th>PRD</th><th>SRS</th><th>主要 SDD</th><th>TEST</th></tr></thead><tbody>${sddTraceRows}</tbody></table></div>
  </section>
`;

const sddHtml = docShell({
  type: "SDD",
  title: "Document Tools 軟體設計說明",
  description: "Document Tools 軟體設計說明，記錄單一離線 HTML 的架構、元件、資料流、資源生命週期、安全、建置與驗證設計。",
  lead: "說明現行實作如何滿足 SRS：從工作區與資料模型，到 Canvas、PDF.js Worker、Blob 清理、固定版本單檔建置與可追溯證據。",
  current: "sdd",
  sectionNav: '<a href="#document-control">控制</a><a href="#architecture">架構</a><a href="#data-model">資料</a><a href="#common-components">共通</a><a href="#image-components">圖片</a><a href="#pdf-components">PDF</a><a href="#markdown-components">Markdown</a><a href="#resource-lifecycle">生命週期</a><a href="#dependencies">依賴</a><a href="#verification">驗證</a><a href="#traceability">追溯</a>',
  body: sddBody,
  next: { href: "prd.html", label: "回到：PRD 產品需求" }
});

await mkdir(specsDirectory, { recursive: true });
await writeFile(path.join(specsDirectory, "srs.html"), srsHtml);
await writeFile(path.join(specsDirectory, "sdd.html"), sddHtml);
console.log(`Built specs/srs.html (${Buffer.byteLength(srsHtml)} bytes).`);
console.log(`Built specs/sdd.html (${Buffer.byteLength(sddHtml)} bytes).`);
