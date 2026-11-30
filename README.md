# PMOT｜台股開盤前外部市場觀察

沿用已確認的 HTML 版型，將美股三大指數、台積電 ADR、費城半導體、台指期夜盤、美國 10 年期公債殖利率與美元指數整理為單頁網站。

## 長期維護與交接

換 AI 帳號或電腦，先讀 [AGENTS 長期規則](AGENTS.md) 與 [交接入口](docs/HANDOVER.md)。換 GitHub／Cloudflare 帳號前，依 [遷移操作清單](docs/MIGRATION.md) 與 [耦合盤點](docs/PORTABILITY.md) 逐項確認；重要原因記在 [決策紀錄](docs/DECISIONS.md)。規則、文件與證據隨 Git 保存，金鑰另行保管。[本次交接文件驗收](docs/audits/2026-11-30-handover.md)。

## 第一次進入專案

目標是 30 分鐘內完成「執行測試 → 重建既有報告 → 開啟本機網站」。先依[新手快速上手](docs/GETTING_STARTED.md)操作；只閱讀報告可直接開啟下方網站。

| 你想完成的事 | 閱讀文件 |
| --- | --- |
| 用流程圖看懂全部自動化，以及 Actions、Python、前端與 Codex 的分工 | [自動化流程圖與分工](docs/AUTOMATION.md) |
| 從零安裝、啟動網站、完成第一個練習 | [新手快速上手](docs/GETTING_STARTED.md) |
| 看懂 Git、PR、commit、Squash 與合併／部署差異 | [Git 協作新手教學](docs/GIT_COLLABORATION.md) |
| 交接時記錄版本、來源時間、完成證據、未知與下一步 | [可驗證交接範本](docs/HANDOVER_TEMPLATE.md) |
| 依新版 Policies 介面逐步設定 Cloudflare Token、GitHub Secret、部署與維護 | [Cloudflare 部署逐步指南](docs/CLOUDFLARE_DEPLOY_STEP_BY_STEP.md) |
| 設定 Cloudflare 免費獨立觸發、金鑰、交付查核與驗收 | [Cloudflare 新手設定](docs/CLOUDFLARE_SETUP.md) |
| 理解首頁最新模式、保留歷史選擇與每日雙站部署 | [最新報告網站](docs/LATEST_SITE.md) |
| 理解程式模組、資料流與自動產物 | [架構與資料流程](docs/ARCHITECTURE.md) |
| 看懂 JSON、單位、日期與市場訊號 | [資料規格與判讀規則](docs/DATA_GUIDE.md) |
| 查詢今天為何沒更新、手動執行或回復舊報告 | [維運與故障排除](docs/OPERATIONS.md) |
| 改版面、加來源、寫測試與提交 PR | [開發與發版指南](docs/DEVELOPMENT.md) |
| 了解已知限制、優先順序與驗收目標 | [發展路線與已知限制](docs/ROADMAP.md) |

核心 Python 程式、前端 JavaScript、工作流程與測試已加入繁體中文教學註解。建議閱讀順序：入口 `pmot/__main__.py` → 查詢 `pmot/http.py` → 來源驗證 `pmot/sources.py` → 報告 `pmot/render.py` → 歷史切換 `site/assets/app.js`。

## 網站與執行方式

