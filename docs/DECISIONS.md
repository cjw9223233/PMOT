# 專案決策紀錄

[回交接入口](HANDOVER.md)

這裡記錄「為什麼」，操作細節放維運與遷移文件。下列項目於 2026-11-30 依現有程式、使用者已確認需求與既有驗收整理；不推定未留證據的決策日期。

| 編號 | 決策與背景 | 代價／限制 | 查核入口 |
| --- | --- | --- | --- |
| D01 | 專案記憶由 Git 管理：AGENTS 長期規則、操作文件、日期化驗收與 PR；不依賴聊天帳號。 | 需在每次改動同步文件，AI 仍須讀取並核對。 | [HANDOVER](HANDOVER.md) |
| D02 | Python 查行情與固定規則判讀，前端只讀不可冒充新行情的快照；不需要 LLM。 | 不能理解所有新聞，官方公告判讀採保守阻擋；來源失敗可能產生 partial。 | [DATA_GUIDE](DATA_GUIDE.md) |
| D03 | 使用 Cloudflare 獨立喚醒，保留 GitHub Actions 建置部署及原三個備援時槽。 | GitHub 原排程會延遲；外部喚醒也不保證必定於 09:00 前完成。 | [11/25 逐日稽核](audits/2026-11-25-daily-automation.md) |
| D04 | GitHub Pages 與 Cloudflare 發布同一 commit 的快照，公開比對後才記成功收據；快照存在時重試部署。 | 任何一站失敗都不能聲稱雙站成功，需保留待重試狀態。 | [DELIVERY](DELIVERY.md)、[LATEST_SITE](LATEST_SITE.md) |
| D05 | 最新模式更新日期與實際內容；手動選歷史後維持固定，按「回到最新」解除。 | 離線保留舊快照並提示；不能只更新標題。 | [LATEST_SITE](LATEST_SITE.md) |
| D06 | 網站移除兩個 prompt 檢視入口，產生器與既有歷史頁同步移除。 | repo 仍保留需求 Markdown，不代表限制其直接存取。 | [PR #14](https://github.com/cjw9223233/PMOT/pull/14) |
| D07 | 遷移採清單與逐項驗證，暫不為文件交接重構所有帳號設定。 | 目前換帳號仍須修改多個檔案，不宣稱一鍵轉移。 | [PORTABILITY](PORTABILITY.md) |

## D08：人工 PR 預設 Squash（2026-11-30）

將既有人工合併方式明文化：短期分支處理一項工作，PR 通過檢查後 Squash 為一筆 main 提交，再刪除工作分支。目的是讓主線容易按完整工作追蹤；原始中間提交不逐筆保留在 main，需由 PR 查閱。自動報告維持 Actions 直接提交 main。這是協作規則，本次不修改 GitHub 合併選項或分支保護。教學與部署邊界見 [GIT_COLLABORATION](GIT_COLLABORATION.md)。

## 新決策範本

```text
編號／日期／狀態（提案、採用、被取代）：
問題與背景：
採用方案及理由：
影響的規則、程式與操作文件：
代價、限制與回復方式：
PR／測試／實際驗收：
取代哪個決策（若有）：
```
