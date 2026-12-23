---
name: macos-photos-organizer
description: >-
  整理 macOS「照片」App 圖庫（~/Pictures/Photos Library.photoslibrary）：在最外層「相簿」建立每日獨立相簿，
  依「YYYYMMDD-活動名稱或地點 - 人物名稱」格式命名，結合 Moments 地點、現場照片背板辨識與網路交叉比對補齊活動與人物，
  並安全清理最外層重複日期舊相簿與 0 張空相簿。當使用者要求整理 Apple Photos 圖庫、批次建相簿、補齊活動名稱或清理重複日期相簿時使用。圖庫內的模糊照片改用 macos-photos-blur-detector；本機資料夾改用 event-folder-media-organizer 或 organize-event-albums。
---

# macOS Photos 圖庫自動化整理 Skill

本 Skill 透過 macOS `Photos.app` 的 JXA（JavaScript for Automation）安全整理圖庫，**絕不直接修改 `.photoslibrary` 內部檔案，也不刪除任何原始照片**。

## 核心規則與偏好

1. **扁平化結構**：所有整理後的每日相簿直接建立在最外層「相簿」，**不建立**外層資料夾、年份資料夾或月份資料夾。
2. **每日獨立相簿**：每個有照片的日期各自獨立一本相簿（不合併零散日期）。
3. **命名格式**：`YYYYMMDD-活動名稱或地點 - 人物名稱`
   - 優先順序：**既有相簿活動名** ＞ **照片視覺辨識＋網路驗證的活動與人物／團隊** ＞ **Moments 地點** ＞ **純日期 `YYYYMMDD`**。
   - **個人／家人行程**（如家庭聚餐、慶生、出遊）不標記本人或家人姓名。
   - **嚴禁猜測**：網路查無確切公開紀錄且照片無明確文字線索時，保留地點或純日期。
4. **安全保護**：保留所有既有的使用者資料夾（如 `啦啦隊`、`相簿`、`活動相簿`）與原始照片；刪除重複或空相簿前必須確認保留的相簿張數 ≥ 被刪相簿，且只操作最外層（`parent === null`）。

---

## 執行步驟

### Step 1：掃描圖庫現況（唯讀）
執行 [inspect_library.js](./scripts/inspect_library.js)（需與 `Photos.app` 通訊，若沙盒阻擋 `-600` 則於沙盒外執行）：
```bash
osascript -l JavaScript scripts/inspect_library.js /tmp/photos_report.json
```
取得：
- 既有資料夾與相簿清單（保留已有活動名稱）
- `Photos.moments()` 的中文地點與日期分佈
- 總項目數與所有不重複日期（`YYYYMMDD`）

### Step 2：產出相簿命名計畫（`album_plan.json`）
依以下優先順序為每個 `YYYYMMDD` 產出相簿名稱：
1. 若既有相簿已有活動名稱，保留活動名並將括號人名轉為 ` - 人物名稱`。
2. 針對單日 ≥ 15 張且僅有地點的重點日期，使用網路搜尋比對該「日期 + 地點」的台灣職棒（CPBL）／職籃（TPBL、PLG）／職排（TPVL）／見面會／一日店長公開紀錄，僅採用高可信度結果。
3. 尚未確認或無 GPS 的重點相簿（≥ 20 張），進入 Step 3 進行抽樣視覺辨識。

### Step 3：抽樣照片辨識背板與制服（補齊未知活動）
對無法單靠日期＋地點確認的重點相簿，執行 [export_samples.js](./scripts/export_samples.js) 匯出每本首／中／尾端（4%、50%、92%）共 3 張**原檔**（`usingOriginals: true`）：
```bash
osascript -l JavaScript scripts/export_samples.js /tmp/photos_samples "20260423-三重區" "20261018"
```
若匯出檔包含 `.HEIC`，**務必在沙盒外**以 `sips` 轉為 JPEG（沙盒內無法呼叫硬體 HEIC 解碼器，會產出全黑圖）：
```bash
python3 -c 'import glob, subprocess, os
for p in sorted(glob.glob("/tmp/photos_samples/*/*")):
    if not p.lower().endswith(".heic"):
        continue
    subprocess.run(["sips", "-s", "format", "jpeg", "-Z", "480", p, "--out", os.path.splitext(p)[0] + ".jpg"], check=True, stdout=subprocess.DEVNULL)
    os.remove(p)'
```
接著用 [make_contact_sheet.swift](./scripts/make_contact_sheet.swift) 合成帶日期標籤的總覽圖，讀取總覽圖辨識背板文字、球衣、門票截圖，再上網交叉查證確切活動與人物後更新 `album_plan.json`。**辨識完成後立即刪除所有暫存抽樣圖檔。**

### Step 4：在最外層建立相簿並即時驗證張數
執行 [organize_flat_albums.js](./scripts/organize_flat_albums.js)：
```bash
osascript -l JavaScript scripts/organize_flat_albums.js /tmp/album_plan.json
```
- 使用 `Photos.mediaItems()` 與 `Photos.mediaItems.date()` 一次批次抓取，避免逐張 AppleEvent 逾時。
- 每批 100 張寫入 `Photos.add()`，寫入後立即核對 `album.mediaItems.length`，若發生漏寫自動重試一次。
- 若只需更新既有相簿名稱，直接設定 `album.name = newName`（數秒完成，不需重新加入照片）。

### Step 5：安全清理重複日期相簿與 0 張空相簿
執行 [deduplicate_albums.js](./scripts/deduplicate_albums.js)：
```bash
# 先乾跑檢查
osascript -l JavaScript scripts/deduplicate_albums.js --dry-run
# 確認無誤後執行（會先將舊相簿多出的照片合併進保留相簿，再移除重複與空相簿）
osascript -l JavaScript scripts/deduplicate_albums.js --apply
```

### Step 6：側邊欄排序
因 macOS 未開放 `osascript` 的輔助取用權限無法代點選單，完成後提醒使用者在「照片」App 左側邊欄對 **「相簿」** 點**右鍵 → 排序 → 依名稱**，即可依 `YYYYMMDD` 時間順序排列。

---

## 重要技術注意事項（避坑指南）
- **勿讀 `Photos.sqlite`**：受 macOS TCC 保護（`Operation not permitted`），全程改用 `Photos.app` JXA API。
- **勿用 `Photos.search` 比對人物**：AppleScript 的 `search` 屬於模糊語意搜尋，會回傳大量誤判，不可當作精確人物辨識依據。
- **HEIC 轉檔須在沙盒外**：沙盒內執行 `sips` 轉換 `.HEIC` 會因缺少 `VTDecoderXPCService` 而變成全黑圖片。
- **清理暫存檔**：任何從圖庫匯出的抽樣縮圖，辨識完畢必須以 `rm -rf` 刪除，不留個人照片副本。
