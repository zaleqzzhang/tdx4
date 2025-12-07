"""
Demo script for the quant backtest framework
Shows how to use the framework without external data dependencies
"""

import pandas as pd
import numpy as np
from datetime import datetime

from quant_backtest.data.data_processor import DataProcessor
from quant_backtest.strategies.strategy_factory import StrategyFactory
from quant_backtest.backtest.engine import BacktestEngine
from quant_backtest.analysis.report import ReportGenerator
from quant_backtest.analysis.visualization import BacktestVisualizer


def create_sample_data():
    """Create sample stock data for demonstration"""
    np.random.seed(42)
    dates = pd.date_range('2023-01-01', periods=200, freq='D')

    # Generate realistic-looking price data
    base_price = 100
    price_changes = np.random.randn(200) * 2  # Daily volatility
    prices = base_price + price_changes.cumsum()

    # Create OHLCV data
    high_spread = np.random.uniform(0.5, 2, 200)
    low_spread = np.random.uniform(0.5, 2, 200)
    volume_base = np.random.randint(100000, 500000, 200)

    data = pd.DataFrame({
        'open': prices + np.random.randn(200) * 0.5,
        'high': prices + high_spread,
        'low': prices - low_spread,
        'close': prices,
        'volume': volume_base,
        'symbol': 'DEMO'
    }, index=dates)

    # Ensure high >= max(open, close) and low <= min(open, close)
    data['high'] = data[['open', 'close', 'high']].max(axis=1)
    data['low'] = data[['open', 'close', 'low']].min(axis=1)

    return data


def main():
    """Main demo function"""
    print("🚀 Quant Backtest Framework Demo")
    print("=" * 50)

    # Create sample data
    print("📊 Creating sample data...")
    data = create_sample_data()
    print(f"Generated {len(data)} days of sample data")

    # Clean and add technical indicators
    print("🔧 Processing data...")
    data = DataProcessor.clean_price_data(data)
    data = DataProcessor.add_technical_indicators(data)
    print("Added technical indicators")

    # Create strategy
    print("📈 Creating trading strategy...")
    strategy = StrategyFactory.create_strategy('moving_average',
                                              fast_period=5, slow_period=20)
    print(f"Strategy: {strategy.name}")

    # Run backtest
    print("⚡ Running backtest...")
    engine = BacktestEngine(initial_cash=10000, commission_rate=0.001)  # 0.1% commission
    result = engine.run_backtest(strategy, data)

    # Generate report
    print("📊 Generating performance report...")
    reporter = ReportGenerator()
    report = reporter.generate_summary_report(result, strategy.name)

    print("\n" + report)

    # Show trade summary
    if result.trades:
        print("💼 Trade Summary:")
        trade_report = reporter.generate_trade_report(result)
        print(trade_report[:500] + "..." if len(trade_report) > 500 else trade_report)

    # Create visualizations (if matplotlib is available)
    try:
        print("📊 Creating charts...")
        visualizer = BacktestVisualizer()

        # Price chart with signals
        fig1 = visualizer.plot_price_with_signals(data, result.signals)
        visualizer.save_figure(fig1, 'demo_price_signals.png')
        print("Saved price chart: demo_price_signals.png")

        # Portfolio value chart
        fig2 = visualizer.plot_portfolio_value(result)
        visualizer.save_figure(fig2, 'demo_portfolio_value.png')
        print("Saved portfolio chart: demo_portfolio_value.png")

        # Drawdown chart
        fig3 = visualizer.plot_drawdown_chart(result)
        visualizer.save_figure(fig3, 'demo_drawdown.png')
        print("Saved drawdown chart: demo_drawdown.png")

        print("✅ All charts saved successfully!")

    except Exception as e:
        print(f"⚠️  Chart generation failed (matplotlib may not be available): {e}")

    print("\n" + "=" * 50)
    print("🎉 Demo completed successfully!")
    print("Check the generated PNG files for visualizations.")


if __name__ == '__main__':
    main()
