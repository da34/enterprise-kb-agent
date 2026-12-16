# 语料画像（2026-12-16 实测，切分前先看）

对 `dify-docs-zh-corpus.zip` 全量统计，不是估算：

- **规模**：319 个 `.mdx`，总计 1,506,536 字；单篇中位 2,841 字，p90 约 10,303 字。
- **长尾警告**：最长一篇 `self-host/deploy/configuration/environments.mdx` 有 128,217 字
  （环境变量配置表），是第二名（37,375 字）的 3.4 倍。按固定 chunk 切它会产出几百个
  高度相似的表格 chunk，检索时容易霸占 top-k。周末命中表如果某条查询被它刷屏，
  先怀疑这个，而不是 Embedding。处理选项：单独限流/去重、按表格行结构化切分、
  或先排除出首版语料并在 README 注明——做哪个都行，关键是讲得出为什么。
- **frontmatter**：319 篇全有 YAML 头（`title` / `sidebarTitle` / `description`）。
  `title + description` 是现成的 chunk metadata，入库时带上，引用溯源直接用。
- **MDX 噪声**：组件标签很多——`Frame` 875 次、`Info` 373、`Step`/`ParamField` 各 294、
  `Tab` 246、`Tip` 218、`Accordion` 205、`Note` 175 等。清洗时剥标签、留内文；
  `ParamField` 的属性（参数名/类型）本身是信息，别整段删。
- **其他结构**：代码围栏 1,668 处、表格行 3,144 行、图片 873 处、链接 3,096 处。
  图片 alt 之外无文本可检索；链接保留锚文本即可，URL 对召回是噪声。
- **目录分布**：`self-host` 124、`cloud` 110、`develop-plugin` 39、`learn` 16、
  `cli` 15、`api-reference` 13、根目录 2。权限分级按这个切：
  运维看 self-host，开发看 api-reference，全员看 learn/cloud。

## 切分时的验收自检

1. chunk 数与字数对得上（总量约 150 万字，chunk 500/overlap 50 时粗估 3,000+ 块）。
2. 每个 chunk 带 metadata：相对路径、title、所属目录（权限集合）。
3. 抽 3 个 chunk 人工看：没有残留组件标签、代码块没被切成无意义碎片。
4. environments.mdx 的 chunk 占比单独报一个数，心里有数再跑命中表。
