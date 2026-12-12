# agent-skills

[![外部收藏檢查](https://github.com/iankingh/agent-skills/actions/workflows/check-externals.yml/badge.svg?branch=main)](https://github.com/iankingh/agent-skills/actions/workflows/check-externals.yml)
[![YouTube 筆記工具測試](https://github.com/iankingh/agent-skills/actions/workflows/check-yt-video-to-notes.yml/badge.svg?branch=main)](https://github.com/iankingh/agent-skills/actions/workflows/check-yt-video-to-notes.yml)

A collection of AI agent skills I use, build, and discover.

收錄自己常用、自製或改編的 AI agent skills，以及網路上探索收集的技能資源。技能內容以繁體中文為主，每個 skill 使用獨立資料夾保存完整指令與相關檔案。

## 目錄結構

技能集中在 `skills/`，沿用 [OpenAI Skills](https://github.com/openai/skills) 與 [Anthropic Skills](https://github.com/anthropics/skills) 官方技能庫的收錄方式。外部專案以 Git submodule 放在 `external/`。

```text
README.md                    # 技能索引、安裝與收錄方式
AGENTS.md                    # 專案代理工作規則
skills/
└── <skill-name>/
    ├── SKILL.md             # 技能的適用情境與工作流程
    ├── agents/openai.yaml   # 選用：技能的顯示、呼叫與相依設定
    ├── scripts/             # 選用：技能使用的程式
    ├── references/          # 選用：補充文件
    ├── tests/               # 選用：技能專用測試
    └── assets/              # 選用：範本與資源
external/
├── ub-mode/                 # unclebob/ub-mode submodule
├── cursor-plugins/pstack/   # cursor/plugins 的 pstack 外掛
├── frontend-design/        # Anthropic 的前端設計技能
├── ui-ux-pro-max/          # 完整的 UI UX Pro Max 上游專案
├── pre-review-checklist/   # Talisik 的 PR 送審前檢查清單
├── frontend-spec/          # Talisik 的元件規格技能
├── test-generator/         # TerminalSkills 的測試產生技能
├── mattpocock-skills/      # Matt Pocock 的工程技能集
├── mattpocock-skills-archive/ # 本機保留的 Matt Pocock 歷史技能
├── impeccable/            # Impeccable 的 Codex 技能
├── web-design-guidelines/ # Vercel 的介面審查規範
├── understand-anything/   # 程式碼知識圖譜與儀表板
├── obsidian-skills/       # Obsidian 官方技能
├── mermaid-visualizer/    # Axton 的 Mermaid 圖表技能
├── tutor/                 # StudyVault 互動問答
└── skills-manager-examples/ # Skills Manager 的兩份範例技能
.gitmodules                  # Submodule 來源、路徑與追蹤分支
externals.yaml               # 關注的子目錄、必要檔案與收藏資訊
docs/
├── README.md                # 維護文件入口
├── external-sync.md         # 版本同步、校驗與失敗處理
└── verification/           # 過往校驗紀錄
scripts/sync_externals.py    # 外部收藏同步與校驗工具
requirements-sync.txt        # 同步工具的 Python 依賴
tests/                       # 外部同步工具測試
.github/workflows/           # 外部同步排程、校驗與 YT 工具測試
```

目前自製內容都是技能。未來收錄自製的獨立子代理時，本專案使用根目錄 `agents/<工具名稱>/` 保存定義，有實際內容才建立資料夾。這裡的 `skills/` 與未來的 `agents/` 是內容庫的收錄位置，實際安裝與載入位置依目標工具文件操作。維護本專案時，請參考 [專案作業規則](AGENTS.md) 與 [維護文件](docs/README.md)。

## 技能索引

### Obsidian 筆記管理

| Skill | 用途 | 來源 |
| --- | --- | --- |
| [obsidian-note-refiner](skills/obsidian-note-refiner/SKILL.md) | 依筆記類型整理指定 Obsidian Vault 的既有筆記，判斷輕修、重整或跳過，維持屬性規格、來源及雙向連結。 | 自製，共用版本 |
| [obsidian-literature-note-refiner](skills/obsidian-literature-note-refiner/SKILL.md) | 整理既有 Obsidian 文獻筆記的摘要、來源、作者、屬性、Markdown 與關聯導航；不處理新素材建頁或檔名批次分類。 | 自製，共用版本 |
| [obsidian-literature-note-enricher](skills/obsidian-literature-note-enricher/SKILL.md) | 補讀文獻、圖表與影片來源，核對作者、日期及實際閱讀範圍，區分原作、查核與整理者補充 | 自製，共用版本 |
| [literature-organizer](skills/literature-organizer/SKILL.md) | 依指定 Vault 慣例整理文獻筆記檔名、匯出識別碼、主題分類及重複候選，核對原稿並修復受影響連結。 | 自製，共用版本 |
| [obsidian-permanent-note-refiner](skills/obsidian-permanent-note-refiner/SKILL.md) | 整理既有永久筆記，收斂成單一概念，核對成熟度、來源及雙向連結。 | 自製，共用版本 |
| [obsidian-journal-note-refiner](skills/obsidian-journal-note-refiner/SKILL.md) | 整理及還原歷史日誌，按內容去重，保留原日期、任務與計分狀態 | 自製，共用版本 |
| [obsidian-zettelkasten](skills/obsidian-zettelkasten/SKILL.md) | 整理文獻、永久筆記與 MOC，管理屬性及雙向連結；整套課程先沿用目的地課程結構分流 | 自製，共用版本 |
| [obsidian-cli](skills/obsidian-cli/SKILL.md) | 操作指定 Vault，核對附件與 ZIP 的正式內容對照，依授權清理並修復連結 | 自製，共用版本 |
| [obsidian-markdown-repair](skills/obsidian-markdown-repair/SKILL.md) | 局部修復 Markdown 破版、wiki 連結或 Dataview 行內程式碼衝突，附 Ruby 檢查與修復工具 | 自製，由 Vault 版移植 |
| [obsidian-review](skills/obsidian-review/SKILL.md) | 回顧週誌、月誌及遷移一般待辦，沿用目的地的模板、配額與計分規則 | 自製，由 Vault 版移植 |

### 媒體筆記與學習

| Skill | 用途 | 來源 |
| --- | --- | --- |
| [ig-post-to-notes](skills/ig-post-to-notes/SKILL.md) | 整理 Instagram 單篇貼文與完整輪播，保留來源與提示詞；依要求存入 Obsidian | 自製，共用版本 |
| [organize-event-albums](skills/organize-event-albums/SKILL.md) | 依日期與場次整理本機相簿，按拍攝日期與已確認人物命名照片及影片，保留 Live Photo 配對與可還原的改名對照表 | 自製，共用版本 |
| [macos-photos-organizer](skills/macos-photos-organizer/SKILL.md) | 整理 macOS「照片」App 圖庫，在最外層建立每日獨立相簿並依「YYYYMMDD-活動名稱或地點 - 人物名稱」命名，結合現場照片辨識、網路比對與重複／空相簿清理 | 自製，共用版本 |
| [image-reader](skills/image-reader/SKILL.md) | 轉寫圖片文字與程式碼、解讀圖表或流程，依需要整理成筆記 | 自製，由 Vault 版移植 |
| [yt-video-to-notes](skills/yt-video-to-notes/SKILL.md) | 將 YouTube 影片或播放清單轉成資料夾中的繁中 Markdown，單支一篇、清單建立總覽與章節；提供音訊長度核對、逐字稿分段、時間戳、繁中檢查與續作工具 | 自製，共用版本 |
| [obsidian-video-cornell-timeline](skills/obsidian-video-cornell-timeline/SKILL.md) | 把既有影片重點轉成 Obsidian 康乃爾筆記，對照提示欄、筆記欄與已核對的 YouTube 時間軸 | 自製，由 Vault 版移植 |
| [tutor-setup](skills/tutor-setup/SKILL.md) | 將文件或程式碼轉成可追溯的學習筆記與練習，核對 PDF 圖表、章節索引與原文證據 | 自製，共用版本 |

### 開發與技能研究

| Skill | 用途 | 來源 |
| --- | --- | --- |
| [ai-project-layout](skills/ai-project-layout/SKILL.md) | 建立或整理 AI 協作目錄、`AGENTS.md`、維護文件與技能索引，依專案用途補上 API、外部依賴或決策紀錄。 | 自製 |
| [frontend-workflow](skills/frontend-workflow/SKILL.md) | 選擇頁面的視覺方向與設計系統、撰寫元件規格、補上互動測試，或在送審前檢查前端變更。 | 依 [CodeLove 文章](https://codelove.tw/@tony/post/qEk7M3) 的五個主題重新撰寫 |
| [code-review-workflow](skills/code-review-workflow/SKILL.md) | 依變更風險審查程式碼，驗證具體缺陷、去除重複意見並讓修正後複查收斂 | 自製 |
| [git-commit-content](skills/git-commit-content/SKILL.md) | 根據實際 Git 變更，產生、修改或檢查繁體中文提交訊息，區分 Conventional Commits 規格、專案規則與文字偏好 | 自製 |
| [skill-research](skills/skill-research/SKILL.md) | 依工作需求搜尋與比較 Agent Skills，核對適配性、觸發重疊、維護證據、相依與資料流向，提出有來源的採用建議 | 自製 |

## 使用方式

### 安裝至 Codex

將想使用的**完整技能資料夾**複製到 Codex 的 skills 目錄，保留 `SKILL.md`、`agents/openai.yaml` 與技能包含的 `references/` 等支援檔案。以下指令在此 repo 根目錄執行，預設安裝至 `~/.codex/skills`；若有設定 `CODEX_HOME`，則使用該位置下的 `skills`。

先檢查目的地。同名技能若已存在，請先將原資料夾移到 skills 目錄之外的備份位置，再安裝，避免合併或覆寫現有設定。

```sh
skill_name=git-commit-content
skill_root="${CODEX_HOME:-$HOME/.codex}/skills"

if [ -e "$skill_root/$skill_name" ] || [ -L "$skill_root/$skill_name" ]; then
  printf '同名技能已存在，請先移出並備份：%s\n' "$skill_root/$skill_name"
else
  mkdir -p "$skill_root"
  cp -R "skills/$skill_name" "$skill_root/$skill_name"
fi
```

安裝其他技能時，將 `skill_name` 改為「技能索引」中的資料夾名稱。Obsidian、IG 與 YT 共用版不預設個人筆記庫路徑；使用時指定目的地，分類、附件與備份政策沿用目標 Vault 的 `AGENTS.md` 或既有要求。Obsidian 相關技能可獨立使用，也可一併安裝；不需要同時安裝私人 Vault 的其他技能。

### 呼叫範例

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

### 附件清理與歷史日誌還原

```text
使用 $obsidian-cli 核對我指定 Vault 的附件與 ZIP，建立原檔到正式筆記的對照。
依我的清理範圍處理；區分完整收錄、只有摘要及獨有歷史版本，更新受影響連結。
```

```text
使用 $obsidian-journal-note-refiner 將這份備份中的舊日誌還原到原日期。
先比對現有日誌與候選副本，內容相同只還原一份，保留任務與勾選狀態。
```

附件判定以內容及已確認對照為準；有對應頁面不代表舊版與現有內容逐位元相同。ZIP 的清理或保留遵循當次要求，不為已依使用者意圖清理的檔案自動補建備份。日誌還原不重新配發任務，也不為補齊導航自動建立空日誌或週計畫。

### YT 輔助工具與驗證

- `build.py`：將草稿標記轉成影片時間戳及相對 Markdown 連結（另支援 Obsidian），以來源與 SHA-256 記錄章節，檢查缺集與續作狀態。
- `sources.py`：核對 WAV 實際樣本長度或 ffprobe 音訊長度，並按秒數區間讀取 SRT、VTT 與 JSON 逐字稿；不把長度相符當成內容已驗證。
- `chk.py`：唯讀檢查新撰寫內容中的疑似簡體與台灣用語，保留原文供人工判讀。

工具需 Python 3.10 以上；`chk.py` 另需 `opencc-python-reimplemented`。安裝方式與指令詳見 [YT 工具說明](skills/yt-video-to-notes/references/tools.md)。這些工具不套用於原文匯入。

確認 `python3 --version` 為 Python 3.10 以上，再從 repo 根目錄建立虛擬環境、安裝固定版本的依賴並執行完整測試：

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r skills/yt-video-to-notes/requirements.txt
.venv/bin/python -B -m unittest discover -s skills/yt-video-to-notes/tests -v
```

完整測試包含 OpenCC 整合案例；缺少依賴會失敗，不再跳過。`.venv/` 已排除於 Git，日後重跑可直接使用最後一行指令。

## 收錄慣例

- **自製或改編技能**：放在 `skills/<skill-name>/`，保存完整技能資料夾。README 記錄用途與來源；改編版本另註明原始連結、版本或 commit，以及修改內容，並保留適用的原作者授權與署名。
- **技能附屬設定**：`skills/<skill-name>/agents/openai.yaml` 依 [OpenAI 文件](https://learn.chatgpt.com/docs/build-skills) 隨技能保留，設定顯示資訊、呼叫政策、預設提示詞與工具相依；它不是獨立子代理定義，安裝技能時一併保留。
- **自製獨立子代理**：未來放在根目錄 `agents/<工具名稱>/`，依工具格式保存，並在 README 記錄用途、適用工具及安裝位置。不同工具各自維護定義，例如 [Claude Code](https://code.claude.com/docs/en/sub-agents) 的 `.claude/agents/` 與 [Cursor](https://cursor.com/docs/subagents) 的 `.cursor/agents/`；不預設同一份定義可跨工具通用，也不預先建立空資料夾。
- **外部收藏**：以 `.gitmodules` 記錄來源，透過 Git 鎖定各 submodule 的上游 commit。`externals.yaml` 記錄關注的子目錄、必要檔案、用途、收藏理由與試用狀態。各 submodule 保留上游原有的路徑、檔案、授權與署名。
- **來源標示**：區分自製、改編與外部收藏；未實際試用的項目標示「待試用」，不宣稱已驗證。

## 授權

本專案的原創技能、程式與文件採用 MIT 授權。重用或散布時，請隨副本保留著作權與授權聲明。[授權全文](LICENSE)

`external/` 下各專案依各自的上游授權條款使用。改編技能中的第三方素材保留原作者的權利與署名，使用時請查閱該技能標示的來源與授權。

## 外部收藏

在 repo 根目錄用 `checkout` 下載鎖定版本。整個專案的收藏會完整展開，指定子目錄的收藏只展開對應的技能或外掛。各項路徑見[外部同步說明](docs/external-sync.md)。安裝與相依工具請依原始專案文件操作。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-sync.txt
.venv/bin/python -B scripts/sync_externals.py checkout
```

下表由 `externals.yaml` 與 Git index 的 submodule 版本產生。中文介紹、收藏理由與試用狀態請修改 YAML，再執行 `render`。外部技能集包含多個入口時，可在維護文件查到本機使用的技能名稱、上游路徑與歷史收藏範圍。[外部來源與收錄範圍](docs/external-sync.md#本機技能對應的外部來源)

<!-- EXTERNALS:START -->

| 項目 | 用途 | 收藏理由 | 試用狀態 | 鎖定版本 |
| --- | --- | --- | --- | --- |
| [ub-mode](https://github.com/unclebob/ub-mode/tree/3da62bf3fcfd2034de41f30d920d2739e566171f) | 強調 TDD、重構與品質檢查的工程紀律 Skill，結合 Crapper、Dryer、Mutator 檢視複雜度、重複與測試品質 | 將「先做對行為、再改善結構」整理成可重複使用的開發流程，適合研究如何把品質要求轉成具體檢查 | 待試用 | [3da62bf](https://github.com/unclebob/ub-mode/commit/3da62bf3fcfd2034de41f30d920d2739e566171f) |
| [pstack](https://github.com/cursor/plugins/tree/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack) | 以 `/poteto-mode` 串接任務規劃、開發、驗證與多代理協作的工作流外掛；主要使用環境為 Cursor，另有官方 Claude Code 適配說明 | 依任務選擇工作流程，並把設計、平行探索、審查與實際驗證串在一起，適合研究完整的代理工作流 | 待試用 | [aa9d1df](https://github.com/cursor/plugins/commit/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb) |
| [frontend-design](https://github.com/anthropics/skills/tree/41bbe19d1a1a7eaab5e7bb9050a417e5c6cffc8f/skills/frontend-design) | Anthropic 的前端設計技能，從使用情境選定視覺方向，再落實於字體、配色、動效與版面 | 適合參考設計簡報如何轉成具體的介面選擇 | 待試用 | [41bbe19](https://github.com/anthropics/skills/commit/41bbe19d1a1a7eaab5e7bb9050a417e5c6cffc8f) |
| [ui-ux-pro-max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/10228aa6ab781b803a3f3fe9e47c19344376d728) | 依產品類型與技術棧搜尋設計風格、配色、字體搭配及 UX 指引，產生設計系統 | 可查閱設計建議背後的資料、搜尋程式與平台範本，研究同一套規範如何套用到不同介面 | 已試用 UX 查詢（2de1134）。查「排序欄首 鍵盤導覽」得到 0 筆，改用 `keyboard navigation` 找到可用於驗收的指引：用 Tab 依畫面順序移動，確認每個操作項目的焦點都清楚可見。 | [10228aa](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/commit/10228aa6ab781b803a3f3fe9e47c19344376d728) |
| [pre-review-checklist](https://github.com/talisik-ai/claude-skills/tree/88af058145c54f7d863d106d4f736426a64e3061/packages/skills/pre-review-checklist) | Talisik 的 PR 送審前檢查清單，逐項檢查變更並列出需要修正的問題 | 可作為交給 QA 或技術負責人前的自查範本 | 待試用 | [88af058](https://github.com/talisik-ai/claude-skills/commit/88af058145c54f7d863d106d4f736426a64e3061) |
| [frontend-spec](https://github.com/talisik-ai/claude-skills/tree/60e3d38c30fccbf2d0e88c095b0fdbd91eb439b5/packages/skills/frontend-spec) | Talisik 的前端元件規格技能，將需求整理成 TypeScript 介面與使用範例 | 方便在實作前核對元件的輸入、使用方式與預期行為 | 待試用 | [60e3d38](https://github.com/talisik-ai/claude-skills/commit/60e3d38c30fccbf2d0e88c095b0fdbd91eb439b5) |
| [test-generator](https://github.com/TerminalSkills/skills/tree/33b765f0904561257112a98d21df5383a6e77113/skills/test-generator) | 依既有程式產生測試，支援 Jest 與 Vitest，涵蓋邊界案例、斷言與相依模擬 | 作為 CodeLove 文中 Test Gen 範例的替代技能，有可追蹤的 Git 上游 | 待試用 | [33b765f](https://github.com/TerminalSkills/skills/commit/33b765f0904561257112a98d21df5383a6e77113) |
| [mattpocock-skills](https://github.com/mattpocock/skills/tree/3744ea927a04433bce380acf70dcb4e7aa18c217) | Matt Pocock 的工程技能集，涵蓋需求釐清、測試驅動開發與程式架構改善 | 可參考如何用提問釐清設計決策，再把需求拆成可逐步測試與實作的工作 | 待試用 | [3744ea9](https://github.com/mattpocock/skills/commit/3744ea927a04433bce380acf70dcb4e7aa18c217) |
| [impeccable](https://github.com/pbakaus/impeccable/tree/1fa36c1d1b478d7bb3bc8ec51c9a5e94ce2e7b61/.agents/skills/impeccable) | Paul Bakaus 的前端與產品介面設計技能，涵蓋設計方向、介面調整、視覺審查與品質檢查 | 對應本機安裝的 Codex 技能，保存設計參考與上游工具入口 | 待試用 | [1fa36c1](https://github.com/pbakaus/impeccable/commit/1fa36c1d1b478d7bb3bc8ec51c9a5e94ce2e7b61) |
| [web-design-guidelines](https://github.com/vercel-labs/agent-skills/tree/53b6e3ddf96b3fa83af97b1783ed805b582ad3a7/skills/web-design-guidelines) | Vercel Labs 的網頁介面規範審查技能，檢查可及性、互動、表單及顯示問題 | 可對照上游規則審查前端程式碼，並依檔案位置回報問題 | 待試用 | [53b6e3d](https://github.com/vercel-labs/agent-skills/commit/53b6e3ddf96b3fa83af97b1783ed805b582ad3a7) |
| [understand-anything](https://github.com/Lum1104/Understand-Anything/tree/b232f356446295e4eaa05b9b285e08ce5cd5e8a0) | 以程式碼知識圖譜查看架構、模組關係、變更影響與業務流程，支援導覽與問答 | 保留本機安裝的七個入口，以及共用的圖譜、儀表板與分析套件 | 待試用 | [b232f35](https://github.com/Lum1104/Understand-Anything/commit/b232f356446295e4eaa05b9b285e08ce5cd5e8a0) |
| [obsidian-skills](https://github.com/obsidianmd/obsidian-skills/tree/9c9560a870fd490b0e1a847f2c8401a50e2d931d/plugins/obsidian) | Obsidian 官方技能集，收錄本機已有的 Defuddle 網頁擷取、JSON Canvas、Bases 與 Obsidian Markdown | 將本機筆記庫的技能對應回官方來源，保留規格範例及相關參考 | 待試用 | [9c9560a](https://github.com/obsidianmd/obsidian-skills/commit/9c9560a870fd490b0e1a847f2c8401a50e2d931d) |
| [mermaid-visualizer](https://github.com/axtonliu/axton-obsidian-visual-skills/tree/e527abea65e5ea55f6eb8e39bfe351d7ee12ff8e/mermaid-visualizer) | Axton 的 Mermaid 圖表技能，將文字整理成流程圖、架構圖、心智圖等 | 對應本機安裝的 Mermaid 技能，保留語法參考 | 待試用 | [e527abe](https://github.com/axtonliu/axton-obsidian-visual-skills/commit/e527abea65e5ea55f6eb8e39bfe351d7ee12ff8e) |
| [tutor](https://github.com/bevibing/tutor-skills/tree/a2c17b527d4ef5daf8425826b66952c9b43eea09/skills/tutor) | bevibing 的 StudyVault 互動問答技能，按概念安排測驗、複習並追蹤熟練度 | 保留本機問答技能的上游來源，可搭配既有 StudyVault | 待試用 | [a2c17b5](https://github.com/bevibing/tutor-skills/commit/a2c17b527d4ef5daf8425826b66952c9b43eea09) |
| [mattpocock-skills-archive](https://github.com/mattpocock/skills/tree/2ab958093e83e0ec752e6c1c5932da465bf23e0c) | Matt Pocock 技能集的歷史版本，包含 batch-grill-me 及 Skills Manager 收藏的八個舊技能 | 本機技能來自這個 commit，主線版本已沒有這九個技能的原路徑 | 待試用 | [2ab9580](https://github.com/mattpocock/skills/commit/2ab958093e83e0ec752e6c1c5932da465bf23e0c) |
| [skills-manager-examples](https://github.com/iankingh/skills-manager/tree/c15a76ecdcb86c8ae14a98cb3d15c52633e53409/skills) | Skills Manager 專案提供的程式碼審查與離線架構技能範例 | 本機 Skills Manager 收藏的兩份範例可追溯至原專案 | 待試用 | [c15a76e](https://github.com/iankingh/skills-manager/commit/c15a76ecdcb86c8ae14a98cb3d15c52633e53409) |

<!-- EXTERNALS:END -->

### 延伸閱讀

- [CodeLove〈前端開發必裝 Skill 清單〉](https://codelove.tw/@tony/post/qEk7M3) 涵蓋前端設計、設計系統、程式碼審查、元件規格與測試產生。文中的 Code Review 對應安裝名稱 `pre-review-checklist`。Test Gen 是文章範例，本收藏選用 TerminalSkills 的 `test-generator` 作為替代。
- [Tony.Wu〈UI UX Pro Max 實戰〉](https://www.itnotetk.com/2026/04/20/ui-ux-pro-max-實戰：讓-claude-告別醜-ui，內建百種樣式與設計規範/) 介紹如何在 Claude 的前端開發流程中運用設計風格與規範。

### 更新外部專案

每週一台北時間 **09:17** 檢查上游（UTC 01:17），也可以在 GitHub Actions 的 [Sync external projects](https://github.com/iankingh/agent-skills/actions/workflows/sync-externals.yml) 手動執行。有新版本時會建立或更新 `codex/sync-external-skills` PR，提交 submodule 的鎖定版本與 README 表格供審查。子目錄收藏只在上游提交影響該路徑時更新。

本機操作需 Git 與 Python 3.10 以上。從乾淨的 Git 工作目錄執行，`update` 有變更時會建立同步提交：

```sh
.venv/bin/python -m pip install -r requirements-sync.txt
.venv/bin/python -B scripts/sync_externals.py update
.venv/bin/python -B scripts/sync_externals.py checkout
.venv/bin/python -B scripts/sync_externals.py check --checkout
```

只修改中文介紹與試用狀態時，離線更新表格：

```sh
.venv/bin/python -B scripts/sync_externals.py render
.venv/bin/python -B scripts/sync_externals.py check
```

排程需將 workflow 放到預設分支，並在儲存庫設定允許 GitHub Actions 建立 PR；完整設定、驗證、失敗處理及版本重現方式見 [外部同步說明](docs/external-sync.md)。
