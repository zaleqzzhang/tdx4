"""
Sentiment Indicator Strategy
基于通达信自定义情绪指标的交易策略
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
import logging
from .base_strategy import BaseStrategy, Signal, Order, OrderType

logger = logging.getLogger(__name__)


class SentimentStrategy(BaseStrategy):
    """
    通达信情绪指标策略

    基于市场情绪指标生成交易信号：
    - ZZZ: 核心情绪数值
    - 低位反弹信号: ZZZ <= 13
    - 高位风险信号: ZZZ > 90
    - 复合买卖信号结合趋势和情绪
    """

    def __init__(self, index_code: str = '000001.SH',
                 parameters: Optional[Dict[str, Any]] = None):
        name = f"Sentiment_{index_code}"
        super().__init__(name, parameters)
        self.index_code = index_code

    def _calculate_sentiment_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        计算通达信情绪指标

        Args:
            df: 包含OHLCV和指数数据的DataFrame

        Returns:
            包含所有指标的DataFrame
        """
        logger.debug(f"开始计算情绪指标，数据形状: {df.shape}")
        df = df.copy()

        # 确保数值类型
        for col in ['open', 'high', 'low', 'close', 'high_index', 'low_index', 'close_index']:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

        # === 核心指标计算 ===

        # X_1: (CLOSE*2+HIGH+LOW)/4*10
        df['X_1'] = (df['close'] * 2 + df['high'] + df['low']) / 4 * 10

        # X_2: EMA(X_1,13)-EMA(X_1,34)
        df['X_2'] = df['X_1'].ewm(span=13, adjust=False).mean() - df['X_1'].ewm(span=34, adjust=False).mean()

        # X_3: EMA(X_2,5)
        df['X_3'] = df['X_2'].ewm(span=5, adjust=False).mean()

        # X_4: 2*(X_2-X_3)*5.5
        df['X_4'] = 2 * (df['X_2'] - df['X_3']) * 5.5

        # X_5/X_6: 正负分离
        df['X_5'] = np.where(df['X_4'] <= 0, df['X_4'], 0)
        df['X_6'] = np.where(df['X_4'] >= 0, df['X_4'], 0)

        # X_7: 指数相对位置
        df['HHV_indexH_8'] = df['high_index'].rolling(8).max()
        df['LLV_indexL_8'] = df['low_index'].rolling(8).min()
        denominator = df['HHV_indexH_8'] - df['LLV_indexL_8']
        df['X_7'] = np.where((denominator != 0) & (~np.isnan(denominator)),
                            (df['HHV_indexH_8'] - df['close_index']) / denominator * 8,
                            0)

        # X_8: 指数动量
        df['SMA_X7_18'] = df['X_7'].rolling(18).mean()
        df['X_8'] = (3 * df['X_7'] - 2 * df['SMA_X7_18']).ewm(span=5, adjust=False).mean()

        # X_9: 指数超买超卖
        df['X_9'] = np.where((denominator != 0) & (~np.isnan(denominator)),
                            (df['close_index'] - df['LLV_indexL_8']) / denominator * 10,
                            0)

        # X_10-X_15: 指数趋势分析
        df['X_10'] = (df['close_index'] * 2 + df['high_index'] + df['low_index']) / 4
        df['X_11'] = df['X_10'].ewm(span=13, adjust=False).mean() - df['X_10'].ewm(span=34, adjust=False).mean()
        df['X_12'] = df['X_11'].ewm(span=3, adjust=False).mean()
        df['X_13'] = (df['X_11'] - df['X_12']) / 2
        df['X_14'] = np.where(df['X_13'] >= 0, df['X_13'], 0)
        df['X_15'] = np.where(df['X_13'] <= 0, df['X_13'], 0)

        # 情绪数值核心计算
        df['LLV_LOW_55'] = df['low'].rolling(55).min()
        df['HHV_HIGH_55'] = df['high'].rolling(55).max()
        denominator_55 = df['HHV_HIGH_55'] - df['LLV_LOW_55']
        df['RSV'] = np.where((denominator_55 != 0) & (~np.isnan(denominator_55)),
                            (df['close'] - df['LLV_LOW_55']) / denominator_55 * 100,
                            0)

        # 三重平滑处理
        df['SMA1'] = df['RSV'].ewm(alpha=1/5, adjust=False).mean()
        df['SMA2'] = df['SMA1'].ewm(alpha=1/3, adjust=False).mean()
        df['X_16'] = 3 * df['SMA1'] - 2 * df['SMA2']

        # 情绪数值 (核心指标)
        df['ZZZ'] = df['X_16'].ewm(span=3, adjust=False).mean()
        df['X_17'] = df['ZZZ'].pct_change() * 100

        # 记录ZZZ指标统计信息
        zzz_stats = df['ZZZ'].describe()
        logger.debug(f"ZZZ指标计算完成 - 均值: {zzz_stats['mean']:.2f}, "
                    f"标准差: {zzz_stats['std']:.2f}, "
                    f"范围: {zzz_stats['min']:.2f} - {zzz_stats['max']:.2f}")

        logger.debug(f"情绪指标计算完成，数据形状: {df.shape}")
        return df

    def _generate_signals_from_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        根据指标生成交易信号

        Args:
            df: 包含指标的DataFrame

        Returns:
            包含信号的DataFrame
        """
        logger.debug(f"开始生成交易信号，数据形状: {df.shape}")
        df = df.copy()

        # === 信号生成 ===

        # 低位反弹信号
        df['wait_buy'] = (df['ZZZ'] <= 13)
        df['ready_buy'] = (df['ZZZ'] <= 13) & (df['X_17'] > 13)

        # 高位风险信号
        df['wait_sell'] = (df['ZZZ'] > 90) & (df['ZZZ'] > df['ZZZ'].shift(1))
        df['ready_sell'] = (df['ZZZ'] > 90) & (df['ZZZ'] < df['ZZZ'].shift(1)) & (df['X_6'] < df['X_6'].shift(1))

        # 复合信号
        df['now_buy'] = (df['X_14'] > 0) & (df['ZZZ'] < 13)
        df['now_sell'] = (df['X_15'] < 0) & (df['ZZZ'] > 90)

        # 最终信号 (修正逻辑)
        df['buy_signal'] = (df['now_buy'] & df['ready_buy'] & df['wait_buy'])
        df['sell_signal'] = (df['now_sell'] & df['ready_sell'] & df['wait_sell'])

        # 记录信号统计信息
        buy_signals = df['buy_signal'].sum()
        sell_signals = df['sell_signal'].sum()

        logger.debug(f"信号生成完成 - 买入信号: {buy_signals}, 卖出信号: {sell_signals}")

        # 记录最新信号状态
        if len(df) > 0:
            latest = df.iloc[-1]
            logger.debug(f"最新信号状态 - ZZZ: {latest.get('ZZZ', 'N/A'):.2f}, "
                        f"买入: {latest['buy_signal']}, 卖出: {latest['sell_signal']}")

        return df

    def generate_signals(self, data: pd.DataFrame) -> List[Order]:
        """
        生成交易信号

        Args:
            data: 市场数据DataFrame，需要包含指数数据

        Returns:
            交易订单列表
        """
        logger.info(f"策略 {self.name} 开始生成信号，数据形状: {data.shape}")

        if data.empty:
            logger.warning("输入数据为空，返回空信号列表")
            return []

        signals = []
        symbol = data['symbol'].iloc[0] if 'symbol' in data.columns else 'UNKNOWN'

        # 检查是否包含指数数据
        required_index_cols = ['high_index', 'low_index', 'close_index']
        has_index_data = all(col in data.columns for col in required_index_cols)

        if not has_index_data:
            logger.error(f"情绪指标策略需要真实的指数数据 (指数代码: {self.index_code})。请确保在获取数据时包含指数数据。")
            logger.error("策略将无法生成准确的交易信号，因为缺少必要的市场环境数据。")
            return []  # 返回空信号列表，不进行计算

        # 计算指标
        logger.debug("开始计算技术指标")
        data_with_indicators = self._calculate_sentiment_indicators(data)

        # 生成信号
        logger.debug("开始生成交易信号")
        data_with_signals = self._generate_signals_from_indicators(data_with_indicators)

        # 生成交易订单
        buy_orders = 0
        sell_orders = 0

        for idx in data_with_signals.index:
            if pd.isna(data_with_signals.loc[idx, 'ZZZ']):
                continue

            current_position = self.get_position(symbol)
            buy_signal = data_with_signals.loc[idx, 'buy_signal']
            sell_signal = data_with_signals.loc[idx, 'sell_signal']
            zzz_value = data_with_signals.loc[idx, 'ZZZ']

            # 买入信号
            if buy_signal and current_position <= 0:
                order = Order(
                    symbol=symbol,
                    signal=Signal.BUY,
                    quantity=100,  # 固定数量
                    price=data_with_signals.loc[idx, 'close'],
                    timestamp=idx
                )
                signals.append(order)
                buy_orders += 1
                self.update_position(symbol, current_position + 100)

                logger.info(f"生成买入订单 - 日期: {idx.date()}, ZZZ: {zzz_value:.2f}, "
                           f"价格: {order.price:.2f}, 数量: {order.quantity}")

            # 卖出信号
            elif sell_signal and current_position > 0:
                order = Order(
                    symbol=symbol,
                    signal=Signal.SELL,
                    quantity=current_position,
                    price=data_with_signals.loc[idx, 'close'],
                    timestamp=idx
                )
                signals.append(order)
                sell_orders += 1
                self.update_position(symbol, 0)

                logger.info(f"生成卖出订单 - 日期: {idx.date()}, ZZZ: {zzz_value:.2f}, "
                           f"价格: {order.price:.2f}, 数量: {order.quantity}")

        logger.info(f"信号生成完成 - 总信号数: {len(signals)}, 买入: {buy_orders}, 卖出: {sell_orders}")
        return signals
