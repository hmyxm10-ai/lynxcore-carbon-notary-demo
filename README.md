# LynxCore Energy & Data Mining Demo

这是一个本地可运行的 Streamlit Demo，用于演示 LynxCore 凌芯智能 NOVA 能碳智能体如何把工业设备能源数据转化为可验证的碳数据凭证，并进一步升级为 B 端节能挖矿与工业数据资产化演示系统。

C 端有“消费挖矿”，用户通过消费行为获得积分或权益；本 Demo 演示 B 端工业场景的“节能挖矿 / 数据挖矿”：企业客户部署 NOVA 设备后，持续产生真实节能量、减碳量和工业运行数据，系统对这些贡献进行计量、存证、验证，并生成节能积分、数据积分和模拟收益权益。

本项目不连接真实以太坊，不需要钱包，不写 Solidity，也不会产生真实链上交易。它使用 Python、Streamlit、pandas、SHA-256 和本地 JSON 文件模拟区块链存证流程。

## 项目结构

```text
lynxcore-carbon-notary-demo/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   ├── sample_energy_data.csv
│   └── blockchain.json   # 首次运行时自动生成
└── utils/
    ├── hash_utils.py
    ├── blockchain.py
    └── carbon_calc.py
```

## 安装

进入项目目录：

```bash
cd lynxcore-carbon-notary-demo
```

建议创建虚拟环境：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

安装依赖：

```bash
pip install -r requirements.txt
```

## 运行

```bash
streamlit run app.py
```

浏览器打开 Streamlit 显示的本地地址，通常是：

```text
http://localhost:8501
```

## Demo 演示流程

1. 打开首页，展示 `LynxCore Energy & Data Mining Demo`。
2. 在左侧边栏设置项目名称、电力排放因子和挖矿模拟参数，默认排放因子为 `0.5703 kgCO2/kWh`。
3. 在“数据存证”页使用内置模拟数据，或上传自己的 CSV 文件。
4. 系统自动计算节能量和减碳量，并展示关键指标、能耗曲线、数据表格和待写入的 Carbon Record。
5. 页面基于同一批数据计算 B 端节能积分、模拟碳收益、工业数据积分和模拟数据资产价值。
6. 查看“客户利益共同体”模块，理解客户、平台、金融/碳资产合作方之间的价值分配逻辑。
7. 点击“写入存证”，系统会把 Carbon Record 写入本地模拟区块链。
8. 进入“验证存证”页，选择已有 Record ID，点击验证，检查数据哈希和链式结构是否一致。
9. 进入“存证证书 / RWA”页，查看证书样式页面，下载 HTML 证书，并查看模拟 RWA 资产编号。
10. 进入“本地链账本”页，查看所有区块、前一区块哈希和当前区块哈希。

## CSV 字段要求

上传文件需要包含以下字段：

```text
timestamp
device_id
device_type
baseline_kwh
actual_kwh
temperature
humidity
pressure_diff
```

系统会自动计算：

```text
energy_saved_kwh = baseline_kwh - actual_kwh
carbon_reduction_kg = energy_saved_kwh * emission_factor
```

## B 端节能挖矿与数据挖矿

侧边栏可调整以下本地模拟参数：

- `energy_point_rate`，默认 `10`
- `carbon_price_usd_per_ton`，默认 `8`
- `customer_share_ratio`，默认 `60%`
- `platform_share_ratio`，默认 `40%`
- `data_quality_score`，默认 `0.95`
- `data_point_rate`，默认 `5`
- `data_point_value_usd`，默认 `0.01`

节能挖矿计算：

```text
energy_points = total_energy_saved_kwh * energy_point_rate
carbon_reduction_ton = total_carbon_reduction_kg / 1000
gross_carbon_value_usd = carbon_reduction_ton * carbon_price_usd_per_ton
customer_carbon_reward_usd = gross_carbon_value_usd * customer_share_ratio
platform_carbon_revenue_usd = gross_carbon_value_usd * platform_share_ratio
```

工业数据挖矿计算：

```text
data_points = data_rows * data_fields * data_quality_score * data_point_rate
data_asset_value_usd = data_points * data_point_value_usd
```

客户利益共同体计算：

```text
total_customer_benefit_usd = customer_carbon_reward_usd + data_asset_value_usd
total_platform_value_usd = platform_carbon_revenue_usd + data_asset_value_usd * 0.2
```

## 每个按钮是什么意思

### 写入存证

把当前计算得到的 Carbon Record 写入本地模拟区块链。新区块会包含：

- index
- timestamp
- record
- previous_hash
- block_hash

其中 `data_hash` 来自 Carbon Record 核心业务数据的 SHA-256 哈希，`block_hash` 来自区块内容和前一区块哈希的 SHA-256 哈希。

### 验证所选存证

选择一个已写入的 Record ID 后，系统会重新计算该记录的 `data_hash`，并检查区块之间的 `previous_hash` 和 `block_hash` 是否连续。如果一致，则显示“验证通过：数据未被篡改”；否则显示“验证失败：数据可能被篡改”。

### 下载 HTML 证书

把所选存证记录生成一个 HTML 格式的证书文件。证书展示项目名称、设备编号、统计周期、总节能量、总减碳量、data_hash、block_hash 和创建时间。

## 本地模拟说明

`data/blockchain.json` 是本地模拟账本文件。首次运行时，如果该文件不存在，系统会自动创建 genesis block。

这个 Demo 只用于商业逻辑演示：

- 不是真实区块链
- 不是真实以太坊交易
- 不涉及钱包
- 不发行真实金融产品
- 不签发真实碳信用
- 不代表真实发行的代币、证券、碳信用或金融产品

RWA 模块中的资产编号、积分、碳收益和数据资产价值均仅用于演示。涉及 tokenization、RWA、碳资产交易等场景，应在海外合规框架下与持牌机构、碳资产开发方、核证机构和法律顾问合作推进。国内场景建议表述为碳数据存证、节能量核算、工业数据资产管理、绿色金融数据底座。
