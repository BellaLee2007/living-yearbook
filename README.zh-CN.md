[![Living Yearbook · 同一年，每个人都能翻出自己的故事](docs/front-zh.jpg)](https://raw.githubusercontent.com/BellaLee2007/living-yearbook/main/docs/living-yearbook-examples.zip)

# Living Yearbook · 流光年鉴

**[下载四本互动年鉴 ↗](https://raw.githubusercontent.com/BellaLee2007/living-yearbook/main/docs/living-yearbook-examples.zip)**　·　[English](README.md)　·　[安装 Skill](#安装-skill)　·　[紫荆书院线上案例](https://zijing-yearbook-2026-pages.pages.dev/)　·　[MIT](LICENSE)

还记得今年参加过哪些活动吗？你可能忘了日期，却记得最后一班渡船上，那架占了一整排座位的三脚架。

**Living Yearbook** 把推文、照片、活动表做成可以翻阅的中英双语网站。读者标记「我在场」，收藏自己喜欢的瞬间，最后拿到一张属于自己的年度海报。

由 **Li Mohan** 在制作清华大学紫荆书院 2026 数字年鉴的过程中开发，适用于学校、社团、团队和社区。内含 Agent Skill、可编辑的网站和本地制作工具。

## 四本书，四种开场

[![左上提灯观星社，右上日光标本，左下唱片背面，右下最后一圈。四本均为实际网页截图。](docs/editions-zh.jpg)](https://raw.githubusercontent.com/BellaLee2007/living-yearbook/main/docs/living-yearbook-examples.zip)

**解压后打开 `index.html`，任选一本。** 无需登录或安装软件。四个社团和其中的故事、数字都是虚构示例，插画和双语正文随 Skill 提供。

| 试读 | 可以先试这一下 | 可编辑的原稿 |
|---|---|---|
| 提灯观星社 | 展开来信，再切换成英文，在档案馆搜「指南针」 | [lantern](skills/living-yearbook/assets/sample/book.json) |
| 日光标本 | 翻一张蓝晒，选正午前的蕨叶，看看自己是不是「采光人」 | [herbarium](skills/living-yearbook/assets/examples/herbarium/book.json) |
| 唱片背面 | 换一张唱片，读一读两声敲门怎么成了电台的开场 | [radio](skills/living-yearbook/assets/examples/radio/book.json) |
| 最后一圈 | 点「下一棒」，再看看 86 圈接力里掉了几次棒 | [relay](skills/living-yearbook/assets/examples/relay/book.json) |

## 从一封信到一张海报

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/recap-zh.jpg">
  <img alt="网页截图串联演示，展开来信、翻看年度数字、按月读故事、标记、看相册、搜索、生成旅程和海报" src="docs/journey-zh.gif" width="100%">
</picture>

**读到一半，不用离开这一页。** 时间轴只显示有故事的月份。滑到本月最后一张，再向左滑一次就能进下个月。点开卡片，在浮窗里读完、标记、关闭，原来那一排照片还在眼前。也可以用键盘和翻月按钮。

**中英文可以混着搜。** 档案馆同时查两种语言的标题、正文和日期。切换语言会保留你的标记。手机上可以少看动效，也可以直接从导航跳到个人旅程。

### 同一场活动，为什么会拿到不同的结果？

![标记两次在场、一次收藏之后，观星社的个人旅程给出「观星人」和对应故事](docs/recap-zh.jpg)

全校都去过的学生节，可以给它较低的权重。更能区分你们的，也许是你选了渡船，而朋友选了山顶天文台。

- 「我在场」「喜欢」「收藏」「年度挚爱」分别计分。挚爱只能有一个，可以换，也可以取消。
- 可设置 **2 至 48 种人格**。有结果会列出依据，并列时邀请你再选一次，没标记就不硬猜。可用 1,000 组模拟选择检查结果分布。
- 标记默认保存在当前浏览器，清空前会确认。公开留言的撤回凭证单独保存。换域名或清理浏览器数据可能丢失本机记录。

![四本示例实际导出的 3:4 与 9:16 个人海报，含插画、活动、日期与个人结果](docs/posters-zh.jpg)

海报可导出 **3:4 和 9:16 PNG**。挚爱放在第一位，最多列七篇，统计覆盖全部标记。直接双击网页时生成文字版。想带上插画，在解压目录运行 `python -m http.server 8000 --bind 127.0.0.1`，再打开[本地书架](http://127.0.0.1:8000/)。

## 给下一届编辑留点余地

| 版本 | 这版能帮你做什么 |
|---|---|
| [v0.1 · 双语建站](skills/living-yearbook/references/data.md) | 检查活动日期、双语字段和授权状态，提示低清、重复和近似照片，重新编码 WebP，打包公开成品。 |
| [v0.2 · 表格导入](skills/living-yearbook/references/intake.md) | 读取中英文表头的 Excel 和 CSV。把预告和回顾放在一起核对，候选行默认待审，按场次计数的数字可以关联活动编号。 |
| [v0.3 · 视觉与章节](skills/living-yearbook/references/design.md) | 从 8 套视觉预设起步，当前共 11 套。来信、年度数字、主题相册、双语档案馆和个人旅程均可选配。 |
| [v0.4 · 个人旅程](skills/living-yearbook/references/community.md) | 调整人格权重，模拟分布，导出海报。为获授权的吉祥物生成十种动作及各人格的绘图提示词与预览页。 |
| [v0.5 · 浏览器验收](skills/living-yearbook/references/qa.md) | 从 320 到 1920 像素，六档宽度、中英双语，检查键盘、溢出、标记持久化、清空和海报尺寸，留存截图。 |
| [v0.6 · 一起编辑和留言](skills/living-yearbook/references/community.md#optional-moderated-notes--v06) | 按部门[拆分与合并审核表](skills/living-yearbook/references/intake.md#team-handoff--v06)，冲突时暂停。可选的文字留言墙支持昵称或匿名、同意后投稿、先审后发、举报、隐藏、删除和作者撤回。 |
| [v0.7 · 发布与交接](skills/living-yearbook/references/maintenance.md) | 四本可编辑样例。比较发布快照、检查改动、恢复旧版、预演 Cloudflare Pages 或 Netlify 发布。新年度只带走编号、主题和基础章节设置。 |

## 安装 Skill

准备好 Node.js，执行以下命令并选择 Codex 等支持 Agent Skills 的客户端。

```sh
npx skills add BellaLee2007/living-yearbook --skill living-yearbook
```

也可以将整个 [living-yearbook 文件夹](skills/living-yearbook)复制到 `~/.codex/skills/`。开启新会话，试着这样说。

> 用 $living-yearbook 把这一年的推送、照片和部门活动表做成双语年鉴。先合并预告与回顾，把日期不确定的列出来。参考《日光标本》做一版，再用《最后一圈》的风格做一版。先给我本地预览。

> 用 $living-yearbook 只更新十二月新增的内容。核对参访次数，检查哪些主题相册和年度数字会变，保留已有链接和收藏。发布前给我看差异。

<details>
<summary><b>不用 Agent，直接用 Python 跑一遍</b></summary>

使用 Python 3.10+，建议在虚拟环境中执行。

```sh
git clone https://github.com/BellaLee2007/living-yearbook.git
cd living-yearbook
python -m pip install -r skills/living-yearbook/scripts/requirements.txt
python skills/living-yearbook/scripts/gallery.py --out preview
python -m http.server 8000 --bind 127.0.0.1 --directory preview
```

打开[本地书架](http://127.0.0.1:8000/)。按 Ctrl+C 停止。想单独修改一本，可继续运行

```sh
python skills/living-yearbook/scripts/yearbook.py init my-book --example herbarium
python skills/living-yearbook/scripts/yearbook.py check my-book
python skills/living-yearbook/scripts/yearbook.py build my-book --out preview-mine
python skills/living-yearbook/scripts/yearbook.py package my-book --out release.zip
```

从零开始时去掉 `--example herbarium`，在私有目录里填好 `book.json` 和 `media/`。更新可先运行 `update` 预览同编号记录的整条替换，确认后再加 `--apply`。每次构建请用新目录。

</details>

## 上线前要知道的事

- 默认生成静态网站。跨设备文字留言需另启 [Flask、Waitress 和 SQLite 服务](skills/living-yearbook/references/community.md)，设置审核权限。示例里没有虚构的点赞或投稿。
- [紫荆书院年鉴](https://zijing-yearbook-2026-pages.pages.dev/)是独立定制项目。真实名单、人物照片、学校品牌、吉祥物和后台配置均未随 Skill 发布。读取秀米和微信公众号需[授权访问或导出资料](skills/living-yearbook/references/collection.md)，没有内置爬虫。
- 发布前核对照片、文案、使用许可和撤回请求。只上传成品。快照不含私有源资料或留言数据库，两者需独立备份。浏览器模拟无法代替微信真机测试。

案例以 [Living Yearbook](skills/living-yearbook/SKILL.md) 构建，艺术指导与交互检查参考了 [Anthropic Frontend Design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) 和 [Vercel Web Design Guidelines](https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines)。运行示例无需安装这两个 Skill。

**Li Mohan** · [MIT](LICENSE) · [自动测试](https://github.com/BellaLee2007/living-yearbook/actions) · 欢迎用虚构素材提交改进。
