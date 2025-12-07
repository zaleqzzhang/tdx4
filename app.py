"""
Quant Backtest Web Application
A web interface for the quantitative strategy backtesting framework
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from quant_backtest.data.data_fetcher import DataFetcher
from quant_backtest.data.data_processor import DataProcessor
from quant_backtest.strategies.strategy_factory import StrategyFactory
from quant_backtest.backtest.engine import BacktestEngine
from quant_backtest.analysis.report import ReportGenerator
from quant_backtest.analysis.visualization import BacktestVisualizer

# Page configuration
st.set_page_config(
    page_title="Quant Backtest Framework",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #c3e6cb;
    }
    .warning-message {
        background-color: #fff3cd;
        color: #856404;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #ffeaa7;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'data' not in st.session_state:
    st.session_state.data = None
if 'result' not in st.session_state:
    st.session_state.result = None
if 'strategy' not in st.session_state:
    st.session_state.strategy = None
if 'analysis' not in st.session_state:
    st.session_state.analysis = None


def main():
    """Main application function"""

    # Sidebar navigation
    st.sidebar.title("📊 Quant Backtest Framework")

    pages = {
        "🏠 首页": "home",
        "📈 数据获取": "data_fetch",
        "⚙️ 策略配置": "strategy_config",
        "📊 回测结果": "backtest_results",
        "📋 报告导出": "reports"
    }

    choice = st.sidebar.selectbox("选择功能", list(pages.keys()))
    page = pages[choice]

    # Main content area
    if page == "home":
        show_home_page()
    elif page == "data_fetch":
        show_data_fetch_page()
    elif page == "strategy_config":
        show_strategy_config_page()
    elif page == "backtest_results":
        show_backtest_results_page()
    elif page == "reports":
        show_reports_page()

    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📖 关于")
    st.sidebar.markdown("量化策略回测框架 v0.1.0")
    st.sidebar.markdown("支持多数据源和多种经典策略")


def show_home_page():
    """Show the home page with overview"""
    st.markdown('<h1 class="main-header">🚀 量化策略回测框架</h1>', unsafe_allow_html=True)

    st.markdown("""
    ## 🎯 功能概述

    这是一个功能强大的量化策略回测框架，为您提供完整的量化交易策略开发和测试环境。

    ### ✨ 核心功能

    - **📊 多数据源支持**: Yahoo Finance, TuShare等数据源
    - **🤖 内置策略**: 移动平均线、RSI、布林带等经典策略
    - **⚡ 专业回测引擎**: 考虑交易成本、滑点等现实因素
    - **📈 完整绩效分析**: 20+项专业指标和统计数据
    - **📊 可视化图表**: 价格走势、买卖点、收益曲线等
    - **💾 报告导出**: 支持多种格式的报告导出

    ### 🚀 快速开始

    1. **数据获取**: 从侧边栏选择"数据获取"获取股票数据
    2. **策略配置**: 选择和配置您想要测试的策略
    3. **运行回测**: 执行策略回测并查看结果
    4. **分析结果**: 查看详细的绩效指标和图表
    5. **导出报告**: 保存分析报告到本地

    """)

    # Quick stats
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("支持策略", "3种", "内置经典策略")

    with col2:
        st.metric("绩效指标", "20+", "专业分析指标")

    with col3:
        st.metric("图表类型", "6种", "丰富可视化")

    with col4:
        st.metric("数据源", "2个", "Yahoo & TuShare")

    # Current session status
    st.markdown("### 📊 当前会话状态")

    status_col1, status_col2, status_col3 = st.columns(3)

    with status_col1:
        if st.session_state.data is not None:
            st.success("✅ 数据已加载")
            data_info = f"{len(st.session_state.data)} 条记录"
            st.info(data_info)
        else:
            st.warning("⚠️ 未加载数据")

    with status_col2:
        if st.session_state.strategy is not None:
            st.success("✅ 策略已配置")
            st.info(f"{st.session_state.strategy.name}")
        else:
            st.warning("⚠️ 未配置策略")

    with status_col3:
        if st.session_state.result is not None:
            st.success("✅ 回测已完成")
            return_pct = (st.session_state.result.final_portfolio_value -
                         st.session_state.result.initial_cash) / st.session_state.result.initial_cash
            st.info(f"总收益率: {return_pct:.1%}")
        else:
            st.warning("⚠️ 未执行回测")


def show_data_fetch_page():
    """Show data fetching page"""
    st.markdown("## 📈 数据获取")

    st.markdown("""
    从多种数据源获取股票历史数据。支持Yahoo Finance和TuShare。
    """)

    col1, col2 = st.columns([2, 1])

    with col1:
        # Data source selection
        data_source = st.selectbox(
            "数据源",
            ["Yahoo Finance", "TuShare"],
            help="选择数据获取的来源"
        )

        # Stock symbol input
        symbol = st.text_input(
            "股票代码",
            value="AAPL",
            help="输入股票代码，例如：AAPL (苹果), 000001.SZ (平安银行)"
        )

        # Include index data option
        include_index = st.checkbox(
            "包含指数数据 (推荐)",
            value=True,
            help="为情绪指标策略等需要指数数据的策略获取指数数据。情绪指标策略必须使用指数数据才能准确计算市场情绪"
        )

        if include_index:
            st.success("✅ 将获取包含指数数据的完整数据集")
        else:
            st.warning("⚠️ 不获取指数数据将无法使用情绪指标策略")

        index_symbol = None
        if include_index:
            if data_source == "Yahoo Finance":
                index_symbol = st.text_input(
                    "指数代码",
                    value="^GSPC",
                    help="指数代码，例如：^GSPC (标普500), ^IXIC (纳斯达克), 000001.SS (上证指数)"
                )
            else:  # TuShare
                index_symbol = st.text_input(
                    "指数代码",
                    value="000001.SH",
                    help="指数代码，例如：000001.SH (上证指数), 399001.SZ (深证成指)"
                )

        # Date range
        col_date1, col_date2 = st.columns(2)
        with col_date1:
            start_date = st.date_input(
                "开始日期",
                value=datetime.now() - timedelta(days=365),
                help="回测开始日期"
            )
        with col_date2:
            end_date = st.date_input(
                "结束日期",
                value=datetime.now(),
                help="回测结束日期"
            )

        # Fetch button
        if st.button("🚀 获取数据", type="primary", use_container_width=True):
            with st.spinner("正在获取数据..."):
                try:
                    fetcher = DataFetcher()

                    if include_index and index_symbol:
                        # Fetch data with index
                        data = fetcher.fetch_data_with_index(
                            symbol, index_symbol,
                            start_date.strftime('%Y-%m-%d'),
                            end_date.strftime('%Y-%m-%d'),
                            data_source.lower().replace(' ', '')
                        )
                    else:
                        # Fetch stock data only
                        if data_source == "Yahoo Finance":
                            data = fetcher.fetch_yahoo_data(symbol, start_date.strftime('%Y-%m-%d'),
                                                          end_date.strftime('%Y-%m-%d'))
                        else:  # TuShare
                            data = fetcher.fetch_tushare_data(symbol, start_date.strftime('%Y-%m-%d'),
                                                            end_date.strftime('%Y-%m-%d'))

                    if data.empty:
                        st.error(f"❌ 未找到股票代码 {symbol} 的数据")
                    else:
                        # Clean and process data
                        data = DataProcessor.clean_price_data(data)
                        data = DataProcessor.add_technical_indicators(data)

                        st.session_state.data = data
                        st.success(f"✅ 成功获取 {len(data)} 条数据记录")

                        # Show data preview
                        st.subheader("数据预览")

                        # Show data info
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("数据条数", len(data))
                        with col2:
                            st.metric("日期范围", f"{data.index.min().date()} 至 {data.index.max().date()}")
                        with col3:
                            has_index = 'high_index' in data.columns
                            st.metric("包含指数", "是" if has_index else "否")

                        # Show sample data
                        if has_index:
                            # Show both stock and index columns
                            preview_cols = ['open', 'high', 'low', 'close', 'volume', 'high_index', 'low_index', 'close_index']
                            available_cols = [col for col in preview_cols if col in data.columns]
                            st.dataframe(data[available_cols].head(), use_container_width=True)
                        else:
                            # Show only stock columns
                            stock_cols = ['open', 'high', 'low', 'close', 'volume']
                            st.dataframe(data[stock_cols].head(), use_container_width=True)

                except Exception as e:
                    st.error(f"❌ 数据获取失败: {str(e)}")

    with col2:
        # Data info
        st.markdown("### 📋 数据信息")

        if st.session_state.data is not None:
            data = st.session_state.data
            st.metric("总记录数", len(data))
            st.metric("时间跨度", f"{data.index.min().date()} 至 {data.index.max().date()}")
            st.metric("股票代码", data['symbol'].iloc[0] if 'symbol' in data.columns else "未知")

            # Check if index data is available
            has_index_data = 'high_index' in data.columns and 'low_index' in data.columns and 'close_index' in data.columns
            if has_index_data:
                st.success("✅ 包含指数数据")
            else:
                st.info("ℹ️ 不包含指数数据")

            # Basic statistics
            st.markdown("### 📊 基本统计")
            price_stats = data[['open', 'high', 'low', 'close']].describe()
            st.dataframe(price_stats, use_container_width=True)

            # Index data statistics if available
            if has_index_data:
                st.markdown("### 📈 指数数据统计")
                index_stats = data[['high_index', 'low_index', 'close_index']].describe()
                st.dataframe(index_stats, use_container_width=True)
        else:
            st.info("请先获取数据")


def show_strategy_config_page():
    """Show strategy configuration page"""
    st.markdown("## ⚙️ 策略配置与回测")

    if st.session_state.data is None:
        st.warning("⚠️ 请先在数据获取页面加载数据")
        return

    # Check if sentiment strategy is selected but no index data available
    data = st.session_state.data
    has_index_data = 'high_index' in data.columns and 'low_index' in data.columns and 'close_index' in data.columns

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("### 🎯 策略选择")

        # Strategy selection
        strategy_type = st.selectbox(
            "选择策略",
            ["moving_average", "rsi", "bollinger_bands", "sentiment"],
            format_func=lambda x: {
                "moving_average": "📈 移动平均线策略",
                "rsi": "📊 RSI策略",
                "bollinger_bands": "🎯 布林带策略",
                "sentiment": "🧠 情绪指标策略"
            }[x]
        )

        # Strategy parameters
        st.markdown("### ⚙️ 参数设置")

        if strategy_type == "moving_average":
            fast_period = st.slider("快线周期", 3, 20, 5, help="短期移动平均线周期")
            slow_period = st.slider("慢线周期", 10, 50, 20, help="长期移动平均线周期")
            params = {"fast_period": fast_period, "slow_period": slow_period}

        elif strategy_type == "rsi":
            rsi_period = st.slider("RSI周期", 5, 30, 14, help="RSI计算周期")
            oversold = st.slider("超卖阈值", 10, 40, 30, help="RSI超卖买入阈值")
            overbought = st.slider("超买阈值", 60, 90, 70, help="RSI超买卖出阈值")
            params = {
                "rsi_period": rsi_period,
                "oversold_threshold": oversold,
                "overbought_threshold": overbought
            }

        elif strategy_type == "bollinger_bands":
            bb_period = st.slider("布林带周期", 10, 50, 20, help="移动平均线周期")
            bb_std = st.slider("标准差倍数", 1.0, 3.0, 2.0, help="标准差倍数")
            params = {"period": bb_period, "std_dev": bb_std}

        elif strategy_type == "sentiment":
            st.warning("⚠️ 情绪指标策略必须使用真实的指数数据才能准确计算市场情绪！")

            # Check current data status
            data = st.session_state.data
            has_index_data = 'high_index' in data.columns and 'low_index' in data.columns and 'close_index' in data.columns

            if has_index_data:
                st.success("✅ 当前数据包含指数信息，可以正常使用情绪指标策略")
                # Try to infer index code from data (this is a simple heuristic)
                inferred_index = "000001.SH"  # Default fallback
                if len(data) > 0:
                    # Could add logic here to detect index based on data patterns
                    pass
                index_code = st.text_input("指数代码", value=inferred_index,
                                         help="用于计算情绪指标的指数代码")
            else:
                st.error("❌ 当前数据不包含指数信息！请返回数据获取页面获取包含指数数据的完整数据集。")
                index_code = st.text_input("指数代码", value="000001.SH",
                                         help="指数代码（需要在数据获取时设置）", disabled=True)

            params = {"index_code": index_code}

        # Backtest parameters
        st.markdown("### 💰 回测参数")
        initial_cash = st.number_input(
            "初始资金",
            min_value=1000,
            max_value=10000000,
            value=100000,
            step=1000,
            help="回测起始资金"
        )

        commission_rate = st.slider(
            "交易佣金率",
            0.0, 0.01, 0.0003, 0.0001,
            help="每笔交易的佣金率",
            format="%.4f"
        )

        # Check for sentiment strategy and ensure index data is available
        if strategy_type == "sentiment":
            if not has_index_data:
                st.error("❌ 情绪指标策略必须使用真实的指数数据才能准确计算！")
                st.error("请返回数据获取页面，勾选'包含指数数据'选项，并选择合适的指数代码，然后重新获取数据。")
                if st.button("🔄 返回数据获取页面", help="点击返回数据获取页面重新配置"):
                    st.rerun()
                return
            else:
                st.success("✅ 检测到指数数据，情绪指标策略可以使用完整数据进行计算")
                # Display index code info
                index_code = params.get('index_code', '000001.SH')
                st.info(f"📊 使用指数代码: {index_code} 进行情绪指标计算")

        # Run backtest button
        if st.button("🚀 执行回测", type="primary", use_container_width=True):
            with st.spinner("正在执行回测..."):
                try:
                    # Create strategy
                    strategy = StrategyFactory.create_strategy(strategy_type, **params)

                    # Run backtest
                    engine = BacktestEngine(
                        initial_cash=initial_cash,
                        commission_rate=commission_rate
                    )

                    result = engine.run_backtest(strategy, st.session_state.data)

                    # Store results
                    st.session_state.strategy = strategy
                    st.session_state.result = result

                    st.success("✅ 回测完成！")

                except Exception as e:
                    st.error(f"❌ 回测失败: {str(e)}")

    with col2:
        st.markdown("### 📊 策略说明")

        if strategy_type == "moving_average":
            st.markdown("""
            **📈 移动平均线策略**

            当短期移动平均线从下方穿过长期移动平均线时买入（金叉），
            当短期移动平均线从上方穿过长期移动平均线时卖出（死叉）。

            **适用场景**: 趋势跟踪策略，适合有明显趋势的市场。
            """)

        elif strategy_type == "rsi":
            st.markdown("""
            **📊 RSI策略**

            RSI指标反映价格变动的速度和变化幅度，用于识别超买和超卖状态。

            - RSI < 超卖阈值：买入信号（超卖）
            - RSI > 超买阈值：卖出信号（超买）

            **适用场景**: 震荡市场，适合捕捉超买超卖机会。
            """)

        elif strategy_type == "bollinger_bands":
            st.markdown("""
            **🎯 布林带策略**

            布林带由移动平均线和标准差构成的价格通道。

            - 价格触及下轨：买入信号（超卖）
            - 价格触及上轨：卖出信号（超买）

            **适用场景**: 均值回归策略，适合波动较大的市场。
            """)

        elif strategy_type == "sentiment":
            st.markdown("""
            **🧠 情绪指标策略**

            基于通达信自定义情绪指标的量化策略。

            - **ZZZ情绪数值**: 核心情绪指标（0-100）
            - **低位反弹**: ZZZ ≤ 13时买入信号
            - **高位风险**: ZZZ > 90时卖出信号
            - **复合信号**: 结合趋势和情绪的多重确认

            **适用场景**: 结合市场情绪和趋势分析的复杂策略。
            """)

        # Show current configuration
        if st.session_state.strategy is not None:
            st.markdown("### ✅ 当前配置")
            st.json({
                "策略名称": st.session_state.strategy.name,
                "参数": st.session_state.strategy.parameters
            })


def show_backtest_results_page():
    """Show backtest results page"""
    st.markdown("## 📊 回测结果分析")

    if st.session_state.result is None:
        st.warning("⚠️ 请先在策略配置页面执行回测")
        return

    result = st.session_state.result

    # Generate analysis
    if st.session_state.analysis is None:
        from quant_backtest.analysis.performance import PerformanceAnalyzer
        analyzer = PerformanceAnalyzer()
        st.session_state.analysis = analyzer.analyze_result(result)

    analysis = st.session_state.analysis

    # Key metrics in cards
    st.markdown("### 🎯 关键指标")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        total_return = analysis.get('total_return', 0)
        st.metric(
            "总收益率",
            f"{total_return:.2%}",
            f"{total_return:.2%}" if total_return >= 0 else f"{total_return:.2%}"
        )

    with col2:
        sharpe = analysis.get('sharpe_ratio', 0)
        st.metric("夏普比率", f"{sharpe:.3f}", f"{sharpe:.3f}" if sharpe >= 1 else f"{sharpe:.3f}")

    with col3:
        max_dd = analysis.get('max_drawdown', 0)
        st.metric("最大回撤", f"{max_dd:.2%}", f"{max_dd:.2f}")

    with col4:
        win_rate = analysis.get('win_rate', 0)
        st.metric("胜率", f"{win_rate:.1%}", f"{win_rate:.1f}")

    # Detailed metrics
    st.markdown("### 📈 详细指标")

    tab1, tab2, tab3 = st.tabs(["📊 绩效指标", "💼 交易统计", "📅 期间表现"])

    with tab1:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**收益指标**")
            metrics_data = {
                "年化收益率": f"{analysis.get('annualized_return', 0):.2%}",
                "总收益率": f"{analysis.get('total_return', 0):.2%}",
                "平均日收益率": f"{analysis.get('avg_daily_return', 0):.3%}",
                "最佳单日": f"{analysis.get('best_day', 0):.2%}",
                "最差单日": f"{analysis.get('worst_day', 0):.2%}"
            }
            st.dataframe(pd.DataFrame([metrics_data]), use_container_width=True)

        with col2:
            st.markdown("**风险指标**")
            risk_data = {
                "波动率(年化)": f"{analysis.get('volatility', 0):.2%}",
                "夏普比率": f"{analysis.get('sharpe_ratio', 0):.3f}",
                "索提诺比率": f"{analysis.get('sortino_ratio', 0):.3f}",
                "卡玛比率": f"{analysis.get('calmar_ratio', 0):.3f}",
                "最大回撤": f"{analysis.get('max_drawdown', 0):.2%}"
            }
            st.dataframe(pd.DataFrame([risk_data]), use_container_width=True)

    with tab2:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**交易统计**")
            trade_data = {
                "总交易次数": analysis.get('total_trades', 0),
                "胜率": f"{analysis.get('win_rate', 0):.1%}",
                "平均盈利": f"${analysis.get('avg_win', 0):,.2f}",
                "平均亏损": f"${analysis.get('avg_loss', 0):,.2f}",
                "利润因子": f"{analysis.get('profit_factor', 0):.3f}"
            }
            st.dataframe(pd.DataFrame([trade_data]), use_container_width=True)

        with col2:
            st.markdown("**交易详情**")
            detail_data = {
                "最大盈利": f"${analysis.get('largest_win', 0):,.2f}",
                "最大亏损": f"${analysis.get('largest_loss', 0):,.2f}",
                "平均持仓时间": f"{analysis.get('avg_trade_duration', 0):.0f} 天",
                "总佣金": f"${analysis.get('total_commission', 0):,.2f}"
            }
            st.dataframe(pd.DataFrame([detail_data]), use_container_width=True)

    with tab3:
        st.markdown("**月度收益**")
        monthly_returns = analysis.get('monthly_returns', [])
        if monthly_returns:
            monthly_df = pd.DataFrame({
                '月份': range(1, len(monthly_returns) + 1),
                '收益率': monthly_returns
            })
            monthly_df['收益率'] = monthly_df['收益率'].round(4)

            fig = px.bar(monthly_df, x='月份', y='收益率',
                        title='月度收益率分布',
                        color=monthly_df['收益率'] >= 0,
                        color_discrete_map={True: 'green', False: 'red'})
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("暂无月度收益数据")

    # Charts
    st.markdown("### 📊 图表分析")

    chart_tabs = st.tabs(["📈 价格与信号", "💰 投资组合价值", "📉 回撤分析", "📊 收益分布"])

    with chart_tabs[0]:
        st.markdown("**价格走势与买卖信号**")
        if st.session_state.data is not None:
            try:
                visualizer = BacktestVisualizer()

                # Create price chart with signals
                fig = visualizer.plot_price_with_signals(st.session_state.data, result.signals)
                st.pyplot(fig)

            except Exception as e:
                st.error(f"图表生成失败: {str(e)}")

    with chart_tabs[1]:
        st.markdown("**投资组合价值变化**")
        try:
            visualizer = BacktestVisualizer()
            fig = visualizer.plot_portfolio_value(result)
            st.pyplot(fig)
        except Exception as e:
            st.error(f"图表生成失败: {str(e)}")

    with chart_tabs[2]:
        st.markdown("**回撤分析**")
        try:
            visualizer = BacktestVisualizer()
            fig = visualizer.plot_drawdown_chart(result)
            st.pyplot(fig)
        except Exception as e:
            st.error(f"图表生成失败: {str(e)}")

    with chart_tabs[3]:
        st.markdown("**收益分布**")
        try:
            visualizer = BacktestVisualizer()
            fig = visualizer.plot_returns_distribution(result)
            st.pyplot(fig)
        except Exception as e:
            st.error(f"图表生成失败: {str(e)}")


def show_reports_page():
    """Show reports and export page"""
    st.markdown("## 📋 报告导出")

    if st.session_state.result is None:
        st.warning("⚠️ 请先执行回测以生成报告")
        return

    st.markdown("""
    将回测结果导出为各种格式的报告文件。
    """)

    col1, col2 = st.columns([2, 1])

    with col1:
        # Report generation
        st.markdown("### 📄 生成报告")

        report_type = st.selectbox(
            "报告类型",
            ["完整报告", "摘要报告", "交易记录"],
            help="选择要生成的报告类型"
        )

        # Generate report button
        if st.button("📝 生成报告", type="primary"):
            with st.spinner("正在生成报告..."):
                try:
                    reporter = ReportGenerator()

                    if report_type == "完整报告":
                        summary = reporter.generate_summary_report(
                            st.session_state.result,
                            st.session_state.strategy.name if st.session_state.strategy else "Strategy"
                        )
                        trades = reporter.generate_trade_report(st.session_state.result)
                        portfolio = reporter.generate_portfolio_report(st.session_state.result)

                        full_report = summary + "\n\n" + trades + "\n\n" + portfolio

                        st.text_area("完整报告", full_report, height=400)

                        # Download button
                        st.download_button(
                            label="📥 下载完整报告",
                            data=full_report,
                            file_name=f"backtest_full_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                            mime="text/plain"
                        )

                    elif report_type == "摘要报告":
                        summary = reporter.generate_summary_report(
                            st.session_state.result,
                            st.session_state.strategy.name if st.session_state.strategy else "Strategy"
                        )

                        st.text_area("摘要报告", summary, height=300)

                        st.download_button(
                            label="📥 下载摘要报告",
                            data=summary,
                            file_name=f"backtest_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                            mime="text/plain"
                        )

                    elif report_type == "交易记录":
                        trades = reporter.generate_trade_report(st.session_state.result)

                        st.text_area("交易记录", trades, height=300)

                        st.download_button(
                            label="📥 下载交易记录",
                            data=trades,
                            file_name=f"backtest_trades_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                            mime="text/plain"
                        )

                except Exception as e:
                    st.error(f"报告生成失败: {str(e)}")

    with col2:
        st.markdown("### 📊 报告信息")

        if st.session_state.result and st.session_state.strategy:
            st.metric("策略名称", st.session_state.strategy.name)
            total_return = (st.session_state.result.final_portfolio_value -
                           st.session_state.result.initial_cash) / st.session_state.result.initial_cash
            st.metric("总收益率", f"{total_return:.2%}")
            # Note: We don't have analysis here, so we can't show Sharpe ratio
            st.metric("总交易次数", st.session_state.result.total_trades)

        st.markdown("### 💡 提示")
        st.markdown("""
        - **完整报告**: 包含所有绩效指标、交易记录和投资组合分析
        - **摘要报告**: 核心绩效指标和统计数据
        - **交易记录**: 详细的买卖交易历史
        """)


if __name__ == "__main__":
    main()