# 学术资源域名规则集

[scholar-proxy.yaml](./scholar-proxy.yaml) 收录可在校外检索、阅读或下载学术资料的常用域名。筛选依据是该入口的主要功能能否在没有校园网 IP 或机构登录的情况下使用。部分文件仍可能需要个人账号、作者授权或机构订阅。

## 收录依据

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
