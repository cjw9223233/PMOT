# 2026-12-03 凌晨快照與資料缺漏修正

[回維運](../OPERATIONS.md) · [去敏證據](2026-12-03-early-snapshot-evidence.json)

## 工作與觀察

- 基準 main：`87a9410`；工作分支 `codex/morning-snapshot-guard`，在本次 repo checkout 操作。
- 本機檢查觀察：`2026-12-03T14:53:32+08:00`（Asia/Taipei）；已驗證的是基準加本次差異，最終 commit／CI 由 PR 固定紀錄。
- 直接讀取：今日與 12/02 的結構化報告、交付收據、GitHub timing artifact、Worker 程式與官方 Treasury 頁面及其 JavaScript；沒有憑截圖推定全部來源狀態。

## 已確認問題

- [46943108135](https://github.com/cjw9223233/PMOT/actions/runs/46943108135) 於台北 12/03 02:41:46 建立，02:42:06 產報、02:42:56 雙站部署確認；美股仍在 12/02 13:42 美東盤中，四個指數日線被拒收；TX 尚未取得當日已完成夜盤，Treasury XML 回 404，共六組缺漏。
- [46980338175](https://github.com/cjw9223233/PMOT/actions/runs/46980338175) 06:00:01 再執行，因相同日已有成功收據而 skip。
- Cloudflare API 回傳 12/01～12/03 共 15 次 Cron，均 success；今日 08:00:23、08:10:23、08:30:23、08:45:23、08:55:23 都有紀錄。受保護查核仍回 delivered，指向凌晨 run。故不是證明 08:00 已產新報告，原判斷漏了最早產出時間。
- GitHub 原時槽設定正確，但實際 run 會晚到、跨日。API 未提供這次喚醒原始預定日期，不能精確判定跨了幾小時；舊程式把早於本日目標的時間差截成零也不正確。
- 官方舊年度／月份 XML 實測 404。由官方 [TextView](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve) 的實際 JavaScript 追到新 API 與年度 CSV；CSV HTTP 200，欄名 Date／10 Yr，最近兩日為 12/02、12/01。沒有把 FRED 或 Yahoo 不同口徑拼接進來。

## 修正與驗證

- Python prepare 與直接 update 在台北 08:00 前略過；不寫新報告。08:00 後，凌晨快照不算今日有效快照，允許重新查詢，舊檔不刪除。
- Cloudflare 不再接受早於 08:00 的成功收據作為 delivered；正式時段的 partial 報告仍防重複，不因缺漏無限重抓。
- 時效新增 premature，前端不再把凌晨快照說成正式準時交付；觸發負時間差保留 offset，未知 delay 不記零。
- Treasury 主來源改為官方年度 CSV，按欄名解析並沿用兩日、日期與五曆日新鮮度驗證；一月合併前一年，XML 留作備援。解析失敗仍明示缺漏。
- 根目錄實際執行 `python -m unittest discover -s tests -q`：58 項通過，結束碼 0；cloudflare 目錄 `npm test`：32 項通過，結束碼 0。測試含 02:42／07:59／08:00、UTC 表示、凌晨收據不能阻擋喚醒、partial 防重複、CSV 欄名／過期／未來／跨年／衝突與備援。
- 本機下載的官方年度 CSV 已用同一解析器驗證，最近日期與官方 current.json 的 effective_date 相符。暫存原文不隨 Git 移轉，必要摘要留在本紀錄與 JSON 證據。

## 尚待驗證與最小接續

本紀錄建立時尚未合併／部署，不能將本機測試當作上線。最小接續是 PR CI 通過後合併，查核雙站部署，再一般手動觸發每日流程，重新查詢今日行情並核對新報告的來源狀態。今日修復是實際時間補跑，不得宣稱 09:00 前完成。下一交易日 08:00 的真實時效仍待實際查核。

## 追加：修正上線與今日恢復結果

- [PR #18](https://github.com/cjw9223233/PMOT/pull/18) 已 Squash 合併，修正 commit `38715b4b6acb89ae82e5478e2d7bb268cad36584`；[CI 47053606375](https://github.com/cjw9223233/PMOT/actions/runs/47053606375) test／worker 成功，含 Wrangler dry-run。
- [程式部署 47053742136](https://github.com/cjw9223233/PMOT/actions/runs/47053742136) 成功後，[一般手動補跑 47053753941](https://github.com/cjw9223233/PMOT/actions/runs/47053753941) 重新查官方交易日與行情；沒有刪除或改寫凌晨快照。
- 新報告 `2026-12-03_145621`：14:56:21 產出，9/9 組資料通過程式檢查；原六組缺漏均恢復。美股、ADR、SOX 為 12/02 已完成日，TX 為 12/03 完成夜盤，Treasury 為 12/02 官方年度 CSV。這不代表所有來源皆有獨立交叉驗證。
- 雙站公開比對於 14:57:04 成功，成功收據確認 14:57:06，Pages 與 Cloudflare 都 verified、各核對 8 個檔案。真實補跑已逾 09:00，時效為 late。
- 於 14:58:14（Asia/Taipei）直接讀取 Cloudflare manifest 與新片段，HTTP 均 200，最新清單指向 14:56:21 的 verified 報告，沒有來源缺漏數字警示。授權唯讀 /check 回 delivered、新 run_id、before_open=false；HTTP 503 是逾時告警，並非部署失敗。
- 實際查核命令：`gh run watch 47053753941 --exit-status --interval 8`、`gh run view 47053753941 --json status,conclusion`，均結束碼 0、結果 success；根目錄以 PowerShell `Invoke-WebRequest` 讀取 `/data/reports.json`、新內容及授權 POST `/check`，命令結束碼 0，回應摘要已追加至 JSON 證據，不含授權值。
- 187 個文件相對連結、UTF-8、圍欄、去敏 JSON 與 `git diff --check` 通過。本機測試中曾發現 workerd 舊測試以凌晨 00:00 模擬成功收據，已修正 fixture 及其時段預期；重跑後 32 項通過，沒有略過該測試。

前後狀態：原先僅有凌晨 partial 快照且被當作準時；現在新快照資料齊全、雙站已公開驗證，但明確記錄下午補跑。舊證據仍保留於上文與 JSON 原欄位。

剩餘限制：未在這次執行互動式瀏覽器驗收；前端使用實際程式的事件測試，公開內容由 runner HTTPS 比對。下一個正常交易日的真實 08:00 喚醒與 09:00 前交付尚待發生，不能以今天手動補跑替代。最小接續為查該交易日 Cloudflare、Actions timing、最新快照與雙站收據。
