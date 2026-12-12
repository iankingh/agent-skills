# 使用與維護文件

| 要做的事 | 文件入口 |
| --- | --- |
| 找到、安裝或呼叫技能 | [技能索引](../README.md#技能索引)、[安裝方式](../README.md#使用方式)、[技能使用範例](usage.md) |
| 新增或更新技能與相關文件 | [專案作業規則](../AGENTS.md#目錄與收錄)、[收錄慣例](../README.md#收錄慣例) |
| 查詢本機技能對應的外部來源、下載鎖定版本或更新收藏 | [外部來源與收錄範圍](external-sync.md#本機技能對應的外部來源)、[外部專案同步](external-sync.md)、[收錄設定](../externals.yaml) |
| 驗證修改 | [專案驗證規則](../AGENTS.md#修改與驗證)、[YT 輔助工具測試](usage.md#yt-輔助工具與驗證) |

## 維護計畫與校驗紀錄

- [貢獻者歸屬修正計畫](contributors-cleanup-plan.md)記錄外部提交混入的原因、歷史重建步驟與驗收方式。

- 2026-10-31 的校驗涵蓋當時 `pstack` 和 `ub-mode` 的上游 Git 物件、檔案權限與同步測試結果。校驗範圍以紀錄內的 commit 為準。[外部專案校驗紀錄](verification/external-sync-2026-10-31.json)

## 目錄結構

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
├── usage.md                 # 技能使用範例與 YT 工具驗證
├── contributors-cleanup-plan.md # 貢獻者歸屬修正計畫
├── external-sync.md         # 版本同步、校驗與失敗處理
└── verification/           # 過往校驗紀錄
scripts/sync_externals.py    # 外部收藏同步與校驗工具
requirements-sync.txt        # 同步工具的 Python 依賴
tests/                       # 外部同步工具測試
.github/workflows/           # 外部同步排程、校驗與 YT 工具測試
```
