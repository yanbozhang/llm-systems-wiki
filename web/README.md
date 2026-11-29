# 网站开发

网站是LLM Systems Wiki的静态阅读层，使用Astro与TypeScript，从仓库Markdown和结构化清单直接生成页面。系统定位见[系统介绍](../docs/大模型持续学习知识库.md)，视觉和交互规范见[设计说明](DESIGN.md)。

## 内容与路由

| 内容 | 权威源 | 网站入口 |
|---|---|---|
| 系统介绍 | `docs/大模型持续学习知识库.md` | `/guides/overview/` |
| 仓库导览与学习指南 | `docs/`及`src/lib/content.ts`中的指南登记 | `/guides/<id>/` |
| 底层模块 | `knowledge/modules.json`与模块Markdown | `/modules/<id>/` |
| 主题与知识点 | `knowledge/topics.json`、`units.json`与主题Markdown | `/library/`、`/read/<id>/` |
| 行业方向与进展 | `industries/directions.json`、`progress.json`与行业Markdown | `/industries/`、`/industries/<id>/` |
| 学习路径 | `wiki/paths/`与路径登记 | `/paths/` |
| 模块研究进展 | `knowledge/frontiers.json`与研究Markdown | `/research/` |
| 来源资料卡 | `sources/manifest/`与`sources/library/` | `/sources/` |

底层知识与行业方向分别导航和计数。行业通过`topic_ids`引用基础主题，Reader提供反向行业入口；方向不加入`modules`、`topics`或`units`。首页和全站导航从同一指南登记引用系统介绍，不在组件复制正文。

模块页先显示系统架构与说明，再显示主题和能力目标。主题页先显示总览与知识点锚点，再按原文顺序展开。后训练等专题通过`GuideFeature.astro`复用入口，主题与数量从清单派生。RSI中文标题为“递归自我改进（RSI）”，首页卡片不另展示英文全称。

## 本地开发与验证

需要Node.js 22及以上版本。以下命令在`web/`目录执行：

```bash
npm ci
npm run dev
npm run check
npm test
npm run build
npm run test:built
npm run preview
```

`dev`用于开发，`preview`用于查看构建产物；`check`检查类型，`test`检查搜索、路由、正文转换和客户端行为，`test:built`核对真实生成页面。构建与测试保持单进程，不提交`dist/`或`node_modules/`。

仓库根目录的结构检查与贡献要求见[贡献指南](../CONTRIBUTING.md)。行业检查使用`python scripts/industry_check.py`和`python scripts/render_industry_map.py --check`。网站不读取本地内部参考或原文缓存作为公开内容。

## 正文与资源转换

Markdown保存公式、代码和图；内部文章链接转换为站点路由，其他仓库文件链接回GitHub。站点部署在GitHub Pages项目子路径，所有站内地址通过统一的`sitePath`处理。

静态SVG位于`assets/`第一层，由构建配置映射为公开资源。模块图从Markdown中的Mermaid源生成固定布局SVG，网站不重复渲染折叠源码区。内容清单与正文是权威源，展示文件不能反向成为知识定义。

## 搜索与阅读交互

搜索覆盖基础主题标题、知识点、学习目标、正文以及行业记录。`search-index.json`用于基础目录；`site-search-index.json`组合基础记录与显式`kind="industry"`的方向记录。客户端检查ID、字段与站内路由，不能把行业结果误归为基础主题。

搜索采用NFKC和大小写归一，所有空白分隔词都需命中；索引预编译后复用，失败缓存清除后可重试。离线目录支持模块、收藏和关键词筛选。`npm run benchmark:search`执行不含网络与DOM的查询微基准，不代表整页速度。

收藏与主题保存在本机浏览器；存储不可用不影响阅读。中英切换覆盖导航与操作，知识正文以中文为主。行业图标由`IndustryIcon.astro`统一管理，未知方向使用通用图标。

## 图示展示

正文图示共用`src/client/diagrams.ts`控件；Mermaid主题与长横图的展示适配位于`src/lib/diagram-theme.ts`。SVG与Mermaid支持缩放、原始比例、适应宽度、全屏、下载和键盘操作；深色页面保留浅色图纸。

在仓库根目录运行`python scripts/render_diagrams.py --write`生成模块图与图示索引，运行`python scripts/render_maps.py --write`生成知识和能力地图。行业图使用独立生成脚本。各脚本的`--check`检查权威源与导出同步；实际可读性仍需浏览器验收。

知识地图预览保留全部主题，能力预览只显示每模块首项目标并明确说明。窄屏滚动限制在图内，不缩小整个页面。详细要求见[绘图标准](../docs/GitHub仓库绘图标准指南.md)。

## 发布与验收边界

PR运行可复用检查工作流；main上的Pages工作流调用相同检查，通过后才部署。检查涵盖Python结构与测试、网站类型、单测、构建和产物测试。合入代码与完成线上部署是不同状态，不承诺固定发布时间。

自动检查不能替代桌面、手机、浅深主题和真实交互验收。行为边界见[实现契约](实现契约.md)。变更日志与专项验收记录服务于维护追溯，网站介绍以正式知识结构为主。
