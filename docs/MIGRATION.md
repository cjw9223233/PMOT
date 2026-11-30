# 換電腦與換帳號操作清單

[回 README](../README.md) · [交接入口](HANDOVER.md) · [耦合盤點](PORTABILITY.md)

目標：只靠 Git 內的程式、文件、歷史資料，加上另行保管的合法憑證，即可重新建置。這不是自動搬遷工具；本文件未代表已替使用者轉移任何正式帳號。

## 先選情境

| 情境 | 需要做什麼 | 正式站影響 |
| --- | --- | --- |
| 只換電腦或 AI 帳號 | clone、安裝工具、重新登入、讀規則、離線建置驗證 | 雲端排程持續執行，不需更換 Worker 或重設所有金鑰。 |
| 換維護者，保留服務帳號 | 授予最小必要權限、重新登入、交接金鑰保管責任 | repo／網址通常不必改，個人 token 可能需輪替。 |
| 轉移 GitHub repo 擁有者 | 正式 transfer 或建立新 repo、確認平台設定、修改耦合與 Worker token | Pages 與前端收據網址必須查核。 |
| 換 Cloudflare 帳號 | 建立新 Worker、secrets、部署授權、改網址、驗證後切換 Cron | workers.dev 網址可能更換。 |

## 一、搬遷前準備

- [ ] 記下 main commit、目前雙站網址、最新報告日期、最近成功 run 與已知限制，保存至日期化驗收。
- [ ] 確認本機修改已提交或另行備份，不將工作目錄覆蓋到新 clone。
- [ ] 確認 GitHub 與 Cloudflare 至少有一位可操作設定的負責人，登入恢復方式與金鑰另存私人密碼管理器。
- [ ] 如需長期保存，另下載將到期的 Actions timing artifact；目前工作流程保留 30 天。Git 內的 audits 不會自動保存所有平台日誌。
- [ ] 確認不需搬 `.venv`、`node_modules`、`.wrangler`、個人 OAuth 檔或聊天資料；這些應在新環境重建。

## 二、換電腦／AI 帳號：不改正式資源

安裝 Git、Python 3.12、Node.js 22、GitHub CLI。Python 環境細節見 [快速上手](GETTING_STARTED.md)。下列 PowerShell 指令在自己選擇的工作資料夾開始，`<REPOSITORY_URL>` 換成實際 repo HTTPS URL，不要照打尖括號：

```powershell
git clone <REPOSITORY_URL> PMOT
Set-Location PMOT
git status --short
git remote -v
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install tzdata
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pmot build
Push-Location cloudflare
npm ci
npm test
npm run dry-run
Pop-Location
.\.venv\Scripts\python.exe -m http.server 8000 --bind 127.0.0.1 --directory site
```

開啟 `http://127.0.0.1:8000/`，檢查六項章節、最新內容、歷史日期選擇、回到最新、手機寬度與列印。完成後 Ctrl+C 停止。macOS／Linux 使用 `python3.12` 建 venv，之後改用 `.venv/bin/python`；不複製 Windows venv。

- [ ] 新 AI 助手讀 AGENTS、README、HANDOVER，再處理任務。
- [ ] `gh auth login --hostname github.com --git-protocol https --web`，再 `gh auth status` 確認帳號。Git 的 user.name／email 是提交署名，不代表已登入。
- [ ] 只有需要 Cloudflare 管理時，在 `cloudflare` 內 `npx wrangler login`、`npm run whoami`；確認所選帳號。OAuth 失敗先排查網路與系統憑證，不關閉 TLS 驗證。
- [ ] `git status --short` 檢查 build 是否改動首頁。不要把歷史日期差異當新行情，或為安裝驗證執行 `update`。

只換電腦到此即可，雲端排程不靠新電腦持續開機。不能因新機未登入 Wrangler 就宣稱雲端排程停止。

## 三、平台設定與機密清單

