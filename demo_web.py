"""
Demo script showing how to use the Quant Backtest Web Interface
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Import the framework components
from quant_backtest.data.data_fetcher import DataFetcher
from quant_backtest.data.data_processor import DataProcessor
from quant_backtest.strategies.strategy_factory import StrategyFactory
from quant_backtest.backtest.engine import BacktestEngine
from quant_backtest.analysis.report import ReportGenerator
from quant_backtest.analysis.visualization import BacktestVisualizer


def main():
    """Demo web application"""
    st.set_page_config(
        page_title="Quant Backtest Demo",
        page_icon="🚀",
        layout="wide"
    )

    st.title("🚀 Quant Backtest Framework - Demo")
    st.markdown("---")

    st.markdown("""
    ## 🎯 演示功能

    这个演示页面展示了量化回测框架的核心功能：
    - 📊 自动生成演示数据
    - 📈 策略回测演示
    - 📋 结果分析展示
    - 📊 图表可视化
    """)

    # Sidebar controls
    st.sidebar.header("⚙️ 演示控制")

    if st.sidebar.button("🚀 开始演示", type="primary", use_container_width=True):
        run_demo()

    if st.sidebar.button("🧹 清除结果"):
        # Clear session state
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.success("已清除所有演示数据")


def run_demo():
    """Run the complete demo"""
    progress_bar = st.progress(0)
    status_text = st.empty()

    # Step 1: Generate sample data
    status_text.text("📊 步骤1/5: 生成演示数据...")
    progress_bar.progress(20)

    # Create sample data
    dates = pd.date_range('2023-01-01', periods=200, freq='D')
    np.random.seed(42)

    # Generate realistic-looking price data
    base_price = 100
    price_changes = np.random.randn(200) * 1.5  # Daily volatility
    prices = base_price + price_changes.cumsum()

    # Create OHLCV data
    high_spread = np.random.uniform(0.8, 2.5, 200)
    low_spread = np.random.uniform(0.8, 2.5, 200)
    volume_base = np.random.randint(50000, 200000, 200)

    demo_data = pd.DataFrame({
        'open': prices + np.random.randn(200) * 0.3,
        'high': prices + high_spread,
        'low': prices - low_spread,
        'close': prices,
        'volume': volume_base,
        'symbol': 'DEMO'
    }, index=dates)

    # Ensure high >= max(open, close) and low <= min(open, close)
    demo_data['high'] = demo_data[['open', 'close', 'high']].max(axis=1)
    demo_data['low'] = demo_data[['open', 'close', 'low']].min(axis=1)

    # Clean and process data
    demo_data = DataProcessor.clean_price_data(demo_data)
    demo_data = DataProcessor.add_technical_indicators(demo_data)

    st.session_state.demo_data = demo_data

    # Step 2: Create strategy
    status_text.text("📈 步骤2/5: 创建交易策略...")
    progress_bar.progress(40)

    strategy = StrategyFactory.create_strategy('moving_average',
                                              fast_period=5, slow_period=20)
    st.session_state.demo_strategy = strategy

    # Step 3: Run backtest
    status_text.text("⚡ 步骤3/5: 执行回测分析...")
    progress_bar.progress(60)

    engine = BacktestEngine(initial_cash=100000, commission_rate=0.001)
    result = engine.run_backtest(strategy, demo_data)

    st.session_state.demo_result = result

    # Step 4: Generate analysis
    status_text.text("📊 步骤4/5: 生成分析报告...")
    progress_bar.progress(80)

    from quant_backtest.analysis.performance import PerformanceAnalyzer
    analyzer = PerformanceAnalyzer()
    analysis = analyzer.analyze_result(result)

    st.session_state.demo_analysis = analysis

    # Step 5: Create visualizations
    status_text.text("📈 步骤5/5: 创建可视化图表...")
    progress_bar.progress(100)

    status_text.text("✅ 演示完成！查看下方结果")

    # Display results
    display_demo_results()


def display_demo_results():
    """Display demo results"""
    if 'demo_data' not in st.session_state:
        st.warning("请先运行演示")
        return

    data = st.session_state.demo_data
    result = st.session_state.demo_result
    analysis = st.session_state.demo_analysis
    strategy = st.session_state.demo_strategy

    st.markdown("## 📊 演示结果")

    # Key metrics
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
        st.metric("夏普比率", f"{sharpe:.3f}")

    with col3:
        max_dd = analysis.get('max_drawdown', 0)
        st.metric("最大回撤", f"{max_dd:.2%}")

    with col4:
        win_rate = analysis.get('win_rate', 0)
        st.metric("胜率", f"{win_rate:.1%}")

    # Charts
    st.markdown("### 📈 可视化分析")

    tab1, tab2, tab3 = st.tabs(["价格走势", "投资组合", "收益分布"])

    with tab1:
        st.markdown("**价格走势与买卖信号**")
        try:
            visualizer = BacktestVisualizer()
            fig = visualizer.plot_price_with_signals(data, result.signals)
            st.pyplot(fig)
        except Exception as e:
            st.error(f"图表生成失败: {str(e)}")

    with tab2:
        st.markdown("**投资组合价值变化**")
        try:
            visualizer = BacktestVisualizer()
            fig = visualizer.plot_portfolio_value(result)
            st.pyplot(fig)
        except Exception as e:
            st.error(f"图表生成失败: {str(e)}")

    with tab3:
        st.markdown("**日收益率分布**")
        try:
            import plotly.figure_factory as ff

            # Get daily returns
            history_df = pd.DataFrame(result.portfolio_history)
            history_df['timestamp'] = pd.to_datetime(history_df['timestamp'])
            history_df = history_df.set_index('timestamp').sort_index()
            daily_returns = history_df['total_value'].pct_change().fillna(0).dropna()

            fig = ff.create_distplot([daily_returns.values], ['日收益率'],
                                   bin_size=0.005, show_rug=False)
            fig.update_layout(title="日收益率分布",
                            xaxis_title="收益率",
                            yaxis_title="频率密度")
            st.plotly_chart(fig)
        except Exception as e:
            st.error(f"图表生成失败: {str(e)}")

    # Trade summary
    st.markdown("### 💼 交易统计")

    if result.trades:
        trades_df = pd.DataFrame(result.trades)
        trades_df['timestamp'] = pd.to_datetime(trades_df['timestamp'])
        trades_df['timestamp'] = trades_df['timestamp'].dt.strftime('%Y-%m-%d')

        st.dataframe(trades_df[['timestamp', 'symbol', 'signal', 'quantity', 'price', 'commission']],
                    use_container_width=True)

        # Trade metrics
        buy_trades = len(trades_df[trades_df['signal'] == 'BUY'])
        sell_trades = len(trades_df[trades_df['signal'] == 'SELL'])

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("买入次数", buy_trades)
        with col2:
            st.metric("卖出次数", sell_trades)
        with col3:
            st.metric("总交易次数", len(trades_df))

    # Summary report
    st.markdown("### 📄 完整报告")

    try:
        reporter = ReportGenerator()
        report = reporter.generate_summary_report(result, strategy.name)

        # Display report in expandable section
        with st.expander("📋 查看完整报告", expanded=False):
            st.code(report, language="text")

        # Download button
        st.download_button(
            label="📥 下载报告",
            data=report,
            file_name=f"demo_backtest_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain"
        )

    except Exception as e:
        st.error(f"报告生成失败: {str(e)}")


if __name__ == "__main__":
    main()
