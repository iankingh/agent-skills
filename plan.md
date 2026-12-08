# agent-skills 貢獻者歸屬修正計畫

## 目標與診斷

讓 GitHub Contributors 反映父專案的實際提交作者，同時保留開發紀錄、外部技能版本、授權與署名。建議只移除一次同步誤接的兩條 Git 父提交關係。

以本機 `origin/main` 的 `99c4388` 為基準，共可追溯 837 個提交。PR #8 合入的 `6b5b65e` 有三個父提交：第一個 `00b0804` 是父專案當時的版本，第二個 `3da62bf` 來自 `unclebob/ub-mode`，第三個 `2f87c85` 來自 `cursor/plugins`。因此上游作者的舊提交也能從 `main` 走訪到。PR #9 後來還原檔案變更，合併的祖先關係仍在。[PR #8](https://github.com/iankingh/agent-skills/pull/8) · [PR #9](https://github.com/iankingh/agent-skills/pull/9)

排除兩個上游父提交及其祖先後，剩下 48 筆，依 Git 作者名稱統計為 `iankingh` 44 筆、`github-actions[bot]` 4 筆。這是本機提交圖的統計。GitHub 的 Contributors 圖表另依預設分支、提交類型和作者帳號歸屬計算，因此驗收以外部歷史已移除、真實署名已保留為準。[GitHub Contributors 說明](https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/viewing-a-projects-contributors)

可在原始歷史重現上述查核：

```sh
git show -s --format='%h %p %s' 6b5b65e
git rev-list --count 99c4388
git shortlog -sn 99c4388 ^3da62bf ^2f87c85
```

## 執行順序

1. **隔離目前的工作。** 目前工作目錄有已暫存的 gitlink、未暫存文件和未追蹤技能。保留原目錄，從 GitHub 建獨立 clone 演練。記錄當時遠端 `main` 的完整 SHA 為 `old_main`，重新做上述查核。這次重建的內容基準是該遠端提交；現有本機變更另外備份，待新歷史驗證後再移植。Git bundle 只涵蓋已提交物件，工作目錄與暫存內容須另外保存。
2. **備份並試還原。** 在獨立 clone 為 `old_main` 建立本機備份 ref，把包含該 ref 的 `git bundle` 存在 repo 外。以 `git bundle verify` 驗證，再從 bundle 建立測試 clone，核對可還原 `old_main` 及其根目錄 tree。記錄開放中的 PR、同步分支、標籤與分支保護設定，辨識哪些仍引用舊歷史。
3. **只在演練副本重建 `main`。** 用 `git filter-repo` 限定處理 `refs/heads/main`。在 commit callback 中以完整 `original_id` 比對 `6b5b65eea3b6f9d08b7c44a539f2a408be969953`，只將該提交的 `parents` 改為 `parents[:1]`。設定 `--prune-empty never --prune-degenerate never`，保留其餘專案提交及合併結構。留存工具的 commit map。被改寫提交與其後代會取得新 SHA，既有提交簽章也需要重新評估。
4. **驗收候選分支。** 在同時持有舊、新物件的驗證副本，比對 `old_main^{tree}` 與候選 tip 的 tree SHA，兩者必須相同，以涵蓋檔案內容、模式與全部 gitlink。依 commit map 核對父專案各提交的 tree 與作者，並確認 `git merge-base --is-ancestor` 對兩個上游 tip 都回傳 `1`。以 `git shortlog -sn` 對照執行當日基準。從候選分支重新 clone，依[維護文件](docs/external-sync.md)執行 `checkout`、`check --checkout` 與同步單元測試。
5. **核准後才替換遠端。** 提供新舊 SHA、tree 比對、作者統計及回復點給維護者確認。安排短暫停寫，避開同步 Action。取得核准後，以 `git push --force-with-lease="refs/heads/main:$old_main" origin HEAD:refs/heads/main` 從已驗收的候選分支更新。先核對 `origin` 指向本專案。若遠端已有新提交或保護規則拒絕推送，停止並重新評估。舊 PR 與同步分支依新 `main` 重建或重放需要的變更，避免再次接回舊 ancestry。
6. **發布後複查與回復。** 從 GitHub 重新 clone，確認預設分支 tip、tree、作者及 submodule 校驗均與候選結果一致，再檢查 Contributors。GitHub 的 Contributors API 有數小時快取，頁面人數只作輔助觀察。若發現檔案或版本差異，從已驗證備份取回 `old_main`，確認遠端仍是剛發布的候選 SHA，取得維護者核准後以該 SHA 作為 lease 回復。若已有其他人的新提交，先保全並整合其工作。[Contributors 圖表](https://github.com/iankingh/agent-skills/graphs/contributors) · [GitHub API 快取說明](https://docs.github.com/en/rest/repos/repos#list-repository-contributors)

## 後續收錄規範

- 外部原版沿用 `external/` 下的 submodule，由 `.gitmodules`、`externals.yaml` 和 gitlink 記錄上游來源與鎖定版本。同步提交只需沿用父專案的父提交，避免把上游 commit 加為額外 parent。正常合併本專案 PR 可照常進行。[Git submodule 說明](https://git-scm.com/docs/gitsubmodules) · [專案同步方式](docs/external-sync.md)
- 自製或改編技能放在 `skills/`。改編版記錄原作者、來源連結、版本或 commit、修改內容，並隨檔保存適用的授權與聲明。驗收貢獻者歸屬時，保留真正參與父專案的人與自動化帳號的作者資料。[專案作業規則](AGENTS.md)
