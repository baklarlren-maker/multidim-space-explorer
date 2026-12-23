# `raw/` 原生态只读归档层（Append-Only Evidence Vault）

> **定位声明**：本目录仅存放**未经改写的原始抓取证据与一手科学数据**，遵循「只增不改（Append-Only）」铁律。所有提炼观点与阅读文档均存放在 [`../wiki/`](../wiki/) 与 [`../daily/`](../daily/)，并通过 `source_raw` 字段溯源至本目录。

## 归档分区清单

| 子目录 | 来源类别 | 归档内容 | 更新方式 |
|---|---|---|---|
| `raw/github-api/` | GitHub REST API 实时响应 | `cache/repos/*.json`（287+ 仓原始响应）、`candidates.json`（候选发现池）、`fetch_meta.json`（核验时间戳与速率日志） | `scripts/fetch_github.py` / `discover.py` |
| `raw/astronomy/` | 欧洲航天局 ESA Gaia DR3 | `gaia_dr3_real_stars.csv`（太阳周边 ≤163 光年 3,500 颗真实恒星视差/坐标/色指数原始表） | `05_MVP实战工坊/MVP3.../build_galaxy_and_blackhole.py` |
| `raw/earth-obs/` | 微软 Planetary Computer STAC | `everest_fetch_meta.json`（珠穆朗玛峰 Copernicus 30m DEM 与 Sentinel-2 L2A 成像元数据） | `05_MVP实战工坊/MVP2.../build_everest_twin.py` |
| `raw/physics-refs/` | 权威物理实验观测出处 | `extra_dimensions_experimental_bounds.json`（Eöt-Wash 2020、GW170817 2018、LHC Run 2 PDG 真实实验下限核验记录） | 人工联网核验后追加归档 |
