# Git 協作、PR 與合併部署：新手教學

[回 README](../README.md) · [實作與發版指南](DEVELOPMENT.md) · [長期規則](../AGENTS.md)

讀完本篇，你應能回答：修改存在哪裡、PR 如何包含 commit、Squash 後為何出現新編號，以及什麼時候才算網站已上線。全篇以 PMOT 為例；指令在已下載專案的根目錄執行。

## 1. 先認識版本管理的角色

把專案想成一本共同編輯的手冊：Git 記錄歷史，GitHub 保存遠端副本與協作討論。

| 名詞 | 意思 | PMOT 例子 |
| --- | --- | --- |
| Repository／repo | 專案檔案與版本歷史 | GitHub 上的 PMOT。 |
| Commit／提交 | 有作者、說明、父提交與編號的一次版本紀錄 | 新增交接文件；編號可縮寫成 `f54db9d`。 |
| Branch／分支 | 指向某個提交、隨新提交往前移的名稱 | `main` 為正式主線；`codex/文件主題` 為工作分支。 |
| Push | 將本機提交與分支更新送到遠端 | 本機 commit 不等於 GitHub 已收到。 |
| Pull Request／PR | 請求把工作分支修改合併到目標分支的協作紀錄 | PR #15 的目標是 main。 |
| Merge／合併 | 把修改整合到目標分支 | 人工 PR 預設採 Squash and merge。 |
| CI | 自動測試與建置檢查 | PR 的 test、worker 檢查。 |
| Deploy／部署 | 將產物發布到可供訪客使用的服務 | 發布至 Pages 與 Cloudflare。 |

分支不是另一個實體資料夾。切換分支時，Git 會更新目前資料夾的檔案，因此切換前先保存並確認未提交工作。

## 2. 一個 PR 可以有多個 commit

Commit 是修改過程中的版本存檔；PR 把這些修改集中在同一個討論、測試與審查入口。PR 不是 commit，也不是程式碼的另一份備份。

例如先 commit「新增文件」，再 commit「修正連結」，兩次可以屬於同一張 PR。開 PR 後繼續向同一個工作分支 push，PR 會跟著更新，不需要每次另開一張。

| GitHub 頁籤／狀態 | 新手應該看什麼 |
| --- | --- |
| Overview／Conversation | 為何修改、討論、合併結果與時間。介面名稱可能不同。 |
| Files changed | 最終修改哪些檔案及文字；合併前最值得檢查。 |
| Checks | 本次版本的 CI 是否通過；不能只看前一個 commit 的綠燈。 |
| Commits | 中間做過哪些版本存檔。 |
| Open／Closed／Merged | 待處理／已關閉但未必合併／已合併。Closed 不等於 Merged。 |

## 3. PMOT 的人工協作規則

```mermaid
flowchart LR
    A[同步 main] --> B[建立工作分支]
    B --> C[修改並 commit]
    C --> D[Push 並開 PR]
    D --> E[檢查差異與最新 CI]
    E --> F[Squash and merge]
    F --> G[刪除完成的工作分支]
    G --> H[本機同步 main]
```

- 一項可獨立說明的工作使用一個短期分支與 PR，避免混入無關修改。AI 工作分支用 `codex/` 前綴。
- 人工變更先在工作分支完成，通過相關檢查再合併；預設採 Squash，合併後刪工作分支。需要保留逐筆歷史時另說明理由。
- main 可能隨每日報告自動前進，合併前確認差異與衝突。衝突不能用 force push 或丟棄自動報告解決。
- 不提交秘密，不修改歷史報價，不覆寫他人未提交工作，不使用 `[skip ci]` 跳過人工 PR 檢查。
- 合併後從最新 main 開下一個分支，不沿用已 Squash 的舊工作分支。

**自動化例外：** 每日 Actions 直接將報告、交易日查核與部署收據提交 main，並以 `[skip ci]` 避免自動提交重複觸發流程。這不是人工修改可以任意直推 main 的理由。角色分工見 [AUTOMATION](AUTOMATION.md)。

