# TRL v1.19.0：SDPO局部损失

来源ID：`pt26-trl119-sdpo-loss`

[打开原始来源](<https://raw.githubusercontent.com/huggingface/trl/39c749ed9ce139c594b4e8540fecd0b3cbcf19c9/trl/experimental/sdpo/loss_utils.py>) · [原始登记信息](source.json) · [保存记录](archive.json)

## 这份资料用在哪里

- [On-Policy蒸馏与自蒸馏](../../../wiki/topics/OnPolicy蒸馏与自蒸馏.md)
- [策略优化与GRPO](../../../wiki/topics/策略优化与GRPO.md)
- [后训练系统与实验设计](../../../wiki/topics/后训练系统与实验设计.md)
- [偏好学习与DPO](../../../wiki/topics/偏好学习与DPO.md)
- [预训练目标与数据](../../../wiki/topics/预训练目标与数据.md)
- [奖励建模与可验证反馈](../../../wiki/topics/奖励建模与可验证反馈.md)
- [监督微调与LoRA](../../../wiki/topics/监督微调与LoRA.md)

## 阅读与版本

- 实际登记的读取范围：完整阅读分布距离、top\-k尾桶、采样token停止梯度和重要性裁剪函数
- 原生版本：`39c749ed9ce139c594b4e8540fecd0b3cbcf19c9`
- 原登记指纹：`text-sha256:721f17dcff4a23c4bfe104847b84b8cf69f8ca895dcd66593fb0948ec68f868d`
- 定位：compute\_divergence; compute\_topk\_self\_distillation\_loss; compute\_sampled\_token\_self\_distillation\_loss

## 本地资料

已有来源快照的保存记录；取得时间见档案，新克隆需重新下载本地缓存。

原文缓存位于Git忽略的`sources/.local/`，具体相对路径与字节SHA-256见保存记录。缓存可能是论文正文、源码文件或网站入口，保存记录中的representation会说明范围；保存不表示全文已阅读或结论已复现。

第三方全文默认只在本地留存。原作许可未核实时不随本仓库公开分发；本库MIT许可证不改变原作权利。

[返回来源资料库](../../README.md)
