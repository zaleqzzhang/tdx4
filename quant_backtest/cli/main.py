"""
Command Line Interface for Quant Backtest Framework
"""

import click
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional
import logging

from ..data.data_fetcher import DataFetcher
from ..data.data_processor import DataProcessor
from ..strategies.strategy_factory import StrategyFactory
from ..backtest.engine import BacktestEngine
from ..analysis.report import ReportGenerator

# Setup logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """Quant Backtest Framework - A quantitative strategy backtesting tool"""
    pass


@cli.command()
@click.argument('symbol')
@click.option('--start-date', '-s', help='Start date (YYYY-MM-DD)')
@click.option('--end-date', '-e', help='End date (YYYY-MM-DD)')
@click.option('--source', default='yahoo', type=click.Choice(['yahoo', 'tushare']),
              help='Data source')
@click.option('--index-symbol', '-i', help='Index symbol for sentiment analysis (optional)')
@click.option('--output', '-o', help='Output file path')
def fetch_data(symbol: str, start_date: str, end_date: str, source: str, index_symbol: Optional[str], output: Optional[str]):
    """Fetch stock data for backtesting, optionally with index data"""
    try:
        # Set default dates if not provided
        if not start_date:
            start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')

        fetcher = DataFetcher()

        if index_symbol:
            click.echo(f"Fetching {symbol} stock data with {index_symbol} index data from {start_date} to {end_date} using {source}")
            data = fetcher.fetch_data_with_index(symbol, index_symbol, start_date, end_date, source)
        else:
            click.echo(f"Fetching {symbol} stock data from {start_date} to {end_date} using {source}")
            data = fetcher.fetch_data(symbol, start_date, end_date, source)

        if data.empty:
            click.echo(f"No data found for {symbol}", err=True)
            return

        click.echo(f"Fetched {len(data)} records")

        # Clean and process data
        data = DataProcessor.clean_price_data(data)
        data = DataProcessor.add_technical_indicators(data)

        # Show data info
        click.echo(f"✅ Successfully fetched {len(data)} records")

        # Check if index data is included
        has_index_data = 'high_index' in data.columns and 'low_index' in data.columns and 'close_index' in data.columns
        if has_index_data:
            click.echo("📊 Data includes index information for advanced strategies")
        else:
            click.echo("📈 Data contains stock information only")

        # Show basic statistics
        click.echo(f"Date range: {data.index.min().date()} to {data.index.max().date()}")
        click.echo(f"Stock symbol: {data['symbol'].iloc[0] if 'symbol' in data.columns else 'Unknown'}")

        if output:
            data.to_csv(output)
            click.echo(f"💾 Data saved to {output}")
        else:
            # Show appropriate columns based on data type
            if has_index_data:
                display_cols = ['open', 'high', 'low', 'close', 'volume', 'high_index', 'low_index', 'close_index']
                available_cols = [col for col in display_cols if col in data.columns]
                click.echo("\n📊 Sample data (with index):")
                click.echo(data[available_cols].head().to_string())
            else:
                click.echo("\n📊 Sample data:")
                click.echo(data[['open', 'high', 'low', 'close', 'volume']].head().to_string())

    except Exception as e:
        click.echo(f"Error fetching data: {e}", err=True)


@cli.command()
@click.argument('strategy_type')
@click.argument('symbol')
@click.option('--start-date', '-s', help='Start date (YYYY-MM-DD)')
@click.option('--end-date', '-e', help='End date (YYYY-MM-DD)')
@click.option('--initial-cash', default=100000, type=float, help='Initial cash amount')
@click.option('--commission', default=0.0003, type=float, help='Commission rate')
@click.option('--source', default='yahoo', type=click.Choice(['yahoo', 'tushare']),
              help='Data source')