- 主站：[Cloudflare](https://pmot-independent-trigger.cjw-9223233.workers.dev/)；同步保留 [GitHub Pages](https://cjw9223233.github.io/PMOT/)。
- 排程：每天 **08:00 Asia/Taipei** 主排程，**08:17、08:37** 補跑，先查核 TWSE 官方年度休市行事曆與新聞公告。正常交易日產出新報告，休市日保留最近報告。
- 首頁為最新報告；日期選單可切換歷次報告，支援手機、章節導覽、分享選定日期與列印。
- 每項區分【事實】【解讀】【不確定性】，附來源、實際日期時間、單位及計算口徑。無法確認的資料不補值。
- 行情查詢不需要 API 金鑰或 LLM，本地電腦不必持續開機。Cloudflare 獨立觸發另外需要專用 GitHub token 與查核密碼；解讀仍為固定規則。

## 自動更新流程

`GitHub Actions → 交易日與公告查核 → 獨立來源查詢 → 日期／時段／單位驗證 → HTML + JSON → Git commit → GitHub Pages + Cloudflare → 雙站公開驗證 → 成功收據`

專案另提供 `cloudflare/` 免費 Worker：台北 08:00、08:10、08:30 獨立喚醒／條件補跑，08:45、08:55 查核收據與公開網站。GitHub 原三時槽保留。程式合併不代表已上線，必須另完成 Cloudflare 登入、Secret 與部署；步驟見[設定指南](docs/CLOUDFLARE_SETUP.md)。

本專案的 Worker 已於 **2026-11-20 啟用 Cron**：[基本健康端點](https://pmot-independent-trigger.cjw-9223233.workers.dev/health)。初次設定見[上線紀錄](docs/audits/2026-11-20-cloudflare-activation.md)；[11/25 驗收](docs/audits/2026-11-25-cloudflare-site.md)已記錄當日 Cloudflare 喚醒、08:01:09 原報告交付，以及 09:48:30 網站改版雙站發布。未來交易日的時效仍須持續核對。

[11/20 初次驗收](docs/audits/2026-11-20-cloudflare-acceptance.md)保留當時尚未到首個排程時槽的查核結果，不代表目前服務狀態。

[11/21～11/25 每日更新查核](docs/audits/2026-11-25-daily-automation.md)：三個交易日原報告於 09:00 前交付；雙站網站在 11/25 才上線，後續交易日雙站時效仍待實際驗收。

程式使用 Python 3.12 標準函式庫；Windows 若缺 IANA 時區資料，需要在虛擬環境安裝 `tzdata`，步驟見快速上手。行情來源可能限流；每一項各自失敗時列「資料未確認」。全部市場來源失敗、交易日無法確認或近期有需人工判讀的休市公告時，會在產出新報告前停止。官方新聞清單的異動檢查採保守門檻，可能需要人工確認；不得把未確認狀態當作正常開市。檔案寫入中斷的限制與恢復方式見維運手冊。

GitHub 排程可能延遲，**08:00 是觸發時間，不是保證完成時間**。報告以實際完成與資料截止時間為準；逾 09:00 時自動標示。公開儲存庫的排程可能因長期無活動而停用，需於 Actions 檢查狀態。[GitHub 排程說明](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

補跑會先查交易日：今日尚無報告才查新行情；已有快照但沒有相符的部署成功收據，就重用快照重試；已成功部署則略過。同次部署最多嘗試兩次。時間證據、收據與故障恢復見 [每日交付機制](docs/DELIVERY.md)。

## 本機使用

以下為已備妥 Python 與時區資料後的指令速查；新手請先完成[環境建置](docs/GETTING_STARTED.md)。在專案根目錄執行。

```powershell
python -m unittest discover -s tests -v
python -m pmot build       # 僅以既有報告重建首頁，不查詢新行情
python -m pmot update      # 依台北當日日期查詢、確認交易日才建立新報告
python -m http.server 8000 --directory site
```

開啟 `http://localhost:8000`。歷史切換需要 HTTP 伺服器；直接開 HTML 仍可閱讀預先產出的最新內容。

## GitHub Pages 設定

儲存庫 **Settings → Pages → Source → GitHub Actions**。需啟用 Actions，允許此工作流程使用 `contents: write`、`pages: write`、`id-token: write`。資料更新流程先通過測試，才儲存報告並發佈。可在 Actions 手動執行 `Daily market report and GitHub Pages` 驗證最新一次資料抓取。

## 專案結構

- `pmot/`：查詢、資料驗證、規則判讀與 HTML 產生器。
- `site/`：可直接部署到 Pages 的靜態網站。
- `site/data/`：各次報告內容、結構化報價、來源查核紀錄與報告清單。
- `site/reports/`：每次報告的獨立 HTML；不覆寫歷史報告。
- `tests/`：交易日、時段、日期、期貨合約、殖利率單位與缺漏保護測試。
- `docs/`：上手、架構、資料、維運、開發與發展路線文件。
- `台股開盤前外部市場觀察清單_prompt.md`：完整報告規格；`site/prompt.md` 保留副本，網站不提供 prompt 檢視入口。

初始歷史報告為 2026-11-04 09:08:56 的手動試跑，保留原始資料時點與限制；不是新的自動更新結果。

本報告是市場觀察工具，不是保證行情方向的預測，也不是個別股票的買賣建議。
