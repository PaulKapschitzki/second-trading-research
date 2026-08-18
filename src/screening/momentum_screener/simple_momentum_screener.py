import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os

def get_nasdaq_tickers():
    """
    获取纳斯达克股票代码列表
    """
    # 简化版股票列表
    nasdaq_tickers = [
        "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "META", "NVDA", "NFLX"
    ]
    return nasdaq_tickers

def calculate_returns(ticker_data):
    """
    计算回报率
    """
    if ticker_data is None or len(ticker_data) < 2:
        return 0
    
    # 检查是否有足够的数据点
    if 'Close' not in ticker_data.columns or ticker_data['Close'].empty:
        return 0
        
    start_price = ticker_data['Close'].iloc[0]
    end_price = ticker_data['Close'].iloc[-1]
    
    if start_price == 0 or pd.isna(start_price) or pd.isna(end_price):
        return 0
    
    return float((end_price - start_price) / start_price)

def run_momentum_screen(date):
    """
    运行动量筛选器
    
    参数:
    date: 筛选日期 (YYYY-MM-DD格式)
    """
    print(f"开始动量筛选，日期: {date}")
    
    # 获取纳斯达克股票代码
    tickers = get_nasdaq_tickers()
    print(f"筛选股票总数: {len(tickers)}")
    
    # 计算筛选的开始和结束日期
    end_date = datetime.strptime(date, '%Y-%m-%d')
    start_date = end_date - timedelta(days=30)  # 使用30天的数据
    
    # 存储结果
    results = []
    
    # 下载所有股票数据
    for ticker in tickers:
        try:
            print(f"正在处理 {ticker}...")
            # 下载数据
            data = yf.download(ticker, start=start_date.strftime('%Y-%m-%d'), end=end_date.strftime('%Y-%m-%d'))
            
            if data is None or len(data) == 0:
                print(f"无法获取 {ticker} 的数据，跳过")
                continue
                
            # 检查是否有Close列
            if 'Close' not in data.columns:
                print(f"{ticker} 数据中没有Close列，跳过")
                continue
            
            # 计算回报率
            returns = calculate_returns(data)
            
            results.append({
                'Ticker': ticker,
                'Momentum_Score': returns,
                'Return': returns
            })
            print(f"{ticker} 处理完成，回报率: {returns:.4f}")
            
        except Exception as e:
            print(f"处理 {ticker} 时出错: {e}")
            continue
    
    # 按动量得分排序并选择前5名
    if len(results) == 0:
        print("没有有效的筛选结果")
        return []
    
    results_df = pd.DataFrame(results)
    top_5 = results_df.sort_values('Momentum_Score', ascending=False).head(5)
    
    return top_5

def format_results_for_telegram(results_df):
    """
    将结果格式化为适合Telegram消息的表格
    """
    if results_df is None or len(results_df) == 0:
        return "没有筛选结果"
    
    # 创建表格标题
    header = f"{'排名':<4} {'股票':<6} {'动量得分':<10} {'回报率':<10}"
    separator = "-" * len(header)
    
    # 创建表格行
    rows = [header, separator]
    for i, (_, row) in enumerate(results_df.iterrows(), 1):
        row_str = f"{i:<4} {row['Ticker']:<6} {row['Momentum_Score']:<10.4f} {row['Return']:<10.4f}"
        rows.append(row_str)
    
    return "\n".join(rows)

if __name__ == "__main__":
    # 获取今天日期作为筛选日期（或使用指定日期）
    # 这里我们使用7月份的最后一天作为示例
    screen_date = "2026-07-31"
    
    # 运行动量筛选
    results = run_momentum_screen(screen_date)
    
    # 格式化结果用于Telegram
    if results is not None and len(results) > 0:
        telegram_message = format_results_for_telegram(results)
        print("\nTelegram消息结果:")
        print(telegram_message)
        
        # 保存结果
        results_dir = "/root/swing-trading-infrastructure/src/screening/results"
        os.makedirs(results_dir, exist_ok=True)
        
        # 保存为JSON
        filename = f"momentum_screen_{screen_date}.json"
        filepath = os.path.join(results_dir, filename)
        
        # 检查results是否为DataFrame
        if isinstance(results, pd.DataFrame):
            with open(filepath, 'w') as f:
                json.dump(results.to_dict('records'), f)
        else:
            # 如果results是列表，转换为DataFrame
            results_df = pd.DataFrame(results)
            with open(filepath, 'w') as f:
                json.dump(results_df.to_dict('records'), f)
        print(f"\n结果已保存到: {filepath}")
        
        # 保存Telegram消息到文件
        message_file = f"/root/swing-trading-infrastructure/src/screening/results/telegram_message_{screen_date}.txt"
        with open(message_file, 'w') as f:
            f.write(telegram_message)
        print(f"\nTelegram消息已保存到: {message_file}")
    else:
        print("没有有效的筛选结果")