| 名稱 | 設定位置 | 用途／權限 | 換帳號處理 |
| --- | --- | --- | --- |
| CLOUDFLARE_API_TOKEN | GitHub Repository **secret** | 部署 Worker；帳號範圍的 Workers Scripts Edit、Account Settings Read，參照已驗證設定指南 | 新 Cloudflare 帳號建立新授權並輪替。 |
| CLOUDFLARE_ACCOUNT_ID | GitHub Repository **variable** | 部署目的帳號識別碼，非秘密 | 改為目標帳號；僅新增同名 secret 不符合目前 workflow。 |
| GITHUB_TOKEN | Cloudflare Worker **secret** | fine-grained token，目標 repo Actions read/write、Contents read；Metadata 隨平台必要權限 | 更換擁有者／repo 後重新核對 resource owner、repo 選取、核准與效期，必要時重建。 |
| CHECK_TOKEN | Cloudflare Worker **secret** | 保護 POST /check，供授權查核 | 新環境設定新的隨機值，交接給指定維護者。 |
| github.token／GH_TOKEN | GitHub Actions 執行時自動提供 | 依 workflow 取得 repo／Pages 權限 | 不手動建立同名個人 secret 取代它。 |

保管責任：GitHub 管理者負責 repo Secrets／Variables 與 Pages；Cloudflare 管理者負責帳號、Worker secrets 與部署 token；交接時在私人保管系統指定實際人員。不得把 token 值寫入驗收、Issue、shell 指令參數或截圖。

## 四、換 GitHub 帳號／repo

