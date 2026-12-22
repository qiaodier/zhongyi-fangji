# 中医方剂古籍检索 Skill

一个可离线使用的 Agent Skills 目录包：当前收录 78 首基础方，覆盖解表、清热、泻下、和解、温里、补益、理血、治风、妇科、儿科等传统分类，支持按方名、别名、方义、传统病证/表现、关键词和类别检索。

## 兼容标准

本项目采用便携式 Agent Skills 目录约定：每个 Skill 目录包含带 YAML frontmatter 的 SKILL.md，并将所需数据和脚本放在同一目录。已针对 Claude Code、Gemini CLI 和 Codex 的目录式 Skill 安装方式提供说明。

MVP 不包含 MCP Server；检索脚本可直接在本地运行。后续如有跨客户端远程调用需求，再单独增加 MCP 适配层。

## 安装

克隆仓库后，将 skills/zhongyi-fangji 目录复制到你所用客户端的 skills 目录。以下三组命令按所用客户端任选一组运行。

Claude Code（用户级）：

    git clone https://github.com/qiaodier/zhongyi-fangji.git
    mkdir -p ~/.claude/skills
    cp -R zhongyi-fangji/skills/zhongyi-fangji ~/.claude/skills/

Gemini CLI（用户级）：

    git clone https://github.com/qiaodier/zhongyi-fangji.git
    mkdir -p ~/.gemini/skills
    cp -R zhongyi-fangji/skills/zhongyi-fangji ~/.gemini/skills/

Codex（用户级）：

    git clone https://github.com/qiaodier/zhongyi-fangji.git
    mkdir -p ~/.codex/skills
    cp -R zhongyi-fangji/skills/zhongyi-fangji ~/.codex/skills/

也可以把上述克隆命令替换为当前仓库路径并直接复制。安装后在对应客户端中询问方剂知识，或显式调用 zhongyi-fangji。

## 检索与校验

要求 Python 3.9+，不需要第三方依赖。从仓库根目录运行：

    python3 skills/zhongyi-fangji/scripts/validate_data.py
    python3 skills/zhongyi-fangji/scripts/search_formulas.py --category 解表 无汗
    python3 skills/zhongyi-fangji/scripts/search_formulas.py 小柴胡汤 大柴胡汤
    python3 skills/zhongyi-fangji/scripts/search_formulas.py 咳嗽
    python3 skills/zhongyi-fangji/scripts/search_formulas.py --category 补益 --json

多个检索词按 OR 匹配；类别过滤可与关键词组合。JSON Schema 位于 skills/zhongyi-fangji/schema/formula.schema.json。

## 典型提问 Demo

1. “请列出解表类基础方中，与传统‘无汗’表述相关的方剂，并说明方义摘要和古籍来源。”
   对应命令：python3 skills/zhongyi-fangji/scripts/search_formulas.py --category 解表 无汗
2. “小柴胡汤和大柴胡汤在传统方义与证候表述上有什么区别？请标明来源。”
   对应命令：python3 skills/zhongyi-fangji/scripts/search_formulas.py 小柴胡汤 大柴胡汤
3. “有哪些补益类代表方？请只介绍传统理论中的功用和来源，不给个人用方建议。”
   对应命令：python3 skills/zhongyi-fangji/scripts/search_formulas.py --category 补益

## 数据来源与整理说明

来源字段指向《伤寒论》《金匮要略》《温病条辨》《太平惠民和剂局方》《小儿药证直诀》《脾胃论》《内外伤辨惑论》《备急千金要方》《景岳全书》《医林改错》《傅青主女科》《医学心悟》等古籍；全部实际引用的来源目录见 skills/zhongyi-fangji/data/formulas.json 的 sources，选材规则见 REFERENCES.md。文献归属是传统方源线索，不代表逐条版本校勘或唯一“最早出处”；同名方如有原典差异应结合相应 source 及 notes 核对。古籍原作属于公有领域；现代教材、点校注释和数据库不因所整理古籍公有领域而自动成为公有领域。本仓库不复制现代教材或特定现代版本的原文。方义、证候摘要、传统病证/常见表现和检索关键词为项目自拟学习概述，尚需专业人员逐条复核。traditional_indications 表示古典方书中的传统病证与表现，不等同于现代医学诊断，也不用于判断某个人是否适用方剂。

新增条目中的剂量字段严格分开：original_dose 仅表示古籍原单位剂量，核验原典确未载时为 null，尚未核验时标为 TODO / 待人工核对；modern_ref_dose 是现代学习参考字段，未核对时同样标为 TODO / 待人工核对，不从原单位推算或杜撰现代克数。role 无法可靠确认时为 null。每条新增记录保留统一 caution 免责声明。

代码和项目自编摘要以仓库 LICENSE 为准。古籍来源作品的公有领域属性不代表任何现代校注本、数据库或影印版本也可不受限制地复制。

## 医疗免责声明

本项目仅供传统医学史与方剂理论学习，不提供医疗诊断、治疗建议、个体化选方、药物组成/剂量或加减方案，也不证明任何古方具有现代临床疗效。不得据此自行用药。孕妇、儿童、慢性病患者、过敏人群以及正在使用其他药物者，应先咨询具备资质的医疗专业人员。症状持续、加重或出现急症时，应及时寻求医疗救助。部分古方条目附有安全提示，检索时应完整保留；这些提示不替代专业医疗评估。

## 许可证

见 LICENSE。
