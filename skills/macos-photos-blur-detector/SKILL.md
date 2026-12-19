---
name: macos-photos-blur-detector
description: >-
  偵測 macOS「照片」App 圖庫中的手震、動態模糊、對焦到護網或主體失焦照片：以 1600px 高解析度結合 Apple Vision
  人臉與眼部區域銳利度分析，支援四級漸進門檻（疑似模糊、微糊、輕微失焦、輕微偏軟），逐月分批掃描並自動清空暫存檔，
  自動略過已檢視保留的照片，並以關鍵字標籤與獨立待確認相簿彙整供人工複核。當使用者要求找出模糊照片、清理失焦照、
  對照片加上模糊標籤或建立模糊照片待確認相簿時使用。本機資料夾（非「照片」App）的模糊篩選改用 event-folder-media-organizer。
---

# macOS Photos 模糊照片偵測與標籤整理 Skill

本 Skill 使用 macOS 原生 **Apple Vision 人臉偵測＋1600px 高解析度主體／眼部 Laplacian 銳利度分析**，精準抓出「人糊、背景清（如對焦到球場護網）」與手震動態模糊照片，同時透過眼部區域評估避免把「特寫皮膚平滑」誤判為模糊。**全程不刪除任何原始照片，僅附加關鍵字標籤並建立待確認相簿。**

> 適用範圍：只處理 macOS「照片」App 圖庫。本機 `YYYYMMDD 活動名稱` 資料夾的模糊篩選、去重與編號改用 `event-folder-media-organizer`；兩者共用同一套 Vision 分析程式與門檻。

## 四級漸進門檻（經實測校準）

| Tier | 建議標籤／相簿名 | 人臉門檻（face / eye Laplacian） | 無人臉中央門檻 | 適用情境 |
| :---: | --- | --- | :---: | --- |
| **1** | `疑似模糊` | `face < 36` 或 (`face < 58` 且 `eye < 52`) | `< 28` | 嚴重手震、明顯失焦、對焦到護網（最高精準度） |
| **2** | `微糊` | `face < 55` 或 (`face < 78` 且 `eye < 68`) | `< 45` | 輕微手震或主體偏糊 |
| **3** | `輕微失焦` | `face < 78` 或 (`face < 105` 且 `eye < 90`) | `< 65` | 較嚴格汰除邊緣失焦照 |
| **4** | `輕微偏軟` | `face < 98` 或 (`face < 128` 且 `eye < 110`) | `< 80` | 進階精選，只留最銳利照片 |

> 每一層都會自動排除已帶有模糊標籤（`疑似模糊`、`微糊`、`輕微失焦`、`輕微偏軟`、`進階模糊`）的照片，不會重複抓出使用者已決定保留的照片。

---

## 執行步驟

### Step 1：編譯 Swift Vision 分析程式
```bash
swiftc -O scripts/analyze_blur.swift -o /tmp/analyze_blur_bin
```

### Step 2：逐月掃描圖庫（自動清空暫存檔）
> **重要**：與 `Photos.app` 通訊、硬體 HEIC 解碼與 Apple Vision 皆須於沙盒外執行（`BypassSandbox: true`）。

```bash
# 範例：掃描 2026/10～2026/12，使用 Tier 1 標準
python3 scripts/run_blur_scan.py \
  --tier 1 \
  --start 2026-10 \
  --end 2026-12 \
  --bin /tmp/analyze_blur_bin \
  --out /tmp/blur_results_t1.json
```
- 腳本會自動逐月呼叫 [export_month_unreviewed.js](./scripts/export_month_unreviewed.js) 匯出尚未檢視的靜態照片（`.jpg`/`.jpeg`/`.heic`，略過影片與截圖）。
- 每掃完一個月立即以 `shutil.rmtree` 刪除暫存照片資料夾並更新進度檔，不佔用大量磁碟空間。
- 建議首次在新圖庫使用時，先掃描最近 1～3 個月驗證準度，確認符合預期再擴大至全年或全圖庫。