1. [ ] 決定原 repo 的 **正式 transfer** 或 **全新 repo**。Transfer 可保留歷史與多項平台關聯；新 clone／fork 不等於搬好設定。官方指出 transfer 會保留 secrets 等關聯，但其權限是否仍適用目標帳號必須實際檢查，不假設金鑰自動可用。見 [GitHub transfer 文件](https://docs.github.com/en/repositories/creating-and-managing-repositories/transferring-a-repository)。
2. [ ] 記錄維護窗口。切換期間暫停舊 Worker Cron 與不再使用的舊 repo 排程，避免兩套系統同時查行情。先保存原設定；Cloudflare 可用 `triggers.crons = []` 暫停，停用操作不在本次文件工作中執行。
3. [ ] 由有權限者完成 transfer／建立新 repo；本機 `git remote set-url origin <NEW_REPOSITORY_URL>`，`git remote -v` 核對。維持 main，若改分支須同步所有設定。
4. [ ] 逐項修改 [PORTABILITY](PORTABILITY.md) 中的正式設定：Wrangler vars、前端收據 URL／Actions 正規式、雙站驗證網址、產生器專案連結、README／現行指南／prompt 副本。不要改寫舊 audits 或舊 run URL。
5. [ ] Settings → Pages → Source 選 **GitHub Actions**；確認 Actions 啟用、workflow 宣告的寫入權限可用、`github-pages` environment 與分支保護允許自動提交及部署。
6. [ ] 確認 Repository secret `CLOUDFLARE_API_TOKEN`、variable `CLOUDFLARE_ACCOUNT_ID` 存在且對應目標服務。新 repo 逐項重設，transfer 則逐項驗證；不可讀出秘密值當證據。
7. [ ] 在 Cloudflare Worker 重新設定可操作目標 repo 的 `GITHUB_TOKEN`；不要假設舊個人 token 跟著 repo 擁有權移轉。
8. [ ] 跑本機測試與新 repo PR CI，使用下一節的 rebuild-only 流程重新驗證公開站；不要把複製過來的 `.pmot/deployment.json` 當新環境成功證明。

目前前端直接讀公開 GitHub raw 收據，部署也依賴 Pages。若改為私有 repo，需另行評估方案／收據公開方式；不能把具讀權的 token 放進瀏覽器。

## 五、換 Cloudflare 帳號／Worker

1. [ ] 在目標帳號確認可用的 workers.dev 子網域，記錄目標 Worker 名、實際網址與 Account ID。
2. [ ] 設定新帳號的部署 API Token 至 GitHub secret，Account ID 至 GitHub variable。詳細操作見 [逐步指南](CLOUDFLARE_DEPLOY_STEP_BY_STEP.md)。
3. [ ] 修改 `cloudflare/wrangler.jsonc` 的 name／SITE_URL，及雙站驗證器、README 等相關現行入口。保留 `ASSETS`、`/health`、`/check` 路由及 `../site` 資產目錄。
4. [ ] 首次在新帳號建立 Worker 時使用暫時關閉 Cron 的設定，先設定執行期 secrets，再驗證站點；不要開著 Cron 測試尚未具備 token 的 Worker。`wrangler secret put` 如提示建立新 Worker，核對 name 與帳號後才操作。
5. [ ] 在 `cloudflare` 目錄重新登入、確認帳號，執行 `npx wrangler secret put GITHUB_TOKEN` 及 `npx wrangler secret put CHECK_TOKEN`，在提示內直接輸入，勿貼入聊天。
6. [ ] 使用 Actions 的 rebuild-only 發布同一快照至新雙站，核對新 Worker 的 secrets **名稱**、公開健康端點與受保護查核。
7. [ ] 驗證後恢復原五個 Cron 時槽；確認新環境啟用且舊環境已停用。最後才撤銷舊 token／移除舊服務，避免尚未交付就失去回復能力。

Wrangler 的 Account ID 可由環境變數提供；Cron、資產與 vars 存於 Git，但 secrets 是獨立的平台設定。[Wrangler 設定](https://developers.cloudflare.com/workers/wrangler/configuration/)、[Worker secrets](https://developers.cloudflare.com/workers/configuration/secrets/)。遷移前再確認官方介面與權限需求。

## 六、遷移後驗收：不能只看綠燈

在目標 repo checkout 根目錄，以目前 remote 為準手動觸發，不把 repo 寫死：

```powershell
gh workflow run daily-report.yml --ref main -f trigger_source=manual -f rebuild_only=true
gh run list --workflow daily-report.yml --limit 5
```

記下新 run ID，執行 `gh run watch <RUN_ID> --exit-status`；需要失敗日誌時 `gh run view <RUN_ID> --log-failed`。先核對所操作的是目標 repo。

- [ ] 新 run 的 build 與雙站 deploy 成功；公開驗證步驟通過，收據 targets 的網址是新站且兩者 verified。
- [ ] 新收據 run_id／attempt／報告與網站 hash 和本次快照相符；完成時間是真實新時間。搬遷時晚於 09:00 不能改成準時。
- [ ] 兩站首頁、清單、最新內容、歷史頁、CSS／JS 可用；/health 回 200，無授權 POST /check 回 401。授權 /check 的 late／休市／未確認狀態依實際情況判讀，不要求一律 200。
- [ ] 首頁自動載入最新內容，歷史選擇不被背景更新覆蓋，回到最新可恢復；手機無橫向溢出。
- [ ] 查核下一個交易日的真實 Cloudflare 喚醒、補跑決策與兩站完成時間，是否早於 09:00 分別記錄。
- [ ] 查核下一個非交易日正確略過。未遇到真實排程、休市或日期切換就寫待驗證，不拿手動測試取代。
- [ ] 把 commit、PR、run URL、各階段台北時間、站點與限制寫入 `docs/audits/`，更新 README 現行入口。

## 七、失敗回復與收尾

保留舊系統的設定和已驗證版本；新站未通過時先停新 Cron，回復舊版本／舊帳號設定及排程，人工補跑並公開查核。回復程式不等於回復平台 Secrets，兩者分別確認。避免舊、新系統同時啟用排程；不 force push、不刪歷史報告、不偽造成功收據。

交接完成後撤銷不再需要的個人 token 與成員權限，在私人保管系統更新責任人與金鑰效期；Git 只保留完成日期與非機密驗收證據。
