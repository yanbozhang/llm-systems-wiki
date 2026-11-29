# 网站开发

## 独立行业维度

`industries/directions.json`与`progress.json`管理行业方向和进展；正文位于`industries/<id>/README.md`。网页提供`/industries/`及方向详情，首页和侧栏与底层知识分区展示。方向关联基础主题，Reader提供反向行业入口；行业数量不计入`modules`、`topics`或`units`。

当前包括自动驾驶、具身智能和图片/视频生成。图标由`IndustryIcon.astro`集中映射，未知方向回退到通用图标；架构副标题、阶段标签与反馈语义可在清单中明确配置。RSI中文名称来自模块清单，首页卡片不另展示英文全称；英文界面翻译沿用展示元数据，ID及路由保持`rsi`。

`site-search-index.json`组合基础索引与显式`kind="industry"`的行业记录；`search-index.json`保留原基础索引，供原目录契约和微基准使用。客户端校验每种结果的ID与精确站内路由，基础目录只接受基础记录，损坏的组合索引可重试。

运行`python scripts/industry_check.py`和`python scripts/render_industry_map.py --check`检查行业合同及图示；CI另执行原有结构、来源与网站检查。全部数字来自清单，源代码不读取本地内部参考或缓存作为网站内容。

展示层直接读取仓库内的Markdown和knowledge清单，Astro生成静态页面，部署于GitHub Pages项目子路径。正文不在前端目录重复维护。

模块页先读取模块Markdown中“系统架构、系统说明”部分，再展示主题卡片和能力目标。主题页把原文首个二级标题之前的内容作为总览，并根据units生成真实知识点锚点；其余正文保持原始顺序。增加模块、主题或知识点后，导航和数字从清单生成，不在组件中维护第二套计数。

需要Node.js 22及以上版本。进入web目录，使用`npm ci`安装锁定依赖；`npm run dev`启动开发，`npm run check`检查类型，`npm run build`生成dist，`npm run preview`查看构建结果。构建使用页面并发1；大型机器上也不增加默认并发。

`npm test`检查搜索、路由、正文转换和客户端交互；构建完成后用`npm run test:built`检查生成页面与知识清单的对应关系。两类测试均以单进程执行，GitHub Pages工作流通过后才部署。

搜索覆盖标题、知识点、学习目标与正文，支持模块过滤；所有空白分隔词都需命中，NFKC和大小写归一。内部文章链接转为站点路由，其余文件链接回GitHub。数学、代码和图继续来自原始Markdown。

客户端先校验索引字段、唯一ID及站内路由，再预编译不可变快照；多次输入复用规范化全文。损坏索引与网络失败均清除失败缓存以允许重试；离线目录保留模块、收藏、NFKC及全部关键词筛选。`npm run benchmark:search`对真实内容运行1200次查询并比较结果一致性；它是排除网络与DOM的本地微基准，不代表整页速度。

PR运行可复用的check工作流，包含Python检查和测试、网站类型、单测、构建与产物测试。main上的Pages工作流调用同一检查，全部通过才部署，避免两套验收逻辑漂移。

收藏与主题保存在本机浏览器；存储不可用时不影响阅读。中英切换覆盖导航与操作界面，原有知识正文仍为中文。README.md和README.en.md提供完整的两种仓库介绍。

测试与交互验收依据见[实现契约](实现契约.md)及仓库贡献指南。自动部署只在检查通过后发布；固定更新时间不是网站功能或内容承诺。

## 图示展示

首页、学习路径页和模块页通过`GuideFeature.astro`展示已登记的专题指南，全站侧栏提供同一入口。指南绑定模块，主题与数量由`knowledge`自动派生；新增主题不需要另维护一组首页列表。当前后训练入口可直接进入OPD、奖励与实验设计等所有训练主题。

知识地图的紧凑预览也保留全部主题，而不是只显示每模块首项。更新内容后运行生成脚本、构建和产物测试，分别核验文件预览和网站导航；源码合入并完成Pages部署后才代表线上更新。

全部正文图示共用 `src/client/diagrams.ts` 控件；Mermaid 主题和长横向流程的纵向适配位于 `src/lib/diagram-theme.ts`。静态 SVG 与局部 Mermaid 都支持缩放、原始比例、适应宽度、全屏、原图下载和键盘操作。深色页面保留浅色图纸，不对图内语义色反色。

模块使用 `assets/architecture-*.svg` 固定布局，原 Markdown 的折叠 Mermaid 是唯一内容源，网站不重复渲染源码区。修改模块源图后在仓库根目录运行 `python scripts/render_diagrams.py --write`；地图运行 `python scripts/render_maps.py --write`。CI 检查导出是否同步，构建测试核对站点子路径与真实产物。详细规范与验证边界见 [绘图标准](../docs/GitHub仓库绘图标准指南.md) 和 [验收记录](../docs/绘图优化与验收记录.md)。
