# 外部專案校驗紀錄（2026-10-31）

- **日期**：`2026-10-31`
- **校驗範圍**：對照 GitHub 原始 Git tree 的全部檔案與 blob SHA，另核對可執行模式；未執行上游技能或程式。
- **執行環境**：Python `3.13.17`、PyYAML `6.0.3`

## 上游專案稽核

| 專案 | Commit | 檔案數 | 上游 Git Blob 一致 | 檔案權限模式一致 |
| --- | --- | ---: | --- | --- |
| `pstack` | `c742dd61706fbacc1b95f1a20b7b988cf096ce6c` | 573 | 是 | 是 |
| `ub-mode` | `57a8bdd28e45ed41900ace0bafa2ff76dd9ed70f` | 2 | 是 | 是 |

## 測試與同步檢查

| 項目 | 狀態 | 指令 / 結果 |
| --- | --- | --- |
| 單元測試（24 項） | passed | `python -B -m unittest discover -s tests -v` |
| 快照檢查（575 檔） | passed | `python -B scripts/sync_externals.py check` |
| 重複同步檢查 | passed | 上游來源版本沒有變更 |

## 備註

- 本機 Python 預設 CA 路徑缺少憑證，以 `SSL_CERT_FILE=/etc/ssl/cert.pem` 使用系統 CA 完成 HTTPS 下載；未關閉憑證驗證。
- 工作流程 YAML 與 bash 語法驗證已納入測試；尚未以本機測試取代 GitHub Actions 實際執行結果。
