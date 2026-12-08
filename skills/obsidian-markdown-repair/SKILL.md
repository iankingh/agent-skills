---
name: obsidian-markdown-repair
description: 診斷並修復 Obsidian Markdown 筆記的局部破版或解析錯誤。當使用者指出某頁、某段、callout、引用、程式碼區塊、表格、frontmatter、wikilink、HTML、Mermaid 或 Dataview inline field 顯示壞掉，或要求檢查／修復 Obsidian 頁面格式時使用；適用於既有 .md 筆記的最小修補與修改後驗證。
---

# Obsidian Markdown Repair

修復既有 Obsidian 筆記的 Markdown 結構。優先找出使用者指出的局部問題，做最小修改，避免藉機重寫整頁內容。

## 工作流程

1. 讀取問題段落與附近的 frontmatter、標題、引用和 fence，確認目標筆記庫的格式慣例。
2. 有 Ruby 時，用[結構檢查器](scripts/check_markdown.rb)取得警示。若是 Dataview 的 <kbd>=</kbd> 衝突，用[修復腳本](scripts/fix_dataview_inline_code.rb)預覽，再視結果加 `--write`。以技能資料夾下的腳本路徑執行。
3. 依使用者描述判斷是語法錯誤、主題／外掛相容性，還是內容本身錯誤。
4. 使用 `apply_patch` 只修正問題區域；保留標題、frontmatter、使用者文字與既有連結。
5. 再執行檢查腳本。筆記受 Git 追蹤時，在筆記所在 repo 執行 `git diff --check -- <note.md>`。
6. 回報壞掉的位置、修法及驗證結果。若無法在本地重現視覺問題，清楚說明並請使用者確認閱讀模式。

## 修復規則

### Callout 與引用

標準 Obsidian callout 應為：

```markdown
> [!tip] 提示
> 內容
```

- callout 的內容行（包括內部段落間空行）都加上 `>`；只有標題的 callout 也是有效語法。下一行未加 `>` 時屬於 callout 外文，是否漏引述需人工判斷，不自動報錯。
- 若語法正確，但使用者明確表示該 callout 在其環境破版，改用相容性最高的一般引用：

```markdown
> **提示：** 內容
```

- 不要反覆把使用者已確認會壞掉的 `[!type]` 語法加回去。

### 程式碼圍欄

- 開啟與關閉 fence 各自放在獨立行，關閉行只保留 fence。
- 語言名稱緊接開啟 fence，例如 ` ```java `，不要把程式碼放在 info string 同一行。
- 避免 fence 前多餘縮排；除非它刻意位於清單或引用中。
- 外層示範包含三個反引號時，外層使用四個反引號。
- 不用單純計算 ` ``` ` 行數判斷平衡；四反引號與 code sample 會造成假陽性。使用附帶腳本的狀態解析。

### Frontmatter

- frontmatter 只能位於檔案開頭，並由兩個獨立的 `---` 包住。
- YAML 字串含冒號、井號或特殊符號時加引號。
- 不為了排版問題重排或刪除既有 properties。

### 表格、wikilink 與 HTML

- 表格每列維持相同欄數；儲存格內的 `|` 必要時寫成 `\|`。
- 確認 `[[target|alias]]`、`![[embed]]` 的括號成對；不要把 code block 裡的 `[[...]]` 誤判成連結。
- HTML 標籤要成對；若混用 HTML 與 Markdown 造成解析差異，優先改回純 Markdown。
- 保留 Obsidian wikilink，不把 vault 內連結改成一般 URL。

### Dataview 行內查詢衝突

Dataview 預設把行內 code span 中開頭的 <kbd>=</kbd> 當成 DQL 查詢前綴。在閱讀模式中，它會掃描渲染結果的所有 `<code>` 元素，所以手寫 `<code>==</code>` 也無法避開。因此，一般文字中的 <kbd>==</kbd>、<kbd>=SUM(A1:A3)</kbd>、<kbd>=</kbd> 或等價的 `<code>` 標籤會被 Dataview 嘗試解析，並可能顯示 `Dataview (inline field '='): Error`。

- 一般程式碼若內容以 <kbd>=</kbd> 開頭，改用 Dataview 不掃描的 HTML `<kbd>` 標籤，例如 `<kbd>==</kbd>` 或 `<kbd>=SUM(A1:A3)</kbd>`。
- 不要用 `<code>` 取代反引號；Dataview 在閱讀模式仍會解析它。
- 真正的 Dataview inline DQL 統一寫成 `` `= expression` ``，在 <kbd>=</kbd> 後保留一個空格。
- 不要關閉 Dataview 或修改全域 inline query prefix 來掩蓋單篇筆記問題，除非使用者明確要求變更外掛設定。
- 修復後執行檢查腳本；`suspicious inline code starts with =` 或 `HTML <code> starts with =` 代表仍有會被 Dataview 誤判的元素。
- 批次修復前先不帶 `--write` 執行 `fix_dataview_inline_code.rb` 檢視目標；確認後才以 `--write` 修改。腳本只處理 fenced code block 以外、以 <kbd>=</kbd> 開頭且等號後沒有空格的 code span，以及內容以 <kbd>=</kbd> 開頭的 HTML `<code>`。

## 修改原則

- 先相信使用者指出的實際顯示問題；語法規格上有效不代表其主題或外掛能正確渲染。
- 只修破版及緊密相關的錯誤。需要大幅整理內容時，改用 `obsidian-note-refiner`。
- 若問題涉及 Obsidian 特有語法，可參照可用的 `obsidian-markdown` 技能，並以目標 Vault 的實際渲染為準。
- 不修改 `.obsidian/workspace.json`、主題或外掛設定，除非使用者明確要求。

## 驗證

```bash
ruby "$repair_skill_dir/scripts/check_markdown.rb" "path/to/note.md"
ruby "$repair_skill_dir/scripts/fix_dataview_inline_code.rb" "path/to/note.md"
```

先將 `repair_skill_dir` 設為實際的技能資料夾路徑。沒有 Ruby 時，逐項人工核對並回報實際驗證範圍。

檢查腳本涵蓋 frontmatter 邊界、CommonMark fence、wikilink 開閉順序，以及 Dataview 的 <kbd>=</kbd> 行內查詢衝突。wikilink 掃描區分一般 Markdown 巢狀連結與跳脫括號；只有標題的 callout 不報錯，引用範圍是否符合原意由人工確認。視覺渲染仍以使用者實際 Obsidian 閱讀模式為準。

用 `ruby "$repair_skill_dir/scripts/test_check_markdown.rb"` 執行檢查器回歸測試。
