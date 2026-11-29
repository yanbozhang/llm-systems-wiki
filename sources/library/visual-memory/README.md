# Diffusers：显存与设备卸载的工程权衡

来源ID：`visual-memory`

[打开原始来源](<https://raw.githubusercontent.com/huggingface/diffusers/423ab90580b2847998591669b8326f47b6d14d8b/docs/source/en/optimization/memory.md>) · [原始登记信息](source.json) · [保存记录](archive.json)

## 这份资料用在哪里

尚未直接绑定基础主题；行业引用与基础知识引用分开记录。

## 行业方向中的使用

- [图片/视频生成](../../../industries/image-video-generation/README.md)

这些是行业资料引用，不改变底层知识模块分类，也不代表相关系统已被本库独立复现。

## 阅读与版本

- 实际登记的读取范围：VAE切片/分块、CPU/模型/分组卸载、精度与注意力的条件及代价；未测GPU
- 原生版本：`423ab90580b2847998591669b8326f47b6d14d8b`
- 原登记指纹：`text-sha256:e24b527168be6546deb85d1df9a0a9e3db9c35bd28a3fa9e3eefc8a66bcc0a62`
- 定位：VAE slicing and tiling; Offloading; Layerwise casting

## 本地资料

已有来源快照的保存记录；取得时间见档案，新克隆需重新下载本地缓存。

原文缓存位于Git忽略的`sources/.local/`，具体相对路径与字节SHA-256见保存记录。缓存可能是论文正文、源码文件或网站入口，保存记录中的representation会说明范围；保存不表示全文已阅读或结论已复现。

第三方全文默认只在本地留存。原作许可未核实时不随本仓库公开分发；本库MIT许可证不改变原作权利。

[返回来源资料库](../../README.md)
