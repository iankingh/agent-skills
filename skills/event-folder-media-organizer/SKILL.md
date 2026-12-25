---
name: event-folder-media-organizer
description: >-
  整理本機以「YYYYMMDD 活動名稱」分資料夾存放的照片與影片庫（如 ~/Pictures/Pictures）：
  支援 (1) 照片 64-bit 感知雜湊（dHash）與影片同大小＋串流中段雜湊去重，可抓出僅差檔頭中繼資料或有無 EXIF 重編碼的同畫面重複檔，移至「重複待刪除」；
  (2) Apple Vision 1600px 人臉與眼部四級＋V2 進階模糊篩選，移至待確認資料夾；
  (3) 依 EXIF 與影片建立時間排序，以兩階段防碰撞改名將照片統一編號為 YYYYMMDD_0001、影片統一編號為 movie_YYYYMMDD_0001；
  全程不刪原檔，每一步都可預覽並留存可還原對照表。當使用者要求整理本機活動相簿資料夾、篩選模糊照、抓重複照片與影片、
  或依拍攝時間加上 movie_ 前綴連續編號時使用。macOS「照片」App 圖庫改用 macos-photos-organizer 或 macos-photos-blur-detector；
  要依人物命名檔案時改用 organize-event-albums。
---

# 本機活動相簿照片與影片整理 Skill

本 Skill 針對以 `YYYYMMDD 活動名稱` 為子資料夾結構的本機媒體庫（預設 `~/Pictures/Pictures`，可用 `--base` 指定），提供**去重、模糊篩選、依拍攝時間連續編號、安全還原**四大模組。**全程不刪除任何原檔、不覆蓋既有檔案，所有移動與更名皆留存可還原對照表。**

## 適用範圍與分工

| 需求 | 使用技能 |
| --- | --- |
| 本機活動資料夾的重複檔、模糊照、`YYYYMMDD_0001` 流水號 | **本技能** |
| 依拍攝日與已確認人物命名（如 `20240726成員甲.jpeg`）、保留 Live Photo 配對、命名相簿資料夾 | `organize-event-albums` |
| macOS「照片」App 圖庫的模糊照標籤與待確認相簿 | `macos-photos-blur-detector` |
| macOS「照片」App 圖庫的每日相簿與重複相簿清理 | `macos-photos-organizer` |
| 技術截圖、`[分類]` 前綴語意化檔名 | `tech-image-organizer` |

> 流水號會把同一個 Live Photo 的照片與影片拆成不同編號。資料夾含 Live Photo 配對且需保留時，先與使用者確認，或改用 `organize-event-albums`。

## 核心規則

1. **只移動或更名，絕不刪檔**：重複照與重複影片移至 `重複待刪除`，模糊照移至 `_模糊待確認`（或 `模糊待確認2`～`4`），皆保留原檔供使用者確認後自行刪除。
2. **先預覽再執行**：搬移與改名腳本都支援 `--dry-run`。預覽只顯示結果，不寫入清單。正式執行每次須用新的清單檔名，已存在的檔案會讓操作在搬移前停止。搬移前會先保存完整對照表，中斷後還原工具會跳過尚未搬移的項目。第一次處理某個圖庫，或使用者只要求檢查時，先跑預覽並回報數量；使用者確認後再正式執行。
3. **命名規範**（只處理名稱以 8 碼日期開頭的資料夾，各資料夾獨立從 `0001` 起連續編號，保留原副檔名）：
   - **照片**（`.jpg`、`.jpeg`、`.png`、`.heic`、`.webp`）：`YYYYMMDD_0001.副檔名`、`YYYYMMDD_0002.副檔名`…
   - **影片**（`.mov`、`.mp4`、`.m4v`）：`movie_YYYYMMDD_0001.副檔名`、`movie_YYYYMMDD_0002.副檔名`…
4. **排序依據**：
   - 照片優先取 EXIF `DateTimeOriginal` → `TIFF DateTime` → 檔名 14 碼時間戳 → 檔案修改時間。
   - 影片優先取 `AVFoundation` 容器建立時間（`creationDate`）→ 檔名時間戳 → 檔案修改時間。
5. **防覆蓋與失敗復原**：改名前先檢查目標名稱是否被批次外的檔案佔用，有衝突的資料夾整個略過並回報；改名採「兩階段唯一暫名（`__tmp_mv_*` → 目標名）」，任一步失敗即還原該資料夾。非媒體檔（如 `.sh`、`.DS_Store`）與非日期資料夾維持不動。
6. **沙盒**：HEIC 解碼與 Apple Vision 需在沙盒外執行，否則會輸出全黑影像導致雜湊或分數異常。

---

## 建議作業順序

**① 歸位散落檔 → ② 去重（照片＋影片）→ ③ 視需要做模糊篩選 → ④ 最後統一連續編號**。先去重可避免重複檔分散到不同待確認資料夾；最後編號才能確保流水號零斷號。每一步的對照表請存到同一個工作目錄（以下以 `/tmp/media_run` 為例），完成後回報各步數量與對照表位置。

```bash
mkdir -p /tmp/media_run
```

### 功能一：照片＋影片重複檔偵測與隔離

Apple Photos／macOS 多次匯出的同一張照片或影片，常因檔頭差了數十 bytes 中繼資料或有無 EXIF 重編碼而導致 SHA-256 不同。本流程改採：
- **照片**：原生 Swift 64-bit 感知雜湊（[dhash_photos.swift](./scripts/dhash_photos.swift)），同資料夾內 `dHash == 0` 視為同畫面重複。
- **影片**：同資料夾內位元組大小相同，再比對影片串流中段（`size // 4` 起 256KB）SHA-256 確認為同一支影片。
- **保留優先序**：最高解析度 → 最大檔案（優先留含完整 EXIF 原檔）→ 檔名最乾淨（避開 ` 2`、`__根目錄`、`_1`）。

