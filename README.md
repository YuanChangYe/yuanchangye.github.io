# Yuanchang Ye · 叶原畅

[学术主页](https://yuanchangye.github.io/) · [英文简历](https://yuanchangye.github.io/assets/Yuanchang-Ye-CV.pdf) · [全部 BibTeX](https://yuanchangye.github.io/assets/publications.bib) · [构建和部署记录](https://github.com/YuanChangYe/yuanchangye.github.io/actions/workflows/pages.yml)

## 内容更新

在 GitHub 打开相应文件，用铅笔按钮编辑并提交。合并到 `main` 后，Actions 会重新生成网站、简历和引用文件。也可以先提 Pull Request 查看测试结果。只有通过测试的主分支版本才会发布。

| 内容 | 修改位置 |
| --- | --- |
| 联系方式、自我介绍、研究方向、教育和简历项目 | [profile.json](content/profile.json) |
| 论文、作者顺序、共同贡献、摘要、链接与引用 | [papers.json](content/papers.json) |
| 首页动态 | [news.json](content/news.json) |
| 奖项与团队荣誉 | [honors.json](content/honors.json) |
| 首页交互和样式 | [main.js](static/main.js) 和 [style.css](static/style.css) |
| 原创论文示意图 | [overviews.py](src/overviews.py)、[risk_art.py](src/risk_art.py)、[set_art.py](src/set_art.py) |

### 新增一篇论文

1. 在 `papers.json` 开头复制一条同类记录，保持列表按展示顺序排列。为其设置唯一的 `id` 和 BibTeX 引用键 `key`。发布后保留 `id`，以维持原有链接。
2. `ax` 填 arXiv 编号，`date` 使用 YYYY-MM。作者用英文逗号加空格分隔。`equal` 是从第一位起共同贡献的人数，没有则省略。用空格分隔 `topics`，对应 `profile.json` 中的研究方向 ID。
3. `en` 和 `zh` 是双语研究问题，`cv_label` 是简历中的引用短句。新论文未配图时自动使用通用稿件插图。
4. 预印本不填 `venue`。正式发表后更新同一条记录，补充 `venue`、正式链接 `url`、`pdf`、`doi` 和 `bibtex`。已录用但还未见刊的工作可标 `accepted: true`，保留可验证的引用来源。
5. 在 `news.json` 新增动态时，`paper` 应与论文的 `id` 相同，方括号内的文字将链接到论文条目。普通动态可以省略 `paper`。

简介支持 `**加粗**`、`[链接文字](school)`、`[链接文字](advisor)` 和 `[链接文字](email)`。更新学籍时同步检查 `profile.json` 的英文简历摘要、日期和主页描述。仓库是公开的，仅提交适合公开的资料。

## 本地构建

使用 Python 3.12、Node.js 22 和 Google Chrome。浏览器安装在非默认位置时，把可执行文件路径设为环境变量 `CHROME_PATH`。

```sh
npm ci --ignore-scripts
npm run check
npm run preview
```

打开 [本地预览](http://127.0.0.1:8090/)。修改后再次运行 `npm run check` 并刷新网页。也可直接打开生成的 `dist/index.html`。

- `npm run build` 生成 HTML、BibTeX 和 A4 PDF。
- `npm test` 用 Chromium 检查生成的网站，覆盖双语切换、五种屏幕宽度、筛选、示意图、BibTeX 和 PDF 链接。
- [发布工作流](.github/workflows/pages.yml) 仅部署 `dist/`。构建产物无需提交。若新版失败，可在 Actions 查看具体步骤，修复对应文件后重新提交。

图片和研究内容归各自权利人所有。本地字体的授权文本位于 [assets/fonts](assets/fonts)。
