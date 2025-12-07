# Quant Backtest Framework

一个强大的量化策略回测框架，支持多种数据源和技术指标，让您轻松测试和评估交易策略。

## 功能特性

- 📊 **多种数据源支持**: Yahoo Finance, TuShare
- 📈 **内置技术指标**: RSI, 移动平均线, 布林带, MACD 等
- 🤖 **策略框架**: 易于扩展的策略接口
- 📊 **完整回测引擎**: 考虑交易成本、滑点等现实因素
- 📈 **详细绩效分析**: Sharpe比率、最大回撤、胜率等指标
- 📊 **可视化图表**: 收益曲线、买卖点标记、技术指标图表
- 💻 **命令行工具**: 便捷的CLI界面

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 启动Web界面

**方式1: 直接启动**
```bash
streamlit run app.py
```

**方式2: 使用启动脚本**
```bash
python run_web.py
```

**方式3: 安装后启动**
```bash
pip install -e .
quant-backtest-web
```

然后在浏览器中打开显示的URL（通常是 http://localhost:8501）即可开始使用可视化界面。

### 演示脚本

如果您想快速体验框架功能，可以运行演示脚本：

```bash
streamlit run demo_web.py
```

演示脚本会自动生成示例数据，执行完整的回测分析流程，并展示所有功能。

### Web界面功能

1. **📊 数据管理**: 获取和预览股票数据，支持Yahoo Finance和TuShare数据源，可选择同时获取指数数据
2. **📈 策略配置**: 选择交易策略并配置参数，包括情绪指标策略等高级策略
3. **⚡ 回测执行**: 设置回测参数并执行策略，支持多种技术指标和情绪分析
4. **📋 结果分析**: 查看详细的绩效指标、图表和交易记录，支持指数数据可视化
5. **📄 报告导出**: 生成和下载完整的分析报告

## 基本使用

#### 1. 获取股票数据

```bash
# 获取A股平安银行数据
python -m quant_backtest.cli fetch-data 000001.SZ --start-date 2023-01-01 --end-date 2024-01-01

# 获取美股苹果公司数据
python -m quant_backtest.cli fetch-data AAPL --start-date 2023-01-01 --end-date 2024-01-01

# 获取包含指数数据的完整数据集（用于情绪指标策略）
python -m quant_backtest.cli fetch-data AAPL --index-symbol ^GSPC --start-date 2023-01-01 --end-date 2024-01-01
```

#### 2. 运行策略回测

```bash
# 使用移动平均线策略回测平安银行
python -m quant_backtest.cli backtest moving_average 000001.SZ --start-date 2023-01-01 --end-date 2024-01-01

# 使用RSI策略回测
python -m quant_backtest.cli backtest rsi AAPL --rsi-period 14 --oversold 30 --overbought 70

# 使用布林带策略回测
python -m quant_backtest.cli backtest bollinger_bands TSLA --bb-period 20

# 使用情绪指标策略（自动包含指数数据）
python -m quant_backtest.cli backtest sentiment AAPL --start-date 2023-01-01 --end-date 2024-01-01

# 使用情绪指标策略并指定特定指数
python -m quant_backtest.cli backtest sentiment 000001.SZ --index-symbol 000001.SH --start-date 2023-01-01 --end-date 2024-01-01
```

#### 3. 查看详细结果

```bash
# 显示交易历史和投资组合变化
python -m quant_backtest.cli backtest moving_average 000001.SZ --show-trades --show-portfolio

# 保存报告到文件
python -m quant_backtest.cli backtest rsi AAPL --save-report report.txt
```

## 可用策略

### 移动平均线策略 (moving_average)
基于快慢两条移动平均线的交叉信号进行交易。

参数:
- `fast_period`: 快线周期 (默认: 5)
- `slow_period`: 慢线周期 (默认: 20)

### RSI策略 (rsi)
基于相对强弱指数的超买超卖信号进行交易。

参数:
- `rsi_period`: RSI计算周期 (默认: 14)
- `oversold_threshold`: 超卖阈值 (默认: 30)
- `overbought_threshold`: 超买阈值 (默认: 70)

### 布林带策略 (bollinger_bands)
基于布林带的价格突破进行交易。

参数:
- `period`: 移动平均线周期 (默认: 20)
- `std_dev`: 标准差倍数 (默认: 2.0)

### 情绪指标策略 (sentiment)
基于通达信自定义情绪指标的量化策略。

参数:
- `index_code`: 参考指数代码 (默认: '000001.SH')

**重要说明**: 该策略必须使用真实的指数数据才能准确计算市场情绪指标。如果数据中不包含指数数据，策略将无法运行并会给出错误提示。请确保在获取数据时勾选"包含指数数据"选项。

## 绩效指标说明

- **总收益率**: 策略的总收益百分比
- **年化收益率**: 年化后的收益率
- **夏普比率**: 风险调整后收益，值越大越好
- **最大回撤**: 策略的最大亏损幅度，值越小越好
- **胜率**: 盈利交易占总交易的比例
- **利润因子**: 总盈利除以总亏损

## 开发自定义策略

```python
from quant_backtest.strategies.base_strategy import BaseStrategy, Signal, Order

class MyStrategy(BaseStrategy):
    def __init__(self, **parameters):
        super().__init__("My Strategy", parameters)

    def generate_signals(self, data):
        signals = []
        # 实现您的策略逻辑
        # 返回Order对象列表
        return signals
```

## 数据格式

框架使用标准的OHLCV数据格式：