```bash
swiftc -O scripts/dhash_photos.swift -o /tmp/dhash_bin
/tmp/dhash_bin ~/Pictures/Pictures /tmp/media_run/photo_dhashes.json
rm -f /tmp/dhash_bin

# 先預覽，確認後拿掉 --dry-run 正式搬移
python3 scripts/dedupe_media.py \
  --base ~/Pictures/Pictures \
  --dhashes /tmp/media_run/photo_dhashes.json \
  --dest-name 重複待刪除 \
  --manifest /tmp/media_run/dup_move_manifest.json \
  --dry-run
```

### 功能二：四級＋V2 進階模糊照片篩選（結合 Apple Vision）

以 [analyze_blur.swift](./scripts/analyze_blur.swift)（1600px 人臉與眼部 Laplacian 銳利度）分四級篩選，門檻與 `macos-photos-blur-detector` 相同：

| Tier | 待確認資料夾 | 適用情境 |
| :---: | --- | --- |
| 1 | `_模糊待確認` | 嚴重手震、明顯失焦、對焦到護網（最保險） |
| 2 | `模糊待確認2` | 輕微手震或主體偏糊 |
| 3 | `模糊待確認3` | 較嚴格汰除邊緣失焦照 |
| 4 | `模糊待確認4` | 進階精選，只留最銳利照片 |

從 Tier 1 開始，使用者檢視並刪除後，再視需要往下一級。已移入待確認資料夾的照片不會被重複掃描。

```bash
swiftc -O scripts/analyze_blur.swift -o /tmp/analyze_blur_bin
python3 scripts/build_photo_meta.py --base ~/Pictures/Pictures --out /tmp/media_run/photo_meta.json
/tmp/analyze_blur_bin ~/Pictures/Pictures /tmp/media_run/photo_meta.json /tmp/media_run/blur_hits_t1.json 1

python3 scripts/move_blur_hits.py \
  --base ~/Pictures/Pictures \
  --hits /tmp/media_run/blur_hits_t1.json \
  --dest-name _模糊待確認 \
  --manifest /tmp/media_run/blur_move_manifest_t1.json \
  --dry-run
rm -f /tmp/analyze_blur_bin
```

- 只處理特定活動時，`build_photo_meta.py` 可加多個 `--folder "20261018 活動名稱"`。
- 待確認資料夾採扁平存放，檔名加上 `YYYYMMDD_` 前綴以利對照原活動。

**V2 進階補篩**（[analyze_blur_v2.swift](./scripts/analyze_blur_v2.swift)）：針對高 ISO 夜間球場、護網單像素膨脹、無臉 `320px` 壓縮問題、未外擴內臉／內眼與多臉舞台中位數進行五項複合偵測（`B1`～`B5`），並保護 `>320px` 清晰特寫不誤殺。建議在四級檢視完後補篩：

```bash
swiftc -O scripts/analyze_blur_v2.swift -o /tmp/analyze_blur_v2_bin
python3 scripts/build_photo_meta.py --base ~/Pictures/Pictures --out /tmp/media_run/photo_meta.json
/tmp/analyze_blur_v2_bin ~/Pictures/Pictures /tmp/media_run/photo_meta.json /tmp/media_run/blur_hits_v2.json
python3 scripts/move_blur_hits.py --base ~/Pictures/Pictures \
  --hits /tmp/media_run/blur_hits_v2.json --dest-name _模糊待確認 \
  --manifest /tmp/media_run/blur_move_manifest_v2.json --dry-run
rm -f /tmp/analyze_blur_v2_bin
```

### 功能三：依拍攝時間統一編號（照片 `YYYYMMDD_0001`、影片 `movie_YYYYMMDD_0001`）

```bash
swiftc -O scripts/extract_media_times.swift -o /tmp/extract_times_bin
/tmp/extract_times_bin ~/Pictures/Pictures /tmp/media_run/media_times.json
rm -f /tmp/extract_times_bin

python3 scripts/rename_by_time.py \
  --base ~/Pictures/Pictures \
  --times /tmp/media_run/media_times.json \
  --manifest /tmp/media_run/rename_manifest.csv \
  --dry-run
```

- 預覽會列出 `SKIP`（非日期資料夾）與 `BLOCKED`（目標名稱被其他檔案佔用）的資料夾，先處理後再正式執行。
- 正式執行後自動驗證所有活動資料夾：總檔案數無遺失、照片與 `movie_` 影片皆從 `0001` 起連續無斷號、無殘留暫存檔。

### 功能四：一鍵安全還原

依對照表把檔案移回原位，只還原目前仍存在且原路徑無衝突的檔案，使用者已手動刪除者自動略過：

```bash
# 還原去重或模糊搬移（JSON）
python3 scripts/restore_from_manifest.py --manifest /tmp/media_run/dup_move_manifest.json --dry-run

# 還原流水號改名（CSV，需指定 --base）
python3 scripts/restore_from_manifest.py --manifest /tmp/media_run/rename_manifest.csv \
  --base ~/Pictures/Pictures --dry-run
```

多個步驟都要還原時，依執行順序反向還原（先還原改名，再還原模糊與去重）。

> `analyze_blur.swift` 與 `analyze_blur_v2.swift` 與 `macos-photos-blur-detector` 內的版本相同，讓兩個技能都能獨立安裝。修改門檻時兩邊一併更新。
