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
