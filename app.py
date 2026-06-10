from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from utils.blockchain import LocalBlockchain
from utils.carbon_calc import (
    build_carbon_record,
    prepare_energy_data,
    rebuild_record_hash,
    validate_energy_data,
)


APP_DIR = Path(__file__).parent
DATA_DIR = APP_DIR / "data"
SAMPLE_DATA_PATH = DATA_DIR / "sample_energy_data.csv"
CHAIN_PATH = DATA_DIR / "blockchain.json"


st.set_page_config(
    page_title="LynxCore Energy & Data Mining Demo",
    page_icon="LC",
    layout="wide",
)


def inject_style() -> None:
    st.markdown(
        """
        <style>
        :root {
            --lynx-purple: #2d1659;
            --lynx-purple-soft: #4b2a84;
            --lynx-purple-deep: #1d0f3d;
            --lynx-pink: #d94f8c;
            --lynx-green: #21a37a;
            --lynx-lilac: #ece7f7;
            --lynx-gray: #f5f6f8;
            --lynx-text: #1f2430;
        }
        html, body, [class*="css"] {
            font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", "Microsoft YaHei", sans-serif;
        }
        .stApp {
            background:
                linear-gradient(180deg, rgba(45, 22, 89, 0.08) 0%, rgba(246, 244, 251, 0.8) 34%, #ffffff 100%);
            color: var(--lynx-text);
        }
        .main .block-container {
            max-width: 1240px;
            padding-top: 28px;
            padding-bottom: 60px;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #2d1659 0%, #1d0f3d 100%);
        }
        [data-testid="stSidebar"] * {
            color: #ffffff;
        }
        [data-testid="stSidebar"] input {
            background: rgba(255, 255, 255, 0.12);
            border-color: rgba(255, 255, 255, 0.28);
        }
        .hero {
            position: relative;
            overflow: hidden;
            background:
                radial-gradient(circle at 80% 18%, rgba(255, 255, 255, 0.16), transparent 24%),
                linear-gradient(135deg, #2d1659 0%, #432377 58%, #1d0f3d 100%);
            color: white;
            padding: 34px 38px;
            border-radius: 8px;
            margin-bottom: 18px;
            box-shadow: 0 18px 44px rgba(45, 22, 89, 0.24);
            min-height: 230px;
            display: grid;
            grid-template-columns: minmax(0, 1.35fr) minmax(280px, 0.65fr);
            gap: 28px;
            align-items: center;
        }
        .hero-kicker {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            background: rgba(255, 255, 255, 0.12);
            color: #f4edff;
            border: 1px solid rgba(255, 255, 255, 0.18);
            border-radius: 999px;
            padding: 6px 12px;
            font-size: 13px;
            font-weight: 650;
            margin-bottom: 14px;
        }
        .hero h1 {
            margin: 0 0 12px 0;
            font-size: 42px;
            line-height: 1.12;
            letter-spacing: 0;
        }
        .hero p {
            margin: 0;
            color: #e8ddff;
            font-size: 16px;
            line-height: 1.7;
            max-width: 760px;
        }
        .hero-panel {
            background: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.18);
            border-radius: 8px;
            padding: 18px;
            backdrop-filter: blur(8px);
        }
        .hero-panel-title {
            color: #f7f2ff;
            font-size: 13px;
            font-weight: 700;
            margin-bottom: 12px;
        }
        .hero-panel-row {
            display: flex;
            justify-content: space-between;
            gap: 12px;
            border-top: 1px solid rgba(255, 255, 255, 0.14);
            padding: 10px 0;
            color: #efe7ff;
            font-size: 13px;
        }
        .hero-panel-row b {
            color: #ffffff;
        }
        .flow-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 12px;
            margin: 14px 0 22px 0;
        }
        .flow-card {
            background: rgba(255, 255, 255, 0.82);
            border: 1px solid #e5dff1;
            border-radius: 8px;
            padding: 16px;
            box-shadow: 0 10px 26px rgba(45, 22, 89, 0.07);
        }
        .flow-step {
            color: #4b2a84;
            font-size: 12px;
            font-weight: 800;
            margin-bottom: 8px;
        }
        .flow-card b {
            display: block;
            color: #1f2430;
            margin-bottom: 6px;
        }
        .flow-card span {
            color: #626778;
            font-size: 13px;
            line-height: 1.55;
        }
        .business-note {
            background: #ffffff;
            border: 1px solid #e6e0f1;
            border-left: 5px solid #4b2a84;
            border-radius: 8px;
            padding: 16px 18px;
            margin: 12px 0 20px 0;
            box-shadow: 0 10px 26px rgba(45, 22, 89, 0.08);
            line-height: 1.75;
        }
        .section-card {
            background: rgba(255, 255, 255, 0.9);
            border: 1px solid #e6e0f1;
            border-radius: 8px;
            padding: 18px 20px;
            margin: 16px 0;
            box-shadow: 0 10px 28px rgba(45, 22, 89, 0.07);
        }
        .section-title {
            color: #2d1659;
            font-weight: 800;
            font-size: 18px;
            margin-bottom: 6px;
        }
        .section-subtitle {
            color: #687083;
            font-size: 13px;
            margin-bottom: 10px;
        }
        .metric-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 14px;
            margin: 16px 0 18px 0;
        }
        .metric-card {
            position: relative;
            background: linear-gradient(180deg, #ffffff 0%, #fbfaff 100%);
            border: 1px solid #e3ddef;
            border-radius: 8px;
            padding: 18px 18px 16px 18px;
            box-shadow: 0 12px 30px rgba(45, 22, 89, 0.09);
            min-height: 118px;
            overflow: hidden;
        }
        .metric-card:before {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 4px;
            background: linear-gradient(90deg, #4b2a84, #d94f8c);
        }
        .metric-label {
            color: #626778;
            font-size: 13px;
            font-weight: 700;
            margin-bottom: 12px;
        }
        .metric-value {
            color: #2d1659;
            font-size: 26px;
            font-weight: 850;
            line-height: 1.1;
        }
        .metric-unit {
            color: #697083;
            font-size: 12px;
            margin-top: 8px;
        }
        .metric-positive {
            color: #21a37a;
        }
        .benefit-table {
            width: 100%;
            border-collapse: collapse;
            background: #ffffff;
            border: 1px solid #e3ddef;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 10px 26px rgba(45, 22, 89, 0.07);
            margin-top: 14px;
        }
        .benefit-table th {
            background: #ece7f7;
            color: #2d1659;
            text-align: left;
            padding: 13px 14px;
            font-size: 13px;
        }
        .benefit-table td {
            border-top: 1px solid #eeeaf7;
            padding: 14px;
            color: #3b4050;
            line-height: 1.65;
            vertical-align: top;
        }
        .benefit-table b {
            color: #2d1659;
        }
        .process-flow {
            background: linear-gradient(180deg, #ffffff 0%, #fbfaff 100%);
            border: 1px solid #e3ddef;
            border-radius: 8px;
            padding: 18px;
            margin-top: 14px;
            color: #2d1659;
            font-weight: 750;
            line-height: 2.2;
            text-align: center;
            box-shadow: 0 10px 26px rgba(45, 22, 89, 0.07);
        }
        .compliance-box {
            background: #ffffff;
            border: 1px solid #e6e0f1;
            border-left: 5px solid #d94f8c;
            border-radius: 8px;
            padding: 18px 20px;
            margin: 18px 0;
            box-shadow: 0 10px 26px rgba(45, 22, 89, 0.08);
            line-height: 1.75;
        }
        .compliance-box b {
            color: #2d1659;
        }
        .result-box {
            background: linear-gradient(180deg, #ffffff 0%, #fbfaff 100%);
            border: 1px solid #dcd4eb;
            border-radius: 8px;
            padding: 22px;
            box-shadow: 0 12px 30px rgba(45, 22, 89, 0.1);
            word-break: break-word;
        }
        .result-box b {
            color: #2d1659;
            font-size: 18px;
        }
        .certificate {
            background:
                linear-gradient(180deg, #ffffff 0%, #fbfaff 100%);
            border: 2px solid #4b2a84;
            border-radius: 8px;
            padding: 34px;
            color: #1f2430;
            box-shadow: 0 16px 42px rgba(45, 22, 89, 0.14);
        }
        .certificate h2 {
            color: #2d1659;
            margin-top: 0;
            font-size: 28px;
            letter-spacing: 0;
        }
        .certificate p {
            color: #666b7a;
            margin-bottom: 22px;
        }
        .certificate-badge {
            display: inline-block;
            background: #ece7f7;
            color: #4b2a84;
            border-radius: 999px;
            padding: 6px 12px;
            font-size: 12px;
            font-weight: 800;
            margin-bottom: 12px;
        }
        .cert-row {
            display: flex;
            justify-content: space-between;
            gap: 18px;
            border-bottom: 1px solid #eeeaf7;
            padding: 10px 0;
        }
        .cert-label {
            color: #5b6070;
            min-width: 150px;
        }
        .cert-value {
            font-weight: 650;
            text-align: right;
            word-break: break-word;
        }
        .rwa-box {
            background:
                linear-gradient(135deg, #2d1659 0%, #4b2a84 100%);
            color: #ffffff;
            border: 1px solid #ddd7ec;
            border-radius: 8px;
            padding: 22px;
            box-shadow: 0 14px 34px rgba(45, 22, 89, 0.16);
        }
        .rwa-box .small-hash {
            color: #ffffff;
            font-size: 17px;
            font-weight: 800;
        }
        .rwa-box p {
            color: #eee6ff;
            line-height: 1.7;
            margin-bottom: 0;
        }
        .rwa-label {
            color: #d9c8ff;
            font-size: 12px;
            font-weight: 800;
            margin-bottom: 8px;
        }
        .small-hash {
            font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
            font-size: 13px;
        }
        .stButton > button, .stDownloadButton > button {
            border-radius: 8px;
            font-weight: 750;
            border: 1px solid #4b2a84;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(90deg, #4b2a84 0%, #d94f8c 100%);
            border: 0;
            box-shadow: 0 10px 24px rgba(75, 42, 132, 0.28);
        }
        div[data-testid="stTabs"] button {
            font-weight: 750;
        }
        div[data-testid="stAlert"] {
            border-radius: 8px;
        }
        @media (max-width: 900px) {
            .hero {
                grid-template-columns: 1fr;
                padding: 28px 24px;
            }
            .hero h1 {
                font-size: 32px;
            }
            .flow-grid, .metric-grid {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def load_input_data(uploaded_file) -> pd.DataFrame:
    if uploaded_file is not None:
        return pd.read_csv(uploaded_file)
    return pd.read_csv(SAMPLE_DATA_PATH)


def format_number(value: float, unit: str = "") -> str:
    return f"{value:,.2f}{unit}"


def render_metric_cards(record: dict) -> None:
    metrics = [
        ("基准能耗", record["total_baseline_kwh"], "kWh", ""),
        ("实际能耗", record["total_actual_kwh"], "kWh", ""),
        ("节能量", record["total_energy_saved_kwh"], "kWh", "metric-positive"),
        ("减碳量", record["total_carbon_reduction_kg"], "kgCO2", "metric-positive"),
    ]
    cards = "\n".join(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value {extra_class}">{value:,.2f}</div>
            <div class="metric-unit">{unit}</div>
        </div>
        """
        for label, value, unit, extra_class in metrics
    )
    st.markdown(f"<div class='metric-grid'>{cards}</div>", unsafe_allow_html=True)