### Step 3：寫入關鍵字標籤並建立待確認相簿
```bash
osascript -l JavaScript scripts/tag_and_album.js /tmp/blur_results_t1.json "疑似模糊"
```
- [tag_and_album.js](./scripts/tag_and_album.js) 具冪等性（斷點續跑不會重複上標籤）。
- 自動附加指定關鍵字標籤（不覆蓋既有標籤），並分批（每批 50 張，避免 AppleEvent `-1712` 逾時）加入 **`待確認-模糊照片 / <標籤名>`** 相簿。

### Step 4：清理暫存檔並提示使用者檢視
```bash
rm -f /tmp/analyze_blur_bin /tmp/blur_results_t1.json
```
完成後向使用者回報各月命中統計與總張數，並提醒：
- 在待確認相簿中刪除確定不要的照片時，按 **`Command + Delete`（⌘⌫）** 才會從圖庫移至「最近刪除」。
- 在「圖庫」中檢視標籤：點 **顯示方式 → 後設資料 → 勾選「關鍵字」**，或點右上角 **篩選（漏斗圖示）** 依標籤篩選。

---

## V2 進階模糊偵測（[analyze_blur_v2.swift](./scripts/analyze_blur_v2.swift)）

針對室內球場高 ISO 雜訊、護網單像素紋理、多臉舞台照與無臉中央框縮放等原版盲區，V2 以五項高精準複合規則進行補篩（保留 `hasFace` 大特寫 `w > 320px` 保護，避免誤殺清晰近拍）：
- **B1（`noFace` 去 320px 壓縮 Bug）**：無臉中央 50% 框不強縮至 320px，避免把失焦修銳利（`scoreNoCap < 80`）。
- **B2（高 ISO／護網雜訊膨脹）**：3×3 高斯去噪後計算 `denoisedInner`，抓出原始 Laplacian 被雜訊或護網膨脹 6×～20× 的嚴重糊照。
- **B3（無外擴內臉／內眼）**：以原始未外擴 `boundingBox` 計算內臉與內眼銳利度，避免 15% 外擴吃到帽緣、背板或護網。
- **B4（`VNDetectFaceCaptureQuality`＋去噪複合）**：結合 Vision 人臉擷取品質與去噪銳利度，避免單獨使用 `VNQual` 誤殺清晰閉眼／瞇眼照。
- **B5（多臉舞台中位數）**：`faceCount >= 3` 時改核對全體人臉品質中位數（`medQual < 0.20`），避免前景路人或巨幅印刷海報掩蓋失焦主角。

V2 同樣透過 `run_blur_scan.py` 逐月匯出並自動清空暫存檔，建議在 Tier 1～4 檢視完後再補篩，並以 `進階模糊` 標籤區分：

```bash
swiftc -O scripts/analyze_blur_v2.swift -o /tmp/analyze_blur_v2_bin
python3 scripts/run_blur_scan.py --engine v2 \
  --start 2026-10 --end 2026-12 \
  --bin /tmp/analyze_blur_v2_bin \
  --out /tmp/blur_results_v2.json
osascript -l JavaScript scripts/tag_and_album.js /tmp/blur_results_v2.json "進階模糊"
rm -f /tmp/analyze_blur_v2_bin /tmp/blur_results_v2.json
```

> `scripts/analyze_blur.swift` 與 `scripts/analyze_blur_v2.swift` 同時收在 `event-folder-media-organizer`，讓兩個技能都能獨立安裝。修改門檻時兩邊一併更新，保持內容一致。

---

## 重要技術注意事項（避坑指南）
- **不可用 320px 小縮圖算模糊**：過度縮小會把失焦「修銳利」，必須以 1600px 解碼再裁切人臉區域計算。
- **必須做眼部區域加權**：近拍特寫的平滑皮膚會拉低整張臉的平均 Laplacian，加入眼部區域（人臉框上方 18%～55%）可大幅降低誤判。
- **HEIC 與 Vision 需在沙盒外執行**：沙盒內無法存取硬體 HEIC 解碼服務，會輸出全黑影像導致分數異常。
- **分批加入相簿（CHUNK=50）**：單次加入數百張或批次寫入過多關鍵字時容易觸發 AppleEvent `-1712` 逾時，使用小批次並保留斷點續跑機制。