**規則與平台設定不同。** 2026-11-30 查核時，GitHub 同時允許三種合併方式，main 的 `protected=false`、沒有 repo ruleset，且全域「合併後自動刪分支」未啟用。目前靠維護流程選用 Squash 與刪分支，不代表 GitHub 已強制要求審查或測試。日後變更設定時更新此段日期；本文件不會自行改動平台權限。

## 4. 三種合併策略

假設 PR 中有兩筆 commit：

| 合併選項 | main 的結果 | 取捨 |
| --- | --- | --- |
| Create a merge commit | 保留原提交，再建立合併提交 | 完整保留分支歷史，但主線較複雜。 |
| Squash and merge | 將整組修改變成一筆新提交 | PMOT 人工 PR 預設；主線容易按完整工作追蹤。 |
| Rebase and merge | 逐筆接上修改，產生新提交編號，沒有額外合併提交 | 保留分步修改、歷史呈直線，需理解歷史重寫。 |

Squash 後，中間提交仍可從 PR 追查，但不再各自成為 main 的歷史節點。編號代表整筆提交的身分，不只代表檔案內容；合併方式改變了歷史關係，編號也會不同。參考 [GitHub 官方合併說明](https://docs.github.com/en/pull-requests/reference/pull-request-merges)。

## 5. PR #15 實例：兩筆提交變成一筆

[PR #15](https://github.com/cjw9223233/PMOT/pull/15) 的工作分支為 `codex/handover-rules`，目標分支 main。

| 階段 | Commit | 工作內容 |
| --- | --- | --- |
| 工作版本 1 | `f54db9d` | 建立長期規則、交接與遷移文件。 |
| 工作版本 2 | `713f9dd` | 補上 PR 與 CI 證據入口。 |
| Squash 後正式版本 | [`376c0d8`](https://github.com/cjw9223233/PMOT/commit/376c0d81149ce7e320feb3c666c8854c9cbd8f7e) | 整合兩筆修改，以 `(#15)` 關聯回 PR。 |

main 以 `376c0d8` 保存這次成果，PR 的 Commits 頁保留原本兩筆工作提交。合併後工作分支已刪除。本機比較 `713f9dd` 與 `376c0d8` 的檔案樹沒有差異；這個「完全相同」是本例的驗證結果，不是所有 PR 都可直接假設。

### 黃色提示是否代表遺失？

打開原工作提交可能看見：

> This commit does not belong to any branch on this repository, and may belong to a fork outside of the repository.

意思是這個原提交不在目前儲存庫任何分支的歷史中，也可能屬於外部 fork。這是通用提示，不是在宣告本次有外部 fork。

PR #15 的原因已查明：原分支已刪，main 保存的是 Squash 新提交。修改沒有遺失，不需重新合併或建立分支來消除提示。其他情況若未確認已合併，應先看 PR 結果、目標分支與檔案差異，不能一律忽略提示。

需要正式版本，開 [main](https://github.com/cjw9223233/PMOT/tree/main)；查修改過程，開 PR；分享某次正式修改，使用合併後 commit 連結。不要只靠原工作提交連結交接成果。

## 6. 合併與部署：在專案哪裡看規則？

合併表示修改進了 main。部署表示網站服務已收到產物；兩者之間還有測試、建置、發布及公開驗證，可能失敗或被略過。

| 事件／修改範圍 | CI | 每日部署 workflow |
| --- | --- | --- |
| 開啟 PR 或向 PR 工作分支提交更新 | 執行 PR 檢查 | 不因 PR 自動部署正式站。 |
| main 只修改 README、AGENTS、docs | 這次合併不觸發 ci.yml 的 push 檢查；PR 已檢查 | 不因這次 push 部署；原每日排程照常。 |
| main 修改 daily-report.yml 的 push.paths 清單內檔案 | 依各 workflow 的條件執行 | 重建既有報告並部署，不以改版為由重抓行情。 |
| 排程或一般手動執行每日流程 | 流程內先測試 | 查交易日與收據，決定新增報告、重試部署或略過。 |

**實際執行的依據**是 [.github/workflows/daily-report.yml](../.github/workflows/daily-report.yml) 的 `on.push.branches` 與 `on.push.paths`。目前指定 main，且路徑如下：

```yaml
paths:
  - 'pmot/**'
  - 'site/assets/**'
  - 'site/_headers'
  - 'cloudflare/**'
  - 'site/prompt.md'
  - 'site/data/reports.json'
  - '.github/workflows/daily-report.yml'
  - 'tests/**'
```

這個清單依檔案路徑判斷，不是依副檔名或「內容看起來像文件」判斷。例如 `site/prompt.md` 在清單內，即使是 Markdown，也會觸發；README 和 docs 不在清單內。排程與手動事件有自己的條件，不會因純文件合併而被停用。路徑過濾語法參考 [GitHub workflow 文件](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onpushpull_requestpull_request_targetpathspaths-ignore)。

**專案文字說明**見 [ARCHITECTURE 的 CI/CD 三個分支](ARCHITECTURE.md#cicd-的三個分支) 與 [DEVELOPMENT 的發版檢查](DEVELOPMENT.md#發版與維護者檢查)。PR 測試設定見 [ci.yml](../.github/workflows/ci.yml)。日後路徑清單變更，須同步本節，不能只改文件就認為執行條件已改。

PR #15 只改文件，所以合併後沒有新的部署是預期行為。其文件直接在 GitHub repo 閱讀，未被加到報告網站導覽。

### 怎樣才算上線？

1. PR 顯示 Merged：確認修改已納入目標分支。
2. 若應部署，找對應 `Daily market report and GitHub Pages` run；確認 deploy job 成功，不是只有 build 成功或整個 run 因略過而綠燈。
3. 確認雙站公開比對及成功收據，核對報告、run、網址與真實完成時間。
4. 實際開站，確認最新內容、歷史切換與版面。完成晚於 09:00 仍須標示逾時；「成功」與「準時」分開記錄。詳見 [DELIVERY](DELIVERY.md)。

## 7. 做一次文件修改的指令範例

以下會真的修改 Git 狀態；先閱讀再逐段執行。分支名稱請換成自己的主題，確保沒有同名分支。

```powershell
git status --short
# 有未提交工作就先停下處理，不要直接覆寫或切走
git switch main
git pull --ff-only
git switch -c codex/update-readme-example
```

編輯 README 後，先看內容，再選擇檔案提交：

```powershell
git diff -- README.md
git diff --check
git add README.md
git diff --cached
git commit -m "Clarify README instructions"
git push -u origin codex/update-readme-example
```

在 GitHub 點 Compare & pull request，確認 **base: main**、**compare: 自己的工作分支**。填修改目的、驗證與限制；檢查 Files changed 和最新 Checks，再由有權限的維護者選 Squash and merge、確認合併，最後刪除已完成分支。PR 不要求一律由另一人合併，但多人協作時應安排同儕審查。

合併後回本機：

```powershell
git status --short
git switch main
git pull --ff-only
```

若 fast-forward 失敗或 Git 回報衝突，先檢查 `git status` 與歷史，不照抄 `reset --hard` 或 force push。工作分支若已被 Squash，`git branch -d` 可能因原 commit 未直接進入 main 而拒刪；先確認 PR 已合併及成果完整，不為了清理而盲目改用強制刪除。

## 8. 合併前的五個問題

- 目標分支是 main，而且這張 PR 只處理本次工作嗎？
- Files changed 沒有金鑰、無關檔案或被覆蓋的每日報告嗎？
- 最新提交的相關測試與文件檢查通過嗎？
- 這次採 Squash，合併後的新編號與 PR 能互相追查嗎？
- 依 workflow 路徑，這次應該部署還是僅更新 GitHub 文件？若應部署，是否另完成雙站驗證？

本篇初次檢查結果見 [2026-11-30 教學驗收](audits/2026-11-30-git-tutorial.md)。
