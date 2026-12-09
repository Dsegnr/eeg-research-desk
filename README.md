# EEG Research Desk

跨被试脑电研究的证据工作流 Codex skill，支持论文与实际调用路径审查、评测口径核验、负结果检索及研究汇报与交接。

An evidence-driven skill for cross-subject EEG research. Trace papers to executable paths, audit evaluation boundaries, revisit negative results, and prepare evidence-linked reports and handoffs.

## 安装与调用

将本仓库克隆到 Codex 的技能目录，例如 `~/.codex/skills/eeg-research-desk`，重新加载技能后调用 `$eeg-research-desk`，同时提供你自己的项目位置和要审查的问题。技能入口为 [SKILL.md](SKILL.md)。不同宿主的技能目录以其配置为准。

检索脚本仅需 Python 3.12 及以上，无第三方依赖。

```sh
python scripts/search_evidence.py --root examples "synthetic"
python scripts/search_evidence.py --root /path/to/records --root /path/to/papers "LOSO"
python scripts/search_evidence.py --root /path/to/records --names-only "baseline"
python -m unittest discover -s tests -v
```

查询按字面匹配，不执行检索词。输出为本地绝对路径和行号，过长行截到 500 字符。默认每文件最多 2 MB、最多 30 条命中，可通过参数调整。隐藏目录、符号链接和 Windows 目录联接不被遍历；显式选择的根目录按解析后的路径访问。读取失败、非 UTF-8 和超限文件会被计为跳过。PDF、DOCX、PPTX 和图片需要适合其格式的读取工具。

检索范围内的文字可能包含私密信息，输出应保留在自己的工作区。示例为虚构内容。该公开版由实际研究工作流提炼，提供可配置规则、模板与只读脚本。

## 研究口径

严格 LOSO 时检查被试间数据边界。允许目标适配的论文需单独登记其信息使用。BTE 及其他选轮规则均须披露，比较以可比条件和完整预定范围为依据。科研结论仍需由使用者结合数据、实现与实际实验验证。

## 参考与许可

本地可链接文档的组织方式参考 [Obsidian Help](https://github.com/obsidianmd/obsidian-help)，方法与软件来源追踪参考 [duecredit](https://github.com/duecredit/duecredit)。本仓库为独立编写的工作流及脚本，采用 [MIT License](LICENSE)。