@click.option('--fast-period', default=5, type=int, help='Fast MA period (for MA strategy)')
@click.option('--slow-period', default=20, type=int, help='Slow MA period (for MA strategy)')
@click.option('--rsi-period', default=14, type=int, help='RSI period')
@click.option('--oversold', default=30, type=int, help='RSI oversold threshold')
@click.option('--overbought', default=70, type=int, help='RSI overbought threshold')
@click.option('--bb-period', default=20, type=int, help='Bollinger Bands period')
@click.option('--bb-std', default=2.0, type=float, help='Bollinger Bands standard deviation')
@click.option('--index-symbol', help='Index symbol for sentiment strategy (auto-detected for other strategies)')
@click.option('--show-trades', is_flag=True, help='Show detailed trade history')
@click.option('--show-portfolio', is_flag=True, help='Show portfolio value over time')
@click.option('--save-report', help='Save report to file')
def backtest(strategy_type: str, symbol: str, start_date: str, end_date: str,
            initial_cash: float, commission: float, source: str,
            fast_period: int, slow_period: int, rsi_period: int,
            oversold: int, overbought: int, bb_period: int, bb_std: float,
            index_symbol: Optional[str], show_trades: bool, show_portfolio: bool, save_report: Optional[str]):
    """Run backtest for a strategy on a stock (automatically includes index data for sentiment strategy)"""
    try:
        # Set default dates
        if not start_date:
            start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')

        click.echo(f"Running {strategy_type} strategy backtest on {symbol}")
        click.echo(f"Period: {start_date} to {end_date}")
        click.echo(f"Initial cash: ${initial_cash:,.2f}")

        # Create strategy
        strategy_params = {}
        if strategy_type == 'moving_average':
            strategy_params = {'fast_period': fast_period, 'slow_period': slow_period}
        elif strategy_type == 'rsi':
            strategy_params = {
                'rsi_period': rsi_period,
                'oversold_threshold': oversold,
                'overbought_threshold': overbought
            }
        elif strategy_type == 'bollinger_bands':
            strategy_params = {'period': bb_period, 'std_dev': bb_std}
        elif strategy_type == 'sentiment':
            # Set default index symbol if not provided
            if not index_symbol:
                index_symbol = '000001.SH' if source == 'tushare' else '^GSPC'
                click.echo(f"Using default index symbol: {index_symbol} for sentiment strategy")
            strategy_params = {'index_code': index_symbol}

        strategy = StrategyFactory.create_strategy(strategy_type, **strategy_params)
        click.echo(f"Strategy: {strategy.name}")

        # Fetch data - include index data if strategy requires it
        fetcher = DataFetcher()

        # Check if strategy requires index data
        requires_index = strategy_type == 'sentiment'

        if requires_index:
            if not index_symbol:
                index_symbol = '000001.SH' if source == 'tushare' else '^GSPC'

            click.echo(f"Fetching data with index: {symbol} + {index_symbol}")
            data = fetcher.fetch_data_with_index(symbol, index_symbol, start_date, end_date, source)

            # Verify index data was fetched
            has_index_data = 'high_index' in data.columns and 'low_index' in data.columns and 'close_index' in data.columns
            if has_index_data:
                click.echo("✅ Index data successfully included")
            else:
                click.echo("⚠️ Warning: Index data fetch failed, proceeding without index data")
        else:
            click.echo(f"Fetching stock data: {symbol}")
            data = fetcher.fetch_data(symbol, start_date, end_date, source)

        if data.empty:
            click.echo(f"No data found for {symbol}", err=True)
            return

        # Clean data
        data = DataProcessor.clean_price_data(data)

        # Run backtest
        engine = BacktestEngine(initial_cash=initial_cash, commission_rate=commission)
        result = engine.run_backtest(strategy, data, start_date, end_date)

        # Generate report
        reporter = ReportGenerator()
        report = reporter.generate_summary_report(result, strategy.name)

        click.echo("\n" + report)

        if show_trades:
            trade_report = reporter.generate_trade_report(result)
            click.echo(trade_report)

        if show_portfolio:
            portfolio_report = reporter.generate_portfolio_report(result)
            click.echo(portfolio_report)

        if save_report:
            with open(save_report, 'w', encoding='utf-8') as f:
                f.write(report)
                if show_trades:
                    f.write(reporter.generate_trade_report(result))
                if show_portfolio:
                    f.write(reporter.generate_portfolio_report(result))
            click.echo(f"\nReport saved to {save_report}")

    except Exception as e:
        click.echo(f"Error running backtest: {e}", err=True)
        import traceback
        traceback.print_exc()


@cli.command()
def list_strategies():
    """List available trading strategies"""
    strategies = StrategyFactory.list_strategies()

    click.echo("Available Strategies:")
    click.echo("-" * 40)

    for name, strategy_class in strategies.items():
        info = StrategyFactory.get_strategy_info(name)
        click.echo(f"\n{name.upper()}")
        click.echo(f"  Description: {info['description']}")
        click.echo(f"  Parameters: {info['parameters']}")


@cli.command()
@click.argument('strategy_type')
def strategy_info(strategy_type: str):
    """Show detailed information about a strategy"""
    info = StrategyFactory.get_strategy_info(strategy_type)

    if not info:
        click.echo(f"Strategy '{strategy_type}' not found", err=True)
        return

    click.echo(f"Strategy: {strategy_type.upper()}")
    click.echo(f"Class: {info['class']}")
    click.echo(f"Description: {info['description']}")
    click.echo("\nParameters:")
    for param, default in info['parameters'].items():
        click.echo(f"  {param}: {default}")


if __name__ == '__main__':
    cli()
