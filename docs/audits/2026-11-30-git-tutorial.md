# 2026-11-30 Git 協作教學驗收

[回 README](../../README.md) · [Git 協作教學](../GIT_COLLABORATION.md)

## 修改範圍

新增新手教學與 README 導覽，涵蓋 Git／commit／分支／PR 關係、人工與自動化分工、Squash 策略、PR #15 實例、原 commit 提示、合併與部署差異、操作指令與合併前清單。AGENTS、DEVELOPMENT、DECISIONS 同步協作約定。

本次只修改 Markdown，沒有變更程式、行情、workflow、排程、金鑰或 GitHub 平台設定。教學中的 GitHub 設定是 2026-11-30 查核結果，不是未來永久狀態。

## 驗證

- 查核目前 repo 三種合併選項均允許、main 未保護、全域合併後自動刪分支未啟用；文件區分維護約定與平台強制規則。
- PR #15 的工作版本 `713f9dd` 與 Squash 正式版本 `376c0d8` 檔案樹比較無差異，後者只有一個父提交；沒有以原 commit 提示推定成果遺失。
- 文件列出的 push.paths 與實際 daily-report.yml 逐項比對；README／docs 不觸發該 push 部署，site/prompt.md 在清單內。
- 25 份 Markdown 的 UTF-8 與圍欄檢查通過，176 個相對連結與 2 個指定章節錨點有效；教學中的 8 個 workflow 路徑與程式相符。
- 1 張 Mermaid 流程圖已在本機 Edge 解析並產生 SVG；git diff --check 通過。
- 目標 Python 3.12／Node 22 的測試、build 與 Wrangler dry-run 由本次 PR CI 記錄驗證結果。

## 限制

未修改平台分支保護或強制合併選項；未將教學中的操作範例當成另一次正式部署。純文件合併不需網站部署，既有每日排程繼續使用原工作流程。