- `open`: 开盘价
- `high`: 最高价
- `low`: 最低价
- `close`: 收盘价
- `volume`: 成交量
- `symbol`: 股票代码

对于需要指数数据的策略（如情绪指标策略），还包含以下指数数据列：

- `high_index`: 指数最高价
- `low_index`: 指数最低价
- `close_index`: 指数收盘价

## 命令行选项

### fetch-data
```bash
python -m quant_backtest.cli fetch-data SYMBOL [OPTIONS]

Options:
  -s, --start-date TEXT       开始日期 (YYYY-MM-DD)
  -e, --end-date TEXT         结束日期 (YYYY-MM-DD)
  --source [yahoo|tushare]    数据源
  -i, --index-symbol TEXT     指数代码（用于情绪指标策略）
  -o, --output TEXT           输出文件路径
```

### backtest
```bash
python -m quant_backtest.cli backtest STRATEGY SYMBOL [OPTIONS]

Options:
  -s, --start-date TEXT          开始日期
  -e, --end-date TEXT            结束日期
  --initial-cash FLOAT           初始资金
  --commission FLOAT             交易佣金率
  --source [yahoo|tushare]       数据源
  --fast-period INTEGER          快线周期 (MA策略)
  --slow-period INTEGER          慢线周期 (MA策略)
  --rsi-period INTEGER           RSI周期
  --oversold INTEGER             超卖阈值
  --overbought INTEGER           超买阈值
  --bb-period INTEGER            布林带周期
  --bb-std FLOAT                 布林带标准差
  --index-symbol TEXT            指数代码（情绪指标策略）
  --show-trades                  显示交易历史
  --show-portfolio               显示投资组合变化
  --save-report TEXT             保存报告到文件
```

### 其他命令
```bash
# 列出所有可用策略
python -m quant_backtest.cli list-strategies

# 查看策略详细信息
python -m quant_backtest.cli strategy-info STRATEGY_NAME
```

## 示例输出

```
============================================================
Backtest Report: MA_5_20
============================================================

📊 BASIC INFORMATION
--------------------------------------------------
Initial Capital:     $100,000.00
Final Portfolio:     $125,430.50
Total Return:        25.43%
Annualized Return:   18.32%
Total Trading Days:  252

📈 PERFORMANCE METRICS
--------------------------------------------------
Sharpe Ratio:        1.45
Sortino Ratio:       2.12
Calmar Ratio:        1.89
Volatility (Annual): 22.34%
Max Drawdown:        -12.45%
VaR (95%):          -2.34%
Expected Shortfall:  -3.12%
```

## 注意事项

1. **数据质量**: 建议使用高质量的历史数据进行回测
2. **交易成本**: 默认佣金率为0.03%，可根据实际情况调整
3. **滑点**: 当前版本未考虑滑点影响，后续版本会添加
4. **生存偏差**: 注意数据可能存在的生存偏差问题
5. **过拟合**: 避免过度优化参数，导致策略过拟合历史数据

## 贡献

欢迎提交Issue和Pull Request来改进这个框架！

## Docker部署

### 使用Docker Compose

1. **创建环境文件** (可选)
```bash
# 创建 .env 文件
echo "TUSHARE_TOKEN=your_tushare_token_here" > .env
```

2. **启动应用**
```bash
docker-compose up -d
```

3. **访问应用**
打开浏览器访问 http://localhost:8501

### 使用Docker直接构建

```bash
# 构建镜像
docker build -t quant-backtest .

# 运行容器
docker run -p 8501:8501 quant-backtest
```

## 架构说明

```
quant_backtest/
├── cli/              # 命令行接口
│   ├── __init__.py
│   └── main.py       # CLI主程序
├── data/             # 数据层
│   ├── __init__.py
│   ├── data_fetcher.py     # 数据获取
│   └── data_processor.py   # 数据处理
├── strategies/       # 策略层
│   ├── __init__.py
│   ├── base_strategy.py    # 策略基类
│   ├── ma_strategy.py      # MA策略
│   ├── rsi_strategy.py     # RSI策略
│   └── bollinger_strategy.py # 布林带策略
├── backtest/         # 回测引擎
│   ├── __init__.py
│   ├── engine.py           # 回测引擎
│   └── portfolio.py        # 投资组合管理
├── analysis/         # 分析层
│   ├── __init__.py
│   ├── performance.py      # 绩效分析
│   ├── report.py           # 报告生成
│   └── visualization.py    # 可视化
└── utils/           # 工具函数
```

## 扩展开发

### 添加新策略

1. 继承 `BaseStrategy` 类
2. 实现 `generate_signals` 方法
3. 在 `StrategyFactory` 中注册策略

```python
from quant_backtest.strategies.base_strategy import BaseStrategy, Signal, Order

class MyStrategy(BaseStrategy):
    def generate_signals(self, data):
        # 实现策略逻辑
        signals = []
        # ...
        return signals
```

### 添加新数据源

在 `DataFetcher` 类中添加新的获取方法：

```python
def fetch_my_source_data(self, symbol, start_date, end_date):
    # 实现数据获取逻辑
    pass
```

## 注意事项

1. **数据质量**: 建议使用高质量的历史数据进行回测
2. **交易成本**: 默认佣金率为0.03%，可根据实际情况调整
3. **生存偏差**: 注意数据可能存在的生存偏差问题
4. **过拟合**: 避免过度优化参数，导致策略过拟合历史数据
5. **实时交易**: 此框架仅用于回测，实际交易需要考虑更多因素

## 贡献

欢迎提交Issue和Pull Request来改进这个框架！

## 许可证

MIT License
