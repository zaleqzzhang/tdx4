"""
Demo script showing how to use the Sentiment Strategy
"""

import pandas as pd
import numpy as np
from quant_backtest.strategies.sentiment_strategy import SentimentStrategy
from quant_backtest.backtest.engine import BacktestEngine
from quant_backtest.analysis.report import ReportGenerator


def demo_sentiment_strategy():
    """Demonstrate the Sentiment Strategy"""

    print("🚀 Sentiment Strategy Demo")
    print("=" * 50)

    # Create sample data
    print("📊 Creating sample stock and index data...")
    dates = pd.date_range('2023-01-01', periods=200, freq='D')
    np.random.seed(42)

    # Generate stock data
    stock_data = pd.DataFrame({
        'open': 100 + np.random.randn(200).cumsum(),
        'high': 105 + np.random.randn(200).cumsum(),
        'low': 95 + np.random.randn(200).cumsum(),
        'close': 100 + np.random.randn(200).cumsum(),
        'volume': np.random.randint(10000, 50000, 200),
        'symbol': 'DEMO_STOCK'
    }, index=dates)

    # Generate index data (correlated but with different volatility)
    index_base = 3000 + np.random.randn(200).cumsum() * 2
    index_data = pd.DataFrame({
        'high_index': index_base + np.random.randn(200) * 10,
        'low_index': index_base - np.random.randn(200) * 10,
        'close_index': index_base + np.random.randn(200) * 5,
    }, index=dates)

    # Merge data
    data = pd.concat([stock_data, index_data], axis=1)

    print(f"✅ Created {len(data)} days of sample data")

    # Create strategy
    print("🧠 Creating Sentiment Strategy...")
    strategy = SentimentStrategy(index_code='000001.SH')
    print(f"✅ Strategy created: {strategy.name}")

    # Calculate indicators
    print("📈 Calculating sentiment indicators...")
    data_with_indicators = strategy._calculate_sentiment_indicators(data)

    # Show some key indicators
    print("📊 Key indicators calculated:")
    recent_data = data_with_indicators.tail(10)
    for idx, row in recent_data.iterrows():
        print(".2f"
              ".2f")

    # Generate signals
    print("\n📊 Generating trading signals...")
    data_with_signals = strategy._generate_signals_from_indicators(data_with_indicators)

    # Count signals
    buy_signals = data_with_signals['buy_signal'].sum()
    sell_signals = data_with_signals['sell_signal'].sum()
    print(f"✅ Generated {buy_signals} buy signals and {sell_signals} sell signals")

    # Run backtest
    print("⚡ Running backtest...")
    engine = BacktestEngine(initial_cash=100000, commission_rate=0.001)
    result = engine.run_backtest(strategy, data)

    print("📊 Backtest Results:")
    print(".2%")
    print(f"   Final Value: ${result.final_portfolio_value:,.2f}")
    print(f"   Total Trades: {result.total_trades}")

    # Generate report
    print("📄 Generating performance report...")
    reporter = ReportGenerator()
    report = reporter.generate_summary_report(result, strategy.name)

    print("\n📋 Performance Report:")
    print("=" * 50)
    # Show first few lines of report
    lines = report.split('\n')
    for line in lines[:15]:
        if line.strip():
            print(f"   {line}")
    print("   ...")

    print("\n🎉 Sentiment Strategy Demo Complete!")
    print("The strategy combines market sentiment analysis with technical signals.")


if __name__ == "__main__":
    demo_sentiment_strategy()
