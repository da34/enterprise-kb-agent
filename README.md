# enterprise-kb-agent

企业知识库 Agent：面向内部员工的产品文档问答系统。带引用溯源、按角色的权限过滤、
答不上来时拒答，并用评测集持续度量检索命中率与拒答率。

> 状态：2026-12-16 开仓，W6 阶段（语料落盘 → 切分/Embedding → Milvus 检索 → 命中表）。
> 本仓库是 16 周转行计划的旗舰项目，目标是已上线标准，不是课程 Demo。

## 为什么做这个

企业里 RAG 的典型落地形态就是内部知识库问答：有内部用户、有权限边界、
文档会增量更新、答错有代价、需要评测和成本控制。这个项目按这个形态做，
每一层都对应真实约束，而不是只跑通一条检索管道。

## 语料

模拟「公司内部产品知识库」，语料取自开源项目官方中文文档：

- 来源：[langgenius/dify-docs](https://github.com/langgenius/dify-docs) 的 `zh/` 目录，
  许可 CC-BY-4.0，在此注明出处。
- 规模（2026-12-16 实测）：319 个 `.mdx` 文件，约 150 万字，单篇中位 2,841 字。
  目录分布：`self-host` 124、`cloud` 110、`develop-plugin` 39、`learn` 16、
  `cli` 15、`api-reference` 13，根目录 2。
- 语料不提交进本仓库。运行 `python scripts/fetch_corpus.py` 拉取到 `data/zh/`，
  保留目录结构（路径即元数据：引用溯源和权限分级都靠它）。`data/` 已在 `.gitignore` 中。
- 增量更新 = 重跑拉取脚本 + diff 变化文件，只对变更文档重新切分入库。

权限分级的初步切法（按目录）：`self-host/` 面向运维，`api-reference/` 面向开发，
`learn/`、`cloud/` 面向全员。检索时按角色过滤可见集合。

## 架构（规划）

```
文档拉取/增量 diff → 清洗（去 MDX 组件噪声）→ 切分 → Embedding → Milvus
                                                                    ↓
用户提问 → 权限过滤 → 混合检索 → rerank → 生成（带引用）→ 拒答判断
                                                                    ↓
                                              评测集：命中率 / 拒答率 / 成本
```

## 路线

- [x] 2026-12-16 建仓 + 语料落盘
- [ ] 切分 + Embedding + Milvus 入库检索（查询返回 top-k）
- [ ] 10 条查询命中表 + 召回分析
- [ ] 引用溯源、权限过滤、拒答
- [ ] 评测集与 tracing、token 成本统计
- [ ] 部署上线（公开 URL）

## 怎么跑

```bash
python scripts/fetch_corpus.py   # 拉取语料到 data/zh/
# 切分与检索入口随 W6 进度补齐
```
