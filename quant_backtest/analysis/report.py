"""
Backtest report generation and formatting
"""

import pandas as pd
from typing import Dict, List, Any, Optional
from tabulate import tabulate
from .performance import PerformanceAnalyzer
from ..backtest.engine import BacktestResult


class ReportGenerator:
    """Generate formatted backtest reports"""

    def __init__(self):
        self.performance_analyzer = PerformanceAnalyzer()

    def generate_summary_report(self, result: BacktestResult,
                              strategy_name: str = "Strategy") -> str:
        """
        Generate a summary report of backtest results

        Args:
            result: BacktestResult object
            strategy_name: Name of the strategy

        Returns:
            Formatted summary report as string
        """
        analysis = self.performance_analyzer.analyze_result(result)

        report = []
        report.append("=" * 60)
        report.append(f"Backtest Report: {strategy_name}")
        report.append("=" * 60)

        # Basic Information
        report.append("\n📊 BASIC INFORMATION")
        report.append("-" * 30)
        report.append(f"Initial Capital:     ${result.initial_cash:,.2f}")
        report.append(f"Final Portfolio:     ${result.final_portfolio_value:,.2f}")
        report.append(f"Total Return:        {analysis.get('total_return', 0):.2%}")
        report.append(f"Annualized Return:   {analysis.get('annualized_return', 0):.2%}")
        report.append(f"Total Trading Days:  {analysis.get('total_days', 0)}")

        # Performance Metrics
        report.append("\n📈 PERFORMANCE METRICS")
        report.append("-" * 30)
        report.append(f"Sharpe Ratio:        {analysis.get('sharpe_ratio', 0):.3f}")
        report.append(f"Sortino Ratio:       {analysis.get('sortino_ratio', 0):.3f}")
        report.append(f"Calmar Ratio:        {analysis.get('calmar_ratio', 0):.3f}")
        report.append(f"Volatility (Annual): {analysis.get('volatility', 0):.2%}")
        report.append(f"Max Drawdown:        {analysis.get('max_drawdown', 0):.2%}")
        report.append(f"VaR (95%):          {analysis.get('var_95', 0):.2%}")
        report.append(f"Expected Shortfall:  {analysis.get('expected_shortfall', 0):.2%}")

        # Trading Statistics
        report.append("\n💼 TRADING STATISTICS")
        report.append("-" * 30)
        report.append(f"Total Trades:        {analysis.get('total_trades', 0)}")
        report.append(f"Win Rate:            {analysis.get('win_rate', 0):.1%}")
        report.append(f"Average Win:         ${analysis.get('avg_win', 0):,.2f}")
        report.append(f"Average Loss:        ${analysis.get('avg_loss', 0):,.2f}")
        report.append(f"Profit Factor:       {analysis.get('profit_factor', 0):.3f}")
        report.append(f"Largest Win:         ${analysis.get('largest_win', 0):,.2f}")
        report.append(f"Largest Loss:        ${analysis.get('largest_loss', 0):,.2f}")
        report.append(f"Avg Trade Duration:  {analysis.get('avg_trade_duration', 0):.0f} days")

        # Risk Metrics
        report.append("\n⚠️  RISK METRICS")
        report.append("-" * 30)
        report.append(f"Best Day:            {analysis.get('best_day', 0):.2%}")
        report.append(f"Worst Day:           {analysis.get('worst_day', 0):.2%}")
        report.append(f"Avg Daily Return:    {analysis.get('avg_daily_return', 0):.3%}")

        # Monthly Performance
        monthly_returns = analysis.get('monthly_returns', [])
        if monthly_returns:
            report.append("\n📅 MONTHLY PERFORMANCE")
            report.append("-" * 30)
            positive_months = analysis.get('positive_months', 0)
            total_months = analysis.get('total_months', 0)
            report.append(f"Positive Months:     {positive_months}/{total_months} ({positive_months/total_months:.1%})")
            report.append(f"Best Month:          {analysis.get('best_month', 0):.2%}")
            report.append(f"Worst Month:         {analysis.get('worst_month', 0):.2%}")

        report.append("\n" + "=" * 60)

        return "\n".join(report)

    def generate_trade_report(self, result: BacktestResult) -> str:
        """
        Generate detailed trade-by-trade report

        Args:
            result: BacktestResult object

        Returns:
            Formatted trade report as string
        """
        if not result.trades:
            return "No trades executed during backtest period."

        trades_df = pd.DataFrame(result.trades)
        trades_df['timestamp'] = pd.to_datetime(trades_df['timestamp'])
        trades_df = trades_df.sort_values('timestamp')

        # Format for display
        display_df = trades_df.copy()
        display_df['timestamp'] = display_df['timestamp'].dt.strftime('%Y-%m-%d')
        display_df['price'] = display_df['price'].round(2)
        display_df['commission'] = display_df['commission'].round(2)

        report = []
        report.append("\n📋 TRADE HISTORY")
        report.append("=" * 80)

        # Use tabulate for nice table formatting
        table = tabulate(
            display_df[['timestamp', 'symbol', 'signal', 'quantity', 'price', 'commission']],
            headers=['Date', 'Symbol', 'Signal', 'Quantity', 'Price', 'Commission'],
            tablefmt='grid',
            floatfmt='.2f'
        )

        report.append(table)

        # Trade summary
        total_commission = trades_df['commission'].sum()
        report.append(f"\nTotal Commission Paid: ${total_commission:,.2f}")
        report.append(f"Number of Trades: {len(trades_df)}")

        return "\n".join(report)

    def generate_portfolio_report(self, result: BacktestResult) -> str:
        """
        Generate portfolio value over time report

        Args:
            result: BacktestResult object

        Returns:
            Formatted portfolio report as string
        """
        if not result.portfolio_history:
            return "No portfolio history available."

        history_df = pd.DataFrame(result.portfolio_history)
        history_df['timestamp'] = pd.to_datetime(history_df['timestamp'])
        history_df = history_df.sort_values('timestamp')

        report = []
        report.append("\n💰 PORTFOLIO VALUE OVER TIME")
        report.append("=" * 50)

        # Show first and last few entries
        display_df = history_df[['timestamp', 'cash', 'total_value']].copy()
        display_df['timestamp'] = display_df['timestamp'].dt.strftime('%Y-%m-%d')
        display_df['cash'] = display_df['cash'].round(2)
        display_df['total_value'] = display_df['total_value'].round(2)

        # Show summary statistics
        initial_value = display_df['total_value'].iloc[0]
        final_value = display_df['total_value'].iloc[-1]
        max_value = display_df['total_value'].max()
        min_value = display_df['total_value'].min()

        report.append(f"Initial Value: ${initial_value:,.2f}")
        report.append(f"Final Value:   ${final_value:,.2f}")
        report.append(f"Peak Value:    ${max_value:,.2f}")
        report.append(f"Low Value:     ${min_value:,.2f}")
        report.append(f"Total Return:  {((final_value - initial_value) / initial_value):.2%}")

        # Show first 10 and last 10 entries
        if len(display_df) > 20:
            report.append("\nFirst 10 days:")
            table1 = tabulate(display_df.head(10), headers='keys', tablefmt='grid', floatfmt='.2f')
            report.append(table1)

            report.append("\nLast 10 days:")
            table2 = tabulate(display_df.tail(10), headers='keys', tablefmt='grid', floatfmt='.2f')
            report.append(table2)
        else:
            table = tabulate(display_df, headers='keys', tablefmt='grid', floatfmt='.2f')
            report.append("\nFull History:")
            report.append(table)

        return "\n".join(report)
