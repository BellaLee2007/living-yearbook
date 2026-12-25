![Living Yearbook 封面](docs/cover.jpg)

# Living Yearbook · 流光年鉴

[English](README.md) · [紫荆书院年鉴案例](https://zijing-yearbook-2026-pages.pages.dev/) · [Skill 主文件](skills/living-yearbook/SKILL.md) · [数据格式](skills/living-yearbook/references/data.md) · [MIT 协议](LICENSE)

**把一年的推文、照片和活动记录，做成一本能翻阅、能互动、能留下个人记忆的数字年鉴。**

作者 **Li Mohan**。这个项目源自清华大学紫荆书院 2026 数字年鉴的制作经历。仓库包含一套给 AI Agent 使用的工作指南、一组本地数据处理工具和一份可以直接运行的中英双语网站。

**v0.6** · [多人留言审核](skills/living-yearbook/references/community.md) · [视觉预设](skills/living-yearbook/references/design.md) · [浏览器验收](skills/living-yearbook/references/qa.md)

**v0.2** · [导入 Excel、CSV，合并推文并核对活动](skills/living-yearbook/references/intake.md)。

## 安装 Skill

准备好 Node.js 和支持 Agent Skills 的客户端，例如 Codex。在终端运行

```sh
npx skills add BellaLee2007/living-yearbook --skill living-yearbook
```

根据安装器提示选择客户端。也可以把完整的 [living-yearbook 文件夹](skills/living-yearbook) 复制到 Codex 用户技能目录，通常是 `~/.codex/skills/`。开启新会话后可直接提出需求。

**从零开始**

> 使用 $living-yearbook，帮我们社团制作一本中英双语数字年鉴。先整理这个文件夹里的推文和照片，合并预告与回顾，列出需要核实的日期，再生成可在本地打开的网站。暂时不要发布。

**更新已有年鉴**

> 使用 $living-yearbook，把十二月新增的文章同步到现有年鉴。核对活动时间、年度数字和照片，保留已收藏的内容与原来的链接。发布之前先给我看变更清单。

## 先试一本示例

![提灯观星社的六篇插画手记](docs/logbook.gif)

《提灯观星社》讲的是一个虚构社团的六个夜晚。你可以展开来信、翻看每月故事、切换语言、标记在场和收藏，再生成一张 3:4 的个人年度海报。无需登录或申请 API 密钥。

也可以直接运行示例。使用 Python 3.10 或更高版本，建议在虚拟环境中执行以下命令。

```sh
git clone https://github.com/BellaLee2007/living-yearbook.git
cd living-yearbook
python -m pip install -r skills/living-yearbook/scripts/requirements.txt
python skills/living-yearbook/scripts/yearbook.py init my-book --sample
python skills/living-yearbook/scripts/yearbook.py check my-book
python skills/living-yearbook/scripts/yearbook.py build my-book --out preview
```

打开 **`preview/index.html`** 即可浏览。部分浏览器会限制本地文件存储。如需测试刷新后保留标记，可运行 `python -m http.server 8000 --bind 127.0.0.1 --directory preview`，然后访问 [本地预览](http://127.0.0.1:8000)。

## 换成自己的故事

1. 另选一个私有工作目录，执行 `init` 时去掉 `--sample`。参照[示例数据](skills/living-yearbook/assets/sample/book.json)填写 `book.json`，把获准使用的图片放进 `media/`。
2. 每篇故事保留固定编号，填写真实活动日期、中英文标题与正文、来源和审核状态。把同一次活动的预告和回顾合并。同一家公司不同日期的参访可以分别记录。
3. 运行 `check` 检查日期、缺失字段、低分辨率和重复图片。补充新资料时，先用 `update` 预览变更，再加 `--apply` 保存。相同编号会整条替换，请事先备份。
4. 用 `build` 生成新的预览目录。想调整视觉和交互，可以复制[网站模板](skills/living-yearbook/assets/site)，用 `--kit` 指定修改后的目录。以下命令会把上面的示例打包成 ZIP。

```sh
python skills/living-yearbook/scripts/yearbook.py package my-book --out release.zip
```

## 功能边界

| 内容 | 首版提供 |
|---|---|
| [内容整理](skills/living-yearbook/references/collection.md) | 指导 Agent 处理经授权的资料，核对日期、来源和统计口径。 |
| [视觉叙事](skills/living-yearbook/references/design.md) | 从共同记忆中选取线索，设计章节衔接、双语文案、照片构图和移动交互。 |
| [构建工具](skills/living-yearbook/references/data.md) | 校验结构化数据，识别重复或相似图片，导出 WebP，生成网站或 ZIP。 |
| [个人旅程](skills/living-yearbook/references/community.md) | 在本设备记录在场和收藏，海报列出最多七篇故事，统计涵盖全部标记。 |
| [后续维护](skills/living-yearbook/references/maintenance.md) | 增量更新、发布验收、保留读者标记和部署建议。 |

[紫荆书院年鉴](https://zijing-yearbook-2026-pages.pages.dev/)是独立制作的线上案例。学校品牌、吉祥物、真实同学录和后台配置均未收入仓库。读取秀米或微信公众号需要使用者提供授权访问环境或导出资料。跨设备留言需单独运行审核服务。

## 隐私与贡献

书名、来信和审核通过的内容会公开。来源备注和草稿留在本地。发布前请复核文案、图片中的个人信息和使用许可，只上传生成的成品目录。请勿提交真实名单、登录凭证和后台导出文件。

欢迎提交改进。请使用虚构数据，并提供可复现的例子。提交前运行 `python -m pip install -r skills/living-yearbook/scripts/wall-requirements.txt`，再运行 `python -m unittest discover -s tests -v` 和 `node --check skills/living-yearbook/assets/site/app.js`。涉及交互时，请一并说明手机端的测试结果。

**Li Mohan** · [MIT License](LICENSE) · 外部素材的权利归原权利人所有。
