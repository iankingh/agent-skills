---
name: event-folder-media-organizer
description: >-
  整理本機以「YYYYMMDD 活動名稱」分資料夾存放的照片與影片庫（如 ~/Pictures/Pictures）：
  支援 (1) Apple Vision 1600px 人臉與眼部四級模糊照片篩選並移至待確認資料夾；
  (2) 照片 64-bit 感知雜湊（dHash）與影片同大小＋串流中段雜湊去重（可抓出僅差檔頭中繼資料或有無 EXIF 重編碼的同畫面重複檔，移至「重複待刪除」）；
  (3) 依 EXIF 與影片建立時間排序，以兩階段防碰撞改名將照片統一編號為 YYYYMMDD_0001、影片統一編號為 movie_YYYYMMDD_0001；
  全程不刪原檔並留存可還原對照表。當使用者要求整理本機活動相簿資料夾、篩選模糊照、抓重複照片與影片、或依拍攝時間加上 movie_ 前綴連續編號時使用。
---

# 本機活動相簿照片與影片整理 Skill

本 Skill 針對以 `YYYYMMDD 活動名稱` 為子資料夾結構的本機媒體庫（預設 `~/Pictures/Pictures`），提供**模糊篩選、跨中繼資料去重、依拍攝時間連續編號、安全還原**四大模組。**全程不刪除任何原檔、不覆蓋既有檔案，所有移動與更名皆留存可還原對照表。**

## 核心規則

1. **只移動或更名，絕不刪檔**：模糊照移至 `_模糊待確認`（或 `模糊待確認2`～`4`），重複照與重複影片移至 `重複待刪除`，皆保留原圖供使用者確認後自行刪除。
2. **命名規範**（各 `YYYYMMDD ...` 活動資料夾內獨立從 `0001` 起連續編號，保留原副檔名）：
   - **照片**（`.jpg`、`.jpeg`、`.png`、`.heic`、`.webp`）：`YYYYMMDD_0001.副檔名`、`YYYYMMDD_0002.副檔名`…
   - **影片**（`.mov`、`.mp4`、`.m4v`）：`movie_YYYYMMDD_0001.副檔名`、`movie_YYYYMMDD_0002.副檔名`…
3. **排序依據**：
   - 照片優先取 EXIF `DateTimeOriginal` → `TIFF DateTime` → 檔名 14 碼時間戳 → 檔案修改時間（若已為 `YYYYMMDD_NNNN` 順序則保留既有時間順序並補齊空號）。
   - 影片優先取 `AVFoundation` 容器建立時間（`creationDate`）→ 檔名時間戳 → 檔案修改時間。
4. **防覆蓋與斷點安全**：批次更名一律採「兩階段唯一暫名（`__tmp_mv_*` → 目標名）」避免大小寫或循環同名衝突；非媒體檔（如 `.sh`、`.DS_Store`）維持不動。

---

## 建議作業順序

> 若同時要做「去重＋模糊篩選＋重命名」，建議順序為：**① 先歸位散落檔 → ② 先去重（照片＋影片）→ ③ 視需要做模糊篩選 → ④ 最後統一連續編號**，可避免重複檔分散在不同待確認資料夾並確保最終流水號零斷號。

### 功能一：照片＋影片重複檔偵測與隔離
Apple Photos／macOS 多次匯出的同一張照片或影片，常因檔頭差了數十 bytes 中繼資料或有無 EXIF 重編碼而導致 SHA-256 不同。本流程改採：
- **照片**：原生 Swift 64-bit 感知雜湊（[dhash_photos.swift](./scripts/dhash_photos.swift)），同資料夾內 `dHash == 0` 視為同畫面重複。
- **影片**：同資料夾內位元組大小相同，再比對影片串流中段（`size // 4` 起 256KB）SHA-256 確認為同一支影片。
- **保留優先序**：最高解析度 → 最大檔案（優先留含完整 EXIF 原檔）→ 檔名最乾淨（避開 ` 2`、`__根目錄`、`_1`）。

```bash
swiftc -O scripts/dhash_photos.swift -o /tmp/dhash_bin
/tmp/dhash_bin ~/Pictures/Pictures /tmp/photo_dhashes.json
rm -f /tmp/dhash_bin

python3 scripts/dedupe_media.py \
  --base ~/Pictures/Pictures \
  --dhashes /tmp/photo_dhashes.json \
  --dest-name 重複待刪除 \
  --manifest /tmp/dup_move_manifest.json
```

### 功能二：依拍攝時間統一編號（照片 `YYYYMMDD_0001`、影片 `movie_YYYYMMDD_0001`）
```bash
swiftc -O scripts/extract_media_times.swift -o /tmp/extract_times_bin
/tmp/extract_times_bin ~/Pictures/Pictures /tmp/media_times.json
rm -f /tmp/extract_times_bin

python3 scripts/rename_by_time.py \
  --base ~/Pictures/Pictures \
  --times /tmp/media_times.json \
  --manifest /tmp/rename_manifest.csv
```
執行完畢會自動驗證所有活動資料夾：確認總檔案數無遺失、照片與 `movie_` 影片皆從 `0001` 起連續無斷號、無殘留暫存檔。

### 功能三：四級模糊照片篩選（結合 Apple Vision）
重用 `macos-photos-blur-detector` 的 `scripts/analyze_blur.swift`（1600px 人臉與眼部 Laplacian 銳利度）：
- **Tier 1（疑似模糊）**：最保險，只抓明顯手震、失焦、對焦到護網（`face < 36` 或 `face < 58 && eye < 52`）。
- **Tier 2（微糊）** → **Tier 3（輕微失焦）** → **Tier 4（輕微偏軟）**：可逐級篩出並分別存至 `_模糊待確認`、`模糊待確認2`、`模糊待確認3`、`模糊待確認4`（扁平存放加 `YYYYMMDD_` 前綴，並留存 `move_manifest_tN.json`）。

### 功能四：一鍵安全還原
若需將 `_模糊待確認`、`模糊待確認2~4` 或 `重複待刪除` 內剩餘未刪的照片／影片還原回原活動資料夾：
```bash
python3 scripts/restore_from_manifest.py --manifest /tmp/dup_move_manifest.json
```
僅還原目前仍存在於待確認資料夾且原路徑無衝突的檔案，已手動刪除者自動略過。
