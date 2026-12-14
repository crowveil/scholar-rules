# Scholar Rules — 多平台学术智能分流规则集

[![自动构建](https://github.com/crowveil/scholar-rules/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/crowveil/scholar-rules/actions/workflows/build.yml)

**开放学术资源代理加速，校园订阅资源保留直连**

适用于 Mihomo（Clash Meta）、Stash、sing-box、Surge、Surfboard 和支持远程规则集的旧版 Clash Premium。

将本规则集指向代理策略，**放在现有 Scholar 直连规则之前**。这样，arXiv、Google Scholar、OpenReview 等入口优先走代理，其他请求继续按原配置分流。需要通过校园网 IP 获取授权的站点，仍需由现有直连规则覆盖。

## 格式与下载

表中的文件名均为可直接用于配置的 Raw 链接。六个文件来自同一份域名清单，按客户端选用其中一种即可。

| 规则文件 | 适用客户端 | 配置方式 |
| --- | --- | --- |
| [scholar-proxy.yaml](https://raw.githubusercontent.com/crowveil/scholar-rules/main/scholar-proxy.yaml) | Mihomo、Stash、Clash Premium | 域名列表，`behavior: domain`、`format: yaml` |
| [scholar-proxy.mrs](https://raw.githubusercontent.com/crowveil/scholar-rules/main/scholar-proxy.mrs) | 支持 MRS 的 Mihomo、Stash | 二进制域名列表，`behavior: domain`、`format: mrs` |
| [scholar-proxy.json](https://raw.githubusercontent.com/crowveil/scholar-rules/main/scholar-proxy.json) | sing-box 1.10 及以上 | 可读规则集，`"format": "source"` |
| [scholar-proxy.srs](https://raw.githubusercontent.com/crowveil/scholar-rules/main/scholar-proxy.srs) | sing-box 1.10 及以上 | 二进制规则集 v2，`"format": "binary"` |
| [scholar-proxy.list](https://raw.githubusercontent.com/crowveil/scholar-rules/main/scholar-proxy.list) | Surge、Surfboard | `RULE-SET`，每行一条 `DOMAIN` 或 `DOMAIN-SUFFIX` 规则 |
| [scholar-proxy.txt](https://raw.githubusercontent.com/crowveil/scholar-rules/main/scholar-proxy.txt) | Surge、Surfboard | `DOMAIN-SET`，每行一个主机名，前导点表示后缀匹配 |

## 适用场景

使用校园网访问订阅论文时，出版社可以通过出口 IP 识别机构授权。[MetaCubeX 海外学术列表](https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/category-scholar-!cn.list) 和 [blackmatrix7 Scholar](https://github.com/blackmatrix7/ios_rule_script/blob/master/rule/Clash/Scholar/Scholar.yaml) 也收录了 arXiv。如果将整份列表设为直连，切换代理节点就无法改善 arXiv 的下载速度。

下面以校园网环境为例。假设代理组已选中可用节点，后续学术直连规则覆盖 IEEE Xplore。

| 操作 | 目标主机 | 匹配结果 |
| --- | --- | --- |
| 在 Google Scholar 检索论文 | `scholar.google.com` | 优先走代理 |
| 下载 arXiv 论文 PDF | `arxiv.org` | 优先走代理 |
| 打开 IEEE Xplore 订阅论文 | `ieeexplore.ieee.org` | 命中后续 Scholar 直连规则，保留校园网出口 |

## 接入示例

以下片段需要合并到现有配置。保留已有的节点、直连规则和兜底规则，将 `PROXY` 换成实际的代理策略组或出站标签。代理组如果选中 `DIRECT`，请求仍会直连。速度取决于节点和网络线路。

### Mihomo（Clash Meta）

将 `scholar_proxy` 加到 [`rule-providers`](https://wiki.metacubex.one/config/rule-providers/)，再将对应的 `RULE-SET` 加到 `rules`。[Mihomo 从上到下匹配规则](https://wiki.metacubex.one/config/rules/)，这条规则应排在所有可能先命中的学术直连、地区直连和兜底规则之前。

```yaml
rule-providers:
  scholar_proxy:
    type: http
    behavior: domain
    format: mrs
    url: https://raw.githubusercontent.com/crowveil/scholar-rules/main/scholar-proxy.mrs
    path: ./ruleset/scholar-proxy.mrs
    interval: 86400

rules:
  - RULE-SET,scholar_proxy,PROXY
  # 下方保留原有的学术直连和其他分流规则
```

如需通过代理更新文件，可在 `scholar_proxy` 下添加 `proxy: PROXY`。这个字段只控制规则文件的下载和更新。

### Stash

在 [Stash 规则集](https://stash.wiki/rules/rule-set) 中使用域名 YAML。支持 MRS 的版本也可以把 `format` 改成 `mrs`，同时将 URL 的后缀改为 `.mrs`。

```yaml
rule-providers:
  scholar_proxy:
    behavior: domain
    format: yaml
    url: https://raw.githubusercontent.com/crowveil/scholar-rules/main/scholar-proxy.yaml
    interval: 86400

rules:
  - RULE-SET,scholar_proxy,PROXY
```

### sing-box

在 [`route.rule_set`](https://sing-box.sagernet.org/configuration/rule-set/) 中声明远程规则集，将匹配项插到 `route.rules` 中原有学术直连规则之前。示例采用 sing-box 1.11 及以上的路由写法，`PROXY` 必须对应已定义的出站标签。

```json
{
  "route": {
    "rule_set": [
      {
        "type": "remote",
        "tag": "scholar_proxy",
        "format": "binary",
        "url": "https://raw.githubusercontent.com/crowveil/scholar-rules/main/scholar-proxy.srs",
        "update_interval": "24h"
      }
    ],
    "rules": [
      {
        "rule_set": ["scholar_proxy"],
        "action": "route",
        "outbound": "PROXY"
      }
    ]
  }
}
```

如需查看和调试源规则，将 `format` 改为 `source`，URL 换成表中的 JSON 地址。[SRS v2](https://sing-box.sagernet.org/configuration/rule-set/source-format/) 从 sing-box 1.10 起可用，1.10 使用上述片段时请移除 `action` 字段。1.14 及以上建议为远程规则集指定已配置的 `http_client`，或使用现有的 `route.default_http_client`。

### Surge 与 Surfboard

两款客户端可共用以下写法。从下面两条规则中任选一条，插入现有 `[Rule]` 段，并放在学术直连规则之前。

使用 [Surge RULE-SET](https://manual.nssurge.com/rules/ruleset.html) 或 [Surfboard RULE-SET](https://getsurfboard.com/docs/profile-format/rule/ruleset/) 时，引用 `.list` 文件。

```ini
RULE-SET,https://raw.githubusercontent.com/crowveil/scholar-rules/main/scholar-proxy.list,PROXY,update-interval=86400
```

使用 [Surge DOMAIN-SET](https://manual.nssurge.com/rules/domain.html) 或 [Surfboard DOMAIN-SET](https://getsurfboard.com/docs/profile-format/rule/domainset/) 时，引用 `.txt` 文件。

```ini
DOMAIN-SET,https://raw.githubusercontent.com/crowveil/scholar-rules/main/scholar-proxy.txt,PROXY,update-interval=86400
```

示例设置每天更新一次。Surfboard 后台更新的规则在下次启动 VPN 时生效。

### 旧版 Clash Premium

支持 [Rule Providers](https://clash.wiki/premium/rule-providers.html) 的旧版 Clash Premium 可使用 YAML。原版开源 Clash 没有这项功能，需要将规则逐条写入 `rules`。

```yaml
rule-providers:
  scholar_proxy:
    type: http
    behavior: domain
    url: https://raw.githubusercontent.com/crowveil/scholar-rules/main/scholar-proxy.yaml
    path: ./ruleset/scholar-proxy.yaml
    interval: 86400

rules:
  - RULE-SET,scholar_proxy,PROXY
```

## 验证分流

确认客户端已成功加载规则集并选中可用代理节点。重新打开一篇 arXiv 论文的 PDF，在连接记录中检查 `arxiv.org` 的匹配规则和实际出口。再打开一个由原有学术直连规则覆盖的订阅站点，确认其出口仍为 `DIRECT`。页面跳转后，新的请求会按目标主机重新匹配。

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

## 维护与自动构建

仅在 [scholar-proxy.yaml](./scholar-proxy.yaml) 中维护域名，遵循 [Mihomo 域名规则集格式](https://wiki.metacubex.one/config/rule-providers/content/)。新增条目时，优先选择精确主机名。确认整个域名及其子域都适用后，再使用 `+.` 前缀。

[自动构建工作流](./.github/workflows/build.yml) 使用 [转换脚本](./scripts/convert.py) 和相应的编译工具，从同一份 YAML 生成 MRS、JSON、SRS、LIST 和 TXT。构建时会校验并去重，使用 Mihomo 和 sing-box 反编译二进制文件，逐项比对精确主机和域名后缀。全部通过后，机器人会将有变化的派生文件一并提交到 `main` 分支。请勿手动修改生成文件。

修改源文件后可在 [GitHub Actions](https://github.com/crowveil/scholar-rules/actions/workflows/build.yml) 查看构建结果。原版开源 Clash 的内嵌规则需要另行更新。
