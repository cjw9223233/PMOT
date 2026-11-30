# 帳號、網址與路徑耦合盤點

[回交接入口](HANDOVER.md) · [遷移操作清單](MIGRATION.md)

盤點日期：2026-11-30。依 Git 追蹤內容檢查，不讀取登入憑證或秘密值。此表記錄目前狀態，尚未把所有固定值集中成單一設定檔。

| 位置 | 固定值／依賴 | 換電腦 | 換帳號或網址時 |
| --- | --- | --- | --- |
| `cloudflare/wrangler.jsonc` | Worker name；GITHUB_OWNER／REPO／REF／WORKFLOW；SITE_URL／PAGES_URL | 不必改 | 改為新 repo、分支、Worker 與實際網址；保留資產 binding 和原 Cron。 |
| `cloudflare/scripts/verify-sites.mjs` | PUBLICATION_TARGETS 兩個正式網址 | 不必改 | 必改，否則仍驗證舊站並導致發布驗證失敗。 |
| `site/assets/app.js` | raw.githubusercontent.com 的收據網址、Actions run URL 的帳號／repo 正規式、main 分支 | 不必改 | 必改兩處；不能只改 fetch 而漏掉安全連結檢查。私有 repo 無法直接公開讀 raw 收據。 |
| `pmot/render.py` | GitHub 專案側欄網址 | 不必改 | 修改來源並重建首頁；既有歷史 HTML 外框需另行處理，不改行情。 |
| `site/index.html`、`site/reports/*.html` | 產生時的 GitHub 專案網址 | 不必改 | 首頁由 build 更新；歷史頁若要更新外框，只替換精確的專案連結並驗證內容不變。 |
| `.github/workflows/*.yml` | main、daily-report.yml、github-pages environment、concurrency 名稱 | 不必改 | repo 身分主要由 GitHub context 動態讀取；改分支／workflow 名需逐項同步。 |
| GitHub 平台設定 | Pages source／environment 保護、Actions 權限、secret 與 variable | 重新登入即可 | 不在 Git 中，逐項確認／重建；不要假設 fork、clone 會複製。 |
| Cloudflare 平台設定 | account、workers.dev 子網域、部署金鑰、執行期 secrets、Cron 啟用狀態 | 重新登入即可 | 新帳號重新建立與授權，Workers 網址可能改變。 |
| `cloudflare/test/*.test.mjs` | 舊帳號／網址作為合成 fixture | 不必改 | 不是正式設定。修改正式預設時確認測試仍覆蓋新設定，不能拿 fixture URL 部署。 |
| README、現行操作文件、根目錄 prompt／site 副本 | 現行 repo／網站與教學範例 | 說明路徑改為相對使用 | 更新現行入口；有日期的 audits 與歷史來源／run URL 保留原值。 |
| 根目錄 prompt「2026-11-04」本機交付段落、`site/prompt.md` 副本 | 原電腦 D 槽路徑與未追蹤範例 | 不作為雲端前置條件 | 視為早期人工交付規則；現行雲端流程見 AGENTS／ARCHITECTURE。不要重新建立本機每日排程。 |

正式 Python 以 `Path(__file__).resolve().parents[1]` 推導 repo 根目錄；工作流程使用 runner 工作目錄與 RUNNER_TEMP。未發現正式 `pmot/`、`cloudflare/`、`.github/`、`site/assets/` 執行程式引用 `D:\Downloads\PMOT` 或原使用者目錄。這不代表其他作業系統已全部實機驗收。

目前 Cloudflare 帳號 ID `dcdc6dd83b0f815de3d5ef4dd7657422` 出現在設定教學中；執行期由 GitHub **Repository variable** `CLOUDFLARE_ACCOUNT_ID` 提供。識別碼不是金鑰，換帳號時仍必須更換該 variable。

## 重新盤點的方法

在 repo 根目錄執行，僅搜尋已追蹤文字，不掃 `.dev.vars`、`.env` 或 Wrangler 登入檔：

```powershell
git grep -n -I -E 'cjw9223233|cjw-9223233|dcdc6dd83b0f815de3d5ef4dd7657422' -- pmot cloudflare .github site/assets README.md docs
git grep -n -I -F 'D:\Downloads\PMOT' -- pmot cloudflare .github site/assets docs '*.md'
git grep -n -I -E 'raw.githubusercontent.com|workers.dev|github.io|GITHUB_OWNER|GITHUB_REF|PUBLICATION_TARGETS' -- pmot cloudflare .github site/assets
```

有命中不等於錯誤：分清正式設定、測試 fixture、操作範例和不可改寫的歷史證據。帳號轉移時不要全 repo 盲目取代，否則會污染舊 Actions run、來源紀錄與驗收證據。

## 後續改善

可另案將 repo 身分與正式站網址集中管理，再由建置產生前端設定；需保留收據來源與連結驗證的安全限制、兩站精確比對及遷移測試。本次只完成盤點與交接，不重構正式部署設定。
