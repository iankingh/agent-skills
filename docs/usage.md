# 技能使用範例

以下範例用訂單表格示範如何要求元件規格。

```text
使用 $frontend-workflow 幫訂單表格設計排序互動，寫出元件規格與驗收條件。
```

依需求尋找或比較技能：

```text
使用 $skill-research，幫我找能完成〈工作需求〉的 Agent Skills。
目前使用〈代理／工具〉，請比較候選的適配性、維護證據、相依與資料流向，推薦最適合的一項。
```

也可提供單一 GitHub 技能連結，評估是否適合自己的情境。只要求研究或比較時不會安裝；已明確要求安裝指定項目時，沿用本次授權接續安裝流程。

根據目前變更產生提交訊息：

```text
使用 $git-commit-content 根據目前 Git 變更，產生符合 Conventional Commits 的繁體中文提交訊息。
```

此請求只產生訊息；實際提交或推送需另行要求。

整理 IG 貼文，在對話中取得筆記：

```text
使用 $ig-post-to-notes 整理這篇 IG 貼文的全部輪播與作者說明，逐項列出提示詞，直接在對話中提供筆記。
貼文連結：〈貼上 Instagram 貼文網址〉
```

整理並存入自己的 Obsidian 筆記庫：

```text
使用 $ig-post-to-notes 整理這篇 IG 貼文，並存入我指定的 Obsidian 筆記庫，沿用現有分類、格式及索引。
貼文連結：〈貼上 Instagram 貼文網址〉
筆記庫路徑：〈填入自己的筆記庫路徑〉
```

未提供或未確認筆記庫位置時，skill 會先詢問；僅要求整理貼文時不自行寫入 Obsidian。

整理 YouTube 影片，在對話中取得筆記：

```text
使用 $yt-video-to-notes 整理這支 YouTube 影片的重點與章節時間，註明實際讀取範圍，直接在對話中提供筆記。
影片連結：〈貼上 YouTube 影片網址〉
```

整理 YouTube 影片並存入一般資料夾：

```text
使用 $yt-video-to-notes 將這支影片整理成繁體中文 Markdown，存入指定資料夾下的「影片筆記」。
影片連結：〈貼上 YouTube 影片網址〉
目標資料夾：〈填入路徑〉
```

整理整份播放清單：

```text
使用 $yt-video-to-notes 整理這份播放清單，在指定的影片筆記目錄建立總覽與章節，記錄每集實際來源及缺口。
播放清單連結：〈貼上 playlist?list=... 網址〉
影片筆記目錄：〈填入路徑〉
```

需要寫入 Obsidian 時，可另外指定 Vault，沿用既有格式與索引。

整理並存入自己的 Obsidian 筆記庫：

```text
使用 $yt-video-to-notes 整理這支 YouTube 影片，存入我指定的 Obsidian 筆記庫，沿用現有格式，並更新既有 YT 總覽與適合的主題索引。
影片連結：〈貼上 YouTube 影片網址〉
筆記庫路徑：〈填入自己的筆記庫路徑〉
```

原文匯入已整理好的影片筆記：

```text
使用 $yt-video-to-notes 將這份已整理好的影片文稿原文匯入 Obsidian，保留完整標題與檔案內容，只加上影片前綴，不重新摘要或更新索引。
來源檔案：〈填入 Markdown 檔案路徑〉
筆記庫路徑：〈填入自己的筆記庫路徑〉
```

明確只複製、只改名或要求逐位元保留時，不加寫內容並比對雜湊。一般匯入保留正文、程式碼、表格、外部來源及閱讀限制，只做已授權或目標專案明訂的必要屬性、匯出連結及導航轉換，分開驗證保留內容與預期變更；不因同影片就合併原稿。只有明確要求重整時才套用新正文模板。

整套課程先查既有課程資料夾與模板，沿用首頁、章節及教材層級；課程數與文獻數分開計算，匯入完成不能推定已學完。`obsidian-zettelkasten` 也先做課程分流，再處理獨立文獻或永久筆記。

YT 技能以一般資料夾與 Markdown 為預設，僅在要求寫入時建立檔案；Obsidian 為選用目的地。純播放清單連結依清單處理，單支網址附帶的播放清單參數不會擴大範圍。來源不完整時揭露缺口，不保證每支影片都能取得字幕；不需 Notion。

## 附件清理與歷史日誌還原

```text
使用 $obsidian-cli 核對我指定 Vault 的附件與 ZIP，建立原檔到正式筆記的對照。
依我的清理範圍處理；區分完整收錄、只有摘要及獨有歷史版本，更新受影響連結。
```

```text
使用 $obsidian-journal-note-refiner 將這份備份中的舊日誌還原到原日期。
先比對現有日誌與候選副本，內容相同只還原一份，保留任務與勾選狀態。
```

附件判定以內容及已確認對照為準；有對應頁面不代表舊版與現有內容逐位元相同。ZIP 的清理或保留遵循當次要求，不為已依使用者意圖清理的檔案自動補建備份。日誌還原不重新配發任務，也不為補齊導航自動建立空日誌或週計畫。

## YT 輔助工具與驗證

- `build.py`：將草稿標記轉成影片時間戳及相對 Markdown 連結（另支援 Obsidian），以來源與 SHA-256 記錄章節，檢查缺集與續作狀態。
- `sources.py`：核對 WAV 實際樣本長度或 ffprobe 音訊長度，並按秒數區間讀取 SRT、VTT 與 JSON 逐字稿；不把長度相符當成內容已驗證。
- `chk.py`：唯讀檢查新撰寫內容中的疑似簡體與台灣用語，保留原文供人工判讀。

工具需 Python 3.10 以上；`chk.py` 另需 `opencc-python-reimplemented`。安裝方式與指令詳見 [YT 工具說明](../skills/yt-video-to-notes/references/tools.md)。這些工具不套用於原文匯入。

確認 `python3 --version` 為 Python 3.10 以上，再從 repo 根目錄建立虛擬環境、安裝固定版本的依賴並執行完整測試：

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r skills/yt-video-to-notes/requirements.txt
.venv/bin/python -B -m unittest discover -s skills/yt-video-to-notes/tests -v
```

完整測試包含 OpenCC 整合案例；缺少依賴會失敗，不再跳過。`.venv/` 已排除於 Git，日後重跑可直接使用最後一行指令。