def render_custom_metric_cards(metrics: list[tuple[str, str, str, str]]) -> None:
    cards = "\n".join(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value {extra_class}">{value}</div>
            <div class="metric-unit">{unit}</div>
        </div>
        """
        for label, value, unit, extra_class in metrics
    )
    st.markdown(f"<div class='metric-grid'>{cards}</div>", unsafe_allow_html=True)


def certificate_html(block: dict) -> str:
    record = block["record"]
    rows = [
        ("项目名称", record["project_name"]),
        ("设备编号", record["device_id"]),
        ("设备类型", record["device_type"]),
        ("统计周期", f"{record['period_start']} 至 {record['period_end']}"),
        ("总节能量", f"{record['total_energy_saved_kwh']:,.2f} kWh"),
        ("总减碳量", f"{record['total_carbon_reduction_kg']:,.2f} kgCO2"),
        ("排放因子", f"{record['emission_factor']} kgCO2/kWh"),
        ("Data Hash", record["data_hash"]),
        ("Block Hash", block["block_hash"]),
        ("Previous Hash", block["previous_hash"]),
        ("创建时间", record["timestamp_created"]),
    ]
    row_html = "\n".join(
        f"<div class='cert-row'><div class='cert-label'>{label}</div><div class='cert-value'>{value}</div></div>"
        for label, value in rows
    )
    return f"""
    <!doctype html>
    <html lang="zh-CN">
    <head>
      <meta charset="utf-8">
      <title>LynxCore Carbon Data Proof Certificate</title>
      <style>
        body {{
          margin: 0;
          padding: 42px;
          background: #f6f4fb;
          color: #1f2430;
          font-family: Arial, "Microsoft YaHei", sans-serif;
        }}
        .certificate {{
          max-width: 960px;
          margin: 0 auto;
          background: white;
          border: 3px solid #4b2a84;
          border-radius: 8px;
          padding: 38px;
          box-shadow: 0 12px 32px rgba(45, 22, 89, 0.14);
        }}
        h1 {{
          color: #2d1659;
          margin: 0 0 8px 0;
          letter-spacing: 0;
        }}
        .subtitle {{
          color: #5b6070;
          margin-bottom: 28px;
        }}
        .cert-row {{
          display: flex;
          justify-content: space-between;
          gap: 20px;
          border-bottom: 1px solid #eeeaf7;
          padding: 13px 0;
        }}
        .cert-label {{
          color: #5b6070;
          min-width: 150px;
        }}
        .cert-value {{
          font-weight: 700;
          text-align: right;
          word-break: break-word;
        }}
        .footer {{
          margin-top: 28px;
          color: #5b6070;
          font-size: 13px;
        }}
      </style>
    </head>
    <body>
      <main class="certificate">
        <h1>LynxCore Carbon Data Proof Certificate</h1>
        <div class="subtitle">工业能碳数据本地模拟存证证书</div>
        {row_html}
        <div class="footer">
          本证书仅用于 LynxCore Carbon Notary Demo，展示能源数据、减碳计算结果与本地模拟链式存证关系，不代表真实链上交易或真实碳信用签发。
        </div>
      </main>
    </body>
    </html>
    """


def render_certificate(block: dict) -> None:
    record = block["record"]
    st.markdown(
        f"""
        <div class="certificate">
            <div class="certificate-badge">VERIFIABLE CARBON DATA PROOF</div>
            <h2>LynxCore Carbon Data Proof Certificate</h2>
            <p>工业能碳数据本地模拟存证证书</p>
            <div class="cert-row"><div class="cert-label">项目名称</div><div class="cert-value">{record["project_name"]}</div></div>
            <div class="cert-row"><div class="cert-label">设备编号</div><div class="cert-value">{record["device_id"]}</div></div>
            <div class="cert-row"><div class="cert-label">统计周期</div><div class="cert-value">{record["period_start"]} 至 {record["period_end"]}</div></div>
            <div class="cert-row"><div class="cert-label">总节能量</div><div class="cert-value">{record["total_energy_saved_kwh"]:,.2f} kWh</div></div>
            <div class="cert-row"><div class="cert-label">总减碳量</div><div class="cert-value">{record["total_carbon_reduction_kg"]:,.2f} kgCO2</div></div>
            <div class="cert-row"><div class="cert-label">Data Hash</div><div class="cert-value small-hash">{record["data_hash"]}</div></div>
            <div class="cert-row"><div class="cert-label">Block Hash</div><div class="cert-value small-hash">{block["block_hash"]}</div></div>
            <div class="cert-row"><div class="cert-label">创建时间</div><div class="cert-value">{record["timestamp_created"]}</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_block_result(block: dict) -> None:
    record = block["record"]
    st.markdown(
        f"""
        <div class="result-box">
            <b>存证已写入本地模拟链</b><br><br>
            Record ID: <span class="small-hash">{record["record_id"]}</span><br>
            Data Hash: <span class="small-hash">{record["data_hash"]}</span><br>
            Block Hash: <span class="small-hash">{block["block_hash"]}</span><br>
            Previous Hash: <span class="small-hash">{block["previous_hash"]}</span><br>
            Timestamp: <span class="small-hash">{block["timestamp"]}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    inject_style()
    DATA_DIR.mkdir(exist_ok=True)
    blockchain = LocalBlockchain(CHAIN_PATH)

    st.sidebar.title("LynxCore 参数")
    st.sidebar.markdown("NOVA 能碳智能体")
    project_name = st.sidebar.text_input("项目名称", "NOVA 洁净室能碳优化项目")
    emission_factor = st.sidebar.number_input(
        "电力排放因子 kgCO2/kWh",
        min_value=0.0,
        value=0.5703,
        step=0.01,
        format="%.4f",
    )
    st.sidebar.caption("本 Demo 使用本地 JSON 模拟链式存证，不连接真实区块链。")
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 挖矿模拟参数")
    energy_point_rate = st.sidebar.number_input(
        "Energy Point Rate",
        min_value=0.0,
        value=10.0,
        step=1.0,
        help="每节省 1 kWh 生成的节能积分，默认 10。",
    )
    carbon_price_usd_per_ton = st.sidebar.number_input(
        "Carbon Price USD / ton",
        min_value=0.0,
        value=8.0,
        step=1.0,
        help="模拟碳收益单价，不代表真实碳信用价格。",
    )
    customer_share_ratio_pct = st.sidebar.number_input(
        "Customer Share Ratio %",
        min_value=0.0,
        value=60.0,
        step=5.0,
    )
    platform_share_ratio_pct = st.sidebar.number_input(
        "Platform Share Ratio %",
        min_value=0.0,
        value=40.0,
        step=5.0,
    )
    data_quality_score = st.sidebar.slider(
        "Data Quality Score",
        min_value=0.0,
        max_value=1.0,
        value=0.95,
        step=0.01,
    )
    data_point_rate = st.sidebar.number_input(
        "Data Point Rate",
        min_value=0.0,
        value=5.0,
        step=1.0,
    )
    data_point_value_usd = st.sidebar.number_input(
        "Data Point Value USD",
        min_value=0.0,
        value=0.01,
        step=0.01,
        format="%.4f",
    )
    st.sidebar.caption("以上为本地 Demo 模拟参数，收益比例不强制等于 100%。")

    st.markdown(
        """
        <div class="hero">
            <div>
                <div class="hero-kicker">LynxCore 凌芯智能 · 工业碳数据存证</div>
                <h1>LynxCore Energy & Data Mining Demo</h1>
                <p>
                    B端节能挖矿与工业数据资产化演示系统。企业客户部署 NOVA 设备后，
                    持续产生真实节能量、减碳量和工业运行数据，系统将贡献计量、存证、验证，
                    并模拟节能积分、数据积分与未来 RWA-ready 权益分配逻辑。
                </p>
            </div>
            <div class="hero-panel">
                <div class="hero-panel-title">Demo 展示重点</div>
                <div class="hero-panel-row"><span>数据来源</span><b>设备能耗 / 环境 / 工艺</b></div>
                <div class="hero-panel-row"><span>可信计算</span><b>节能量 + 碳减排量</b></div>
                <div class="hero-panel-row"><span>存证机制</span><b>SHA-256 + 模拟区块链</b></div>
                <div class="hero-panel-row"><span>资产延展</span><b>节能积分 + 数据积分</b></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="flow-grid">
            <div class="flow-card">
                <div class="flow-step">01 DATA</div>
                <b>采集设备运行数据</b>
                <span>接入通用动力设备能耗、状态、环境和工艺数据。</span>
            </div>
            <div class="flow-card">
                <div class="flow-step">02 AI CALC</div>
                <b>计算节能与减碳</b>
                <span>基于基准能耗和实际能耗生成可审计的减碳结果。</span>
            </div>
            <div class="flow-card">
                <div class="flow-step">03 NOTARY</div>
                <b>生成可信存证</b>
                <span>通过数据哈希和链式区块结构固定关键业务结果。</span>
            </div>
            <div class="flow-card">
                <div class="flow-step">04 RWA</div>
                <b>连接权益场景</b>
                <span>模拟节能挖矿、数据挖矿和海外 RWA-ready 数据凭证。</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="business-note">
        C端有“消费挖矿”，用户通过消费行为获得积分或权益；LynxCore 在 B 端工业场景演示的是
        “节能挖矿 / 数据挖矿”：企业客户通过真实节能行为和高质量工业数据贡献获得可计量的数字化权益。
        本系统仍用 SHA-256 与本地模拟区块链展示“可追溯、可验证、难篡改”的碳数据存证流程。
        </div>
        """,
        unsafe_allow_html=True,
    )

    notary_tab, verify_tab, certificate_tab, ledger_tab = st.tabs(
        ["数据存证", "验证存证", "存证证书 / RWA", "本地链账本"]
    )

    with notary_tab:
        uploaded_file = st.file_uploader("上传 CSV 文件", type=["csv"])
        use_sample = uploaded_file is None
        if use_sample:
            st.info("当前使用内置模拟数据。上传 CSV 后会自动切换为上传数据。")

        raw_df = load_input_data(uploaded_file)
        missing_columns = validate_energy_data(raw_df)
        if missing_columns:
            st.error(f"CSV 缺少字段：{', '.join(missing_columns)}")
            st.stop()

        df = prepare_energy_data(raw_df, emission_factor)
        if df.empty:
            st.error("没有可用于计算的有效数据，请检查时间戳和数值字段。")
            st.stop()

        record_preview = build_carbon_record(df, project_name, emission_factor)
        total_energy_saved_kwh = record_preview["total_energy_saved_kwh"]
        total_carbon_reduction_kg = record_preview["total_carbon_reduction_kg"]
        customer_share_ratio = customer_share_ratio_pct / 100
        platform_share_ratio = platform_share_ratio_pct / 100
        carbon_reduction_ton = total_carbon_reduction_kg / 1000
        energy_points = total_energy_saved_kwh * energy_point_rate
        gross_carbon_value_usd = carbon_reduction_ton * carbon_price_usd_per_ton
        customer_carbon_reward_usd = gross_carbon_value_usd * customer_share_ratio
        platform_carbon_revenue_usd = gross_carbon_value_usd * platform_share_ratio
        data_rows = len(df)
        data_fields = len(raw_df.columns)
        data_points = data_rows * data_fields * data_quality_score * data_point_rate
        data_asset_value_usd = data_points * data_point_value_usd
        total_customer_benefit_usd = customer_carbon_reward_usd + data_asset_value_usd
        total_platform_value_usd = platform_carbon_revenue_usd + data_asset_value_usd * 0.2

        render_metric_cards(record_preview)

        chart_df = df.set_index("timestamp")[["baseline_kwh", "actual_kwh"]]
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">能耗对比曲线</div>
                <div class="section-subtitle">展示基准能耗与优化后实际能耗的小时级变化。</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.line_chart(chart_df)

        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">能碳明细数据</div>
                <div class="section-subtitle">系统自动补充节能量与减碳量，用于后续存证。</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.dataframe(df, use_container_width=True)

        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">B端节能挖矿 Energy Mining</div>
                <div class="section-subtitle">
                    “节能挖矿”不是传统意义上的算力挖矿，而是企业客户通过真实节能行为获得可计量的数字化权益。
                    客户节能越多、减碳越多，获得的模拟权益越高，从而形成客户与平台的长期利益共同体。
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_custom_metric_cards(
            [
                ("节能积分 Energy Points", format_number(energy_points), "points", "metric-positive"),
                ("模拟碳收益 Gross Carbon Value", format_number(gross_carbon_value_usd, " USD"), "carbon value", "metric-positive"),
                ("客户可获得权益 Customer Reward", format_number(customer_carbon_reward_usd, " USD"), f"{customer_share_ratio_pct:.0f}% share", "metric-positive"),
                ("平台服务收益 Platform Revenue", format_number(platform_carbon_revenue_usd, " USD"), f"{platform_share_ratio_pct:.0f}% share", ""),
            ]
        )

        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">工业数据挖矿 Data Mining</div>
                <div class="section-subtitle">
                    工业数据挖矿指的是，客户部署设备后持续贡献真实、连续、高质量的工业运行数据。
                    这些数据可用于模型训练、能效优化、碳核算和绿色金融风控。系统将数据贡献转化为可计量的数据积分，
                    用于模拟未来工业数据资产化和收益分配机制。
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_custom_metric_cards(
            [
                ("数据记录数 Data Records", f"{data_rows:,}", f"{data_fields} fields", ""),
                ("数据质量分 Data Quality Score", f"{data_quality_score:.2f}", "sidebar adjustable", "metric-positive"),
                ("数据积分 Data Points", format_number(data_points), "points", "metric-positive"),
                ("模拟数据资产价值 Data Asset Value", format_number(data_asset_value_usd, " USD"), f"{data_point_value_usd:.4f} USD / point", "metric-positive"),
            ]
        )

        st.markdown(
            f"""
            <div class="section-card">
                <div class="section-title">客户利益共同体 Customer Co-benefit Model</div>
                <div class="section-subtitle">
                    将节能积分、模拟碳收益和数据贡献价值放在同一张业务账上，展示客户为什么愿意长期使用 NOVA。
                    客户综合模拟权益：{total_customer_benefit_usd:,.2f} USD；平台综合模拟价值：{total_platform_value_usd:,.2f} USD。
                </div>
                <table class="benefit-table">
                    <thead>
                        <tr><th>角色</th><th>获得价值</th><th>说明</th></tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><b>客户企业</b></td>
                            <td>节能降本<br>模拟碳收益权益<br>模拟数据贡献权益<br>可验证的低碳凭证</td>
                            <td>通过 NOVA 持续降低能耗，并把节能、减碳和数据贡献转化为可计量的权益。</td>
                        </tr>
                        <tr>
                            <td><b>LynxCore 平台</b></td>
                            <td>硬件收入<br>SaaS 订阅<br>碳数据服务<br>数据模型服务<br>海外 RWA-ready 场景拓展</td>
                            <td>围绕设备、软件、数据服务和资产化准备能力建立长期服务收入。</td>
                        </tr>
                        <tr>
                            <td><b>金融/碳资产合作方</b></td>
                            <td>可验证底层数据<br>风险更低的碳资产基础<br>可追溯 MRV 数据</td>
                            <td>基于存证后的设备级数据开展审计、核证、风控和海外合规探索。</td>
                        </tr>
                    </tbody>
                </table>
                <div class="process-flow">
                    NOVA 硬件铺设<br>
                    ↓<br>
                    节能量 / 减碳量 / 工业数据产生<br>
                    ↓<br>
                    数据哈希存证<br>
                    ↓<br>
                    节能积分 + 数据积分<br>
                    ↓<br>
                    模拟收益分配<br>
                    ↓<br>
                    海外 RWA-ready 碳资产 / 数据资产凭证
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="compliance-box">
                <b>海外合规探索 Overseas Compliance Sandbox</b><br>
                本 Demo 中的积分、RWA 编号、碳收益和数据资产价值均为模拟演示，不代表真实发行的代币、证券、
                碳信用或金融产品。涉及 tokenization、RWA、碳资产交易等场景，应在海外合规框架下与持牌机构、
                碳资产开发方、核证机构和法律顾问合作推进。<br><br>
                国内场景建议表述为：碳数据存证、节能量核算、工业数据资产管理、绿色金融数据底座。
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">待写入 Carbon Record</div>
                <div class="section-subtitle">该记录是本次存证的核心业务摘要，data_hash 由关键字段生成。</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.json(record_preview)

        if st.button("写入存证", type="primary"):
            block = blockchain.add_block(record_preview)
            st.session_state["latest_block"] = block
            st.success("存证完成：该条碳数据凭证已写入本地模拟区块链。")
            render_block_result(block)

    with verify_tab:
        st.subheader("验证存证")
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">可信性验证</div>
                <div class="section-subtitle">重新计算业务数据哈希，并检查每个区块是否仍然连接到前一区块。</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        record_ids = blockchain.record_options()
        if not record_ids:
            st.info("还没有可验证的存证记录，请先在“数据存证”页面写入一条记录。")
        else:
            selected_record_id = st.selectbox("选择 Record ID", record_ids)
            selected_block = blockchain.find_block_by_record_id(selected_record_id)
            if selected_block and st.button("验证所选存证", type="primary"):
                saved_record = selected_block["record"]
                recalculated_hash = rebuild_record_hash(saved_record)
                chain_ok, chain_message = blockchain.validate_chain()

                st.write(f"链式结构检查：{chain_message}")
                if recalculated_hash == saved_record["data_hash"] and chain_ok:
                    st.success("验证通过：数据未被篡改。")
                else:
                    st.error("验证失败：数据可能被篡改。")

                st.markdown("**链上 Data Hash**")
                st.code(saved_record["data_hash"])
                st.markdown("**重新计算 Data Hash**")
                st.code(recalculated_hash)

    with certificate_tab:
        st.subheader("存证证书")
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">面向审计和资产化的凭证展示</div>
                <div class="section-subtitle">把链上存证结果转化成更适合汇报、审计留档和 RWA 场景沟通的证书页面。</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        record_ids = blockchain.record_options()
        latest_block = st.session_state.get("latest_block")
        default_index = 0
        if latest_block:
            latest_record_id = latest_block["record"]["record_id"]
            if latest_record_id in record_ids:
                default_index = record_ids.index(latest_record_id)

        if not record_ids:
            st.info("写入存证后，可在这里生成证书和 RWA 展示编号。")
        else:
            selected_record_id = st.selectbox("选择证书记录", record_ids, index=default_index)
            block = blockchain.find_block_by_record_id(selected_record_id)
            if block:
                render_certificate(block)
                html = certificate_html(block)
                st.download_button(
                    "下载 HTML 证书",
                    data=html,
                    file_name=f"{selected_record_id}-certificate.html",
                    mime="text/html",
                )

                rwa_id = f"RWA-CARBON-{datetime.now().strftime('%Y%m%d')}-{selected_record_id[-4:]}"
                st.markdown("### RWA 展示")
                st.markdown(
                    f"""
                    <div class="rwa-box">
                        <div class="rwa-label">DEMO ASSET ID</div>
                        <span class="small-hash">{rwa_id}</span>
                        <p>
                            该资产编号仅用于 Demo，代表基于真实设备节能数据生成的可验证碳数据凭证，
                            不代表真实发行的金融产品或碳信用。
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with ledger_tab:
        st.subheader("本地模拟区块链账本")
        chain = blockchain.load_chain()
        chain_ok, chain_message = blockchain.validate_chain()
        if chain_ok:
            st.success(chain_message)
        else:
            st.error(chain_message)

        ledger_rows = []
        for block in chain:
            record = block.get("record", {})
            ledger_rows.append(
                {
                    "index": block["index"],
                    "record_id": record.get("record_id"),
                    "project_name": record.get("project_name"),
                    "timestamp": block["timestamp"],
                    "data_hash": record.get("data_hash", ""),
                    "previous_hash": block["previous_hash"],
                    "block_hash": block["block_hash"],
                }
            )
        st.dataframe(pd.DataFrame(ledger_rows), use_container_width=True)
        st.caption(f"账本文件位置：{CHAIN_PATH}")


if __name__ == "__main__":
    main()
