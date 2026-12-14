# Mihomo 学术智能分流规则集｜开放资源代理加速，校园订阅直连

在 Mihomo 的 `rules` 中，将 [scholar-proxy.yaml](./scholar-proxy.yaml) 对应的代理规则**放在现有 Scholar 直连规则之前**，让 arXiv、Google Scholar、OpenReview 等入口优先走高速代理节点，同时保留其他学术站点的校园网访问路径。

## 适用场景

使用校园网访问订阅论文时，出版社可以通过出口 IP 识别机构授权。但 [MetaCubeX 海外学术列表](https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/category-scholar-!cn.list) 和 [blackmatrix7 Scholar](https://github.com/blackmatrix7/ios_rule_script/blob/master/rule/Clash/Scholar/Scholar.yaml) 也收录了 arXiv。如果将整份列表设为直连，切换代理节点就无法改善 arXiv 的下载速度。

将本规则集与上述任一学术直连列表搭配，同一次文献检索中的请求就能分别选择出口。

| 操作 | 目标主机 | 匹配结果 |
| --- | --- | --- |
| 在 Google Scholar 检索论文 | `scholar.google.com` | 优先走代理 |
| 下载 arXiv 论文 PDF | `arxiv.org` | 优先走代理 |
| 打开 IEEE Xplore 订阅论文 | `ieeexplore.ieee.org` | 命中后续 Scholar 直连规则，保留校园网出口 |

## 与现有 Scholar 规则集配合使用

在 Mihomo 的 [规则提供器](https://wiki.metacubex.one/config/rule-providers/) 中添加 `scholar_proxy`，将 `type` 设为 `http`、`behavior` 设为 `domain`、`format` 设为 `yaml`。打开 [scholar-proxy.yaml](./scholar-proxy.yaml)，复制 **Raw** 链接作为 `url`。

在已有的 `rules` 中插入下面的第一条规则。示例中的 `PROXY` 代表已有的代理策略组，`scholar` 代表已有的学术直连规则集。

```yaml
rules:
  - RULE-SET,scholar_proxy,PROXY
  - RULE-SET,scholar,DIRECT
```

[Mihomo 按从上到下的顺序匹配规则](https://wiki.metacubex.one/config/rules/)。如果使用多份 Scholar 列表，请把代理规则放在所有可能命中这些域名的学术直连、地区直连和兜底规则之前。未命中的请求继续按原配置处理。

规则提供器里的 `proxy` 只控制规则文件的下载和更新。实际访问速度取决于节点和网络线路，代理策略组选中 `DIRECT` 时仍会直连。

## 收录依据

收录标准是该入口的主要功能能否在没有校园网 IP 或机构登录的情况下使用。部分文件仍可能需要个人账号、作者授权或机构订阅。

| 资源类型 | 收录原因 | 代表入口 |
| --- | --- | --- |
| 预印本与开放期刊 | 读者可直接获取公开论文全文 | [arXiv](https://arxiv.org/)、[bioRxiv 和 medRxiv](https://openrxiv.org/)、[PLOS](https://plos.org/accessibility/)、[JMLR](https://jmlr.org/) |
| 会议论文与评审 | 会议论文集或经会议方公开的稿件可在校外阅读 | [USENIX](https://www.usenix.org/about/)、[ACL Anthology](https://aclanthology.org/faq/)、[OpenReview](https://docs.openreview.net/how-to-guides/workflow/how-to-make-submissions-available-before-the-submission-deadline) |
| 研究数据、报告与机构库 | 公开记录中的报告、论文或数据文件可直接获取，封存及受限文件除外 | [Zenodo](https://help.zenodo.org/docs/deposit/about-records/)、[世界银行](https://www.worldbank.org/ext/en/access-to-information/find-information)、[联合国](https://www.un.org/en/our-work/documents) |
| 学术检索与标识符 | 文献发现、元数据查询和标识符解析通常无需机构认证，全文权限由目标站点决定 | [Google Scholar](https://scholar.google.com/intl/en-US/scholar/help.html)、[PubMed](https://pubmed.ncbi.nlm.nih.gov/about/)、[Crossref](https://www.crossref.org/documentation/retrieve-metadata/)、[DataCite](https://support.datacite.org/docs/rest-api) |
| 旧链接与迁移入口 | 已发表的参考文献仍可能指向旧站。新站有独立域名时一并收录 | ACL、ISCA、[OECD](https://www.oecd.org/en/about/news/press-releases/2024/07/oecd-data-publications-and-analysis-become-freely-accessible.html) |

## 域名边界

- 独立学术平台按域名后缀匹配。例如 `+.arxiv.org` 覆盖主域及其子域。
- 高校、政府和综合出版平台只收录相关服务的主机。例如 `pmc.ncbi.nlm.nih.gov` 对应 [PMC 免费全文库](https://pmc.ncbi.nlm.nih.gov/about/faq/)，不扩大到整个 `nih.gov`。
- 同一主机同时提供开放和订阅内容时，域名规则无法按文章路径区分权限。例如 [BMC 文章已迁至 Springer Nature Link](https://support.springernature.com/en/support/solutions/articles/6000231776-platforms)，收录旧域名不会将共用的 `link.springer.com` 纳入匹配。

本文件采用 [Mihomo 域名规则集格式](https://wiki.metacubex.one/config/rule-providers/content/)（`behavior: domain`、`format: yaml`），仅定义匹配范围。跳转后的请求按目标主机重新匹配。
