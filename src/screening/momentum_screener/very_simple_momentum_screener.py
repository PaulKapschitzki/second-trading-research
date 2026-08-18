import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import json
import os

def simple_momentum_screen():
    """
    简化版动量筛选器
    """
    print("开始简化版动量筛选...")
    
    # 简化的股票列表
    tickers = ["AAPL", "MSFT", "GOOGL", "AMZN"]
    
    # 存储结果
    results = []
    
    # 为每个股票计算简单的回报率
    for ticker in tickers:
        try:
            print(f"处理 {ticker}...")
            # 获取最近30天的数据
            end_date = datetime.now()
            start_date = end_date - timedelta(days=30)
            
            # 下载数据
            data = yf.download(ticker, start=start_date, end=end_date)
            
            # 检查数据是否有效
            if data is not None and len(data) > 0 and 'Close' in data.columns:
                # 计算简单回报率
                close_prices = data['Close']
                if len(close_prices) > 1:
                    start_price = float(close_prices.iloc[0])
                    end_price = float(close_prices.iloc[-1])
                    
                    if start_price != 0:
                        returns = (end_price - start_price) / start_price
                        results.append({
                            'Ticker': ticker,
                            'Momentum_Score': returns,
                            'Return': f"{returns:.4f}"
                        })
                        print(f"{ticker}: 回报率 = {returns:.4f}")
                    else:
                        print(f"{ticker}: 起始价格为0，跳过")
                else:
                    print(f"{ticker}: 数据不足，跳过")
            else:
                print(f"{ticker}: 无法获取有效数据，跳过")
        except Exception as e:
            print(f"处理 {ticker} 时出错: {str(e)}")
            continue
    
    # 排序并显示结果
    if results:
        # 按回报率排序
        results.sort(key=lambda x: x['Momentum_Score'], reverse=True)
        
        print("\n--- 筛选结果 ---")
        print(f"{'排名':<4} {'股票':<6} {'动量得分':<10}")
        print("-" * 25)
        for i, result in enumerate(results, 1):
            print(f"{i:<4} {result['Ticker']:<6} {result['Momentum_Score']:<10.4f}")
        
        # 保存结果
        save_results(results)
        return results
    else:
        print("没有有效的筛选结果")
        return []

def save_results(results):
    """
    保存结果到文件
    """
    try:
        # 创建结果目录
        results_dir = "/root/swing-trading-infrastructure/src/screening/results"
        os.makedirs(results_dir, exist_ok=True)
        
        # 保存为JSON
        screen_date = datetime.now().strftime('%Y-%m-%d')
        filename = f"momentum_screen_{screen_date}.json"
        filepath = os.path.join(results_dir, filename)
        
        with open(filepath, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n结果已保存到: {filepath}")
        
        # 创建Telegram格式的消息
        telegram_message = "动量筛选结果:\n"
        telegram_message += f"{'排名':<4} {'股票':<6} {'动量得分':<10}\n"
        telegram_message += "-" * 25 + "\n"
        for i, result in enumerate(results, 1):
            telegram_message += f"{i:<4} {result['Ticker']:<6} {result['Momentum_Score']:<10.4f}\n"
        
        # 保存Telegram消息
        message_file = f"/root/swing-trading-infrastructure/src/screening/results/telegram_message_{screen_date}.txt"
        with open(message_file, 'w') as f:
            f.write(telegram_message)
        print(f"Telegram消息已保存到: {message_file}")
        
    except Exception as e:
        print(f"保存结果时出错: {str(e)}")

if __name__ == "__main__":
    # 运行简化版动量筛选
    results = simple_momentum_screen()
    
    if results:
        print(f"\n筛选完成，共 {len(results)} 只股票")
    else:
        print("筛选完成，但没有有效结果")