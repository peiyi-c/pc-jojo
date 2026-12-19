# pc-jojo：自用＋團隊共用的架構設計

日期：2026-12-19 · 狀態：已確認

## 目的

`pc-jojo` 是 Pei-Yi 的 agent skills library：自己在每台電腦、每份工作都能用，也能帶進各個團隊，讓同事安裝、使用並貢獻修改。

## 目標

- 自己與同事都用兩行指令安裝，不論登入哪個 Claude 帳號。
- 同事能透過 PR 貢獻；壞掉的 skill 進不了 `main`。
- 同一個 skill 在不同團隊照該團隊的規範運作，skill 本身不必改。

## 非目標

- 不放任何團隊或公司專屬的 skill 或設定。
- 不同步學習筆記等使用者資料。
- 現在不拆成多個 repo（未來可升級為方案 B，見下）。

## 反目標（做到了也算失敗）

- 公司名稱、內部系統、網址、ticket、同事名字出現在 repo 或其 git 歷史中。
- 改版悄悄改變 skill 的行為，讓已安裝的人措手不及。
- README 變長變雜：細節放在獨立文件。

## 限制

- repo 是 public：一切內容與歷史都公開。
- 部分同事的公司電腦沒有私人 GitHub 帳號：安裝必須不需登入。
- 這台電腦沒有 `gh`：GitHub 上的設定（branch protection 等）由 Pei-Yi 在網頁上操作。

## 方案

| 方案 | 內容 | 取捨 |
| --- | --- | --- |
| **A. 單一 repo + PR（採用）** | `pc-jojo` 為唯一 marketplace，Pei-Yi 為維護者，同事 fork 後提 PR | 最簡單、一個地方；所有修改經 Pei-Yi，人多時成瓶頸 |
| B. 個人 repo + 中性共用 repo | 個人風格 skill 留 `pc-jojo`，通用 skill 放共用 repo，同事共同維護 | 共同擁有、無瓶頸；兩個 repo 要管、每個 skill 要決定放哪 |
| C. 各團隊 fork | 團隊 fork 到公司 git，加內部 skill，再 PR 回來 | 可放內部內容；fork 漂移、同步成本高，且兩層規則已解決其需求 |

採用 A：目前只有一個 skill、貢獻者少。當 Pei-Yi 成為審核瓶頸時，把通用 skill 搬到中性共用 repo（B）。

## 設計

### 兩層

1. **`pc-jojo`（通用層）**：通用的做事方法。skill 遇到團隊規範時，寫成「若專案的 `CLAUDE.md` 有規定，照它做；否則用預設」。
2. **團隊 repo（團隊層）**：團隊規範寫在專案的 `CLAUDE.md`；在 `.claude/settings.json` 用 `extraKnownMarketplaces` 和 `enabledPlugins` 登記 `pc-jojo`，同事開專案時會被提示安裝。

### repo 結構

```
.claude-plugin/marketplace.json
.github/
  workflows/validate.yml          # 每個 PR 跑 plugin 驗證
  pull_request_template.md        # 貢獻檢查清單
  CODEOWNERS                      # Pei-Yi 審核所有變更
plugins/<plugin>/
  .claude-plugin/plugin.json
  skills/<skill>/SKILL.md
templates/skill/SKILL.md
docs/team-setup.md                # 團隊 settings.json 範例、更新方式
CONTRIBUTING.md                   # 貢獻規則
CHANGELOG.md                      # 每次改版一行
LICENSE                           # MIT
README.md                         # 維持短：介紹、安裝、連到上面三份文件
```

### 規則（寫進 CONTRIBUTING.md）

- **一個 plugin 一個 skill**，plugin 名稱等於 skill 名稱，可個別安裝。
- **寫給任何人用**：不寫死人名；觸發描述用一般人會說的話；路徑等設定有預設、可由使用者或專案的 `CLAUDE.md` 覆寫。
- **不放公司內容**：公司名稱、內部系統、網址、ticket、同事名字一律不收；團隊專屬的東西放團隊 repo。
- **版本**：每次修改都升 `plugin.json` 的 `version`（semver：改變既有行為升 major，新增功能升 minor，修正升 patch），並在 `CHANGELOG.md` 加一行。
- **本機測試**：提 PR 前用 `claude --plugin-dir plugins/<plugin>` 試用。
- 新 skill 從 `templates/skill/SKILL.md` 開始，從實際重複做過的工作寫起。

### pc-powerup 通用化

- description 與內文的「Pei-Yi」改為「the user」。
- 筆記位置：若使用者或專案的 `CLAUDE.md` 指定筆記資料夾則用它，否則用 `~/learning-notes/`。
- 其餘流程不變；升為 `0.2.0`，`CHANGELOG.md` 記錄。

### GitHub 設定（Pei-Yi 在網頁操作）

- `main` 開 branch protection：必須經 PR、`validate` 檢查通過、需 code owner 核准。
- 允許 fork（public repo 預設即可）。

## 交給實作者決定

- CI 裡安裝 Claude Code CLI 的方式；若 `claude plugin validate` 在 CI 需要登入，改用腳本檢查 JSON 格式、`name` 與資料夾一致、`marketplace.json` 與 `plugins/` 一致。
- PR template 與 CONTRIBUTING.md 的確切文字。

## 我（Claude）做的決定（已確認）

- 授權用 **MIT**：public 又收貢獻，沒有授權的話別人在法律上不能使用或修改。
- 一個 plugin 只放一個 skill（不打包）。
- 團隊設定範例放 `docs/team-setup.md`，不放 README，維持 README 精簡。
