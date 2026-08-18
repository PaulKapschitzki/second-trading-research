import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import json
import os

def momentum_screen_for_july():
    """
    为7月份运行的动量筛选器
    """
    print("开始7月份动量筛选...")
    
    # 纳斯达克股票列表
    tickers = [
        "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "META", "NVDA", "NFLX", 
        "PYPL", "ADBE", "INTC", "QCOM", "CSCO", "VRTX", "AVGO", "TXN",
        "SBUX", "MDLZ", "COST", "GILD", "ATVI", "ROST", "BIIB", "ADP",
        "TMUS", "CHTR", "SPLK", "NTES", "CTAS", "KLAC", "LRCX", "SNPS"
    ]
    
    # 设置筛选日期为7月最后一个交易日
    screen_date = "2026-07-31"
    end_date = datetime.strptime(screen_date, '%Y-%m-%d')
    start_date = end_date - timedelta(days=30)  # 30天回报率
    
    # 存储结果
    results = []
    
    # 下载所有股票数据
    try:
        print("下载股票数据...")
        # 下载数据
        data = yf.download(tickers, start=start_date, end=end_date)
        
        if data is not None and len(data) > 0 and 'Close' in data.columns:
            print("数据下载完成，开始计算回报率...")
            
            # 遍历每个股票
            for ticker in tickers:
                try:
                    # 检查该股票是否有数据
                    if ticker in data['Close'].columns:
                        close_prices = data['Close'][ticker]
                        
                        # 获取第一个和最后一个价格
                        clean_prices = close_prices.dropna() if hasattr(close_prices, 'dropna') else close_prices
                        if len(clean_prices) > 0:
                            first_price = float(clean_prices.iloc[0])
                            last_price = float(clean_prices.iloc[-1])
                            
                            if first_price != 0:
                                returns = (last_price - first_price) / first_price
                                results.append({
                                    'Ticker': ticker,
                                    'Momentum_Score': round(returns, 4),
                                    'Return_Percent': f"{returns*100:.2f}%"
                                })
                                print(f"{ticker}: 回报率 = {returns*100:.2f}%")
                            else:
                                print(f"{ticker}: 起始价格为0，跳过")
                        else:
                            print(f"{ticker}: 价格数据不足，跳过")
                    else:
                        print(f"{ticker}: 没有数据，跳过")
                except Exception as e:
                    print(f"处理 {ticker} 时出错: {str(e)}")
                    continue
        else:
            print("无法获取有效数据")
            return []
            
    except Exception as e:
        print(f"下载数据时出错: {str(e)}")
        return []
    
    # 排序并显示结果
    if results:
        # 按回报率排序
        results.sort(key=lambda x: x['Momentum_Score'], reverse=True)
        
        # 选择前5名
        top_5 = results[:5]
        
        print(f"\n--- 7月份动量筛选结果 (前5名) ---")
        print(f"{'排名':<4} {'股票':<6} {'动量得分':<10} {'回报率':<10}")
        print("-" * 35)
        for i, result in enumerate(top_5, 1):
            print(f"{i:<4} {result['Ticker']:<6} {result['Momentum_Score']:<10.4f} {result['Return_Percent']:<10}")
        
        # 保存结果
        save_results_for_july(top_5, screen_date)
        return top_5
    else:
        print("没有有效的筛选结果")
        return []

def save_results_for_july(results, screen_date):
    """
    保存7月份结果到文件
    """
    try:
        # 创建结果目录
        results_dir = "/root/swing-trading-infrastructure/src/screening/results"
        os.makedirs(results_dir, exist_ok=True)
        
        # 保存为JSON
        filename = f"momentum_screen_{screen_date}.json"
        filepath = os.path.join(results_dir, filename)
        
        with open(filepath, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n结果已保存到: {filepath}")
        
        # 创建Telegram格式的消息
        telegram_message = f"7月份动量筛选结果 (前5名):\n"
        telegram_message += f"{'排名':<4} {'股票':<6} {'动量得分':<10} {'回报率':<10}\n"
        telegram_message += "-" * 35 + "\n"
        for i, result in enumerate(results, 1):
            telegram_message += f"{i:<4} {result['Ticker']:<6} {result['Momentum_Score']:<10.4f} {result['Return_Percent']:<10}\n"
        
        # 保存Telegram消息
        message_file = f"/root/swing-trading-infrastructure/src/screening/results/telegram_message_{screen_date}.txt"
        with open(message_file, 'w') as f:
            f.write(telegram_message)
        print(f"Telegram消息已保存到: {message_file}")
        
    except Exception as e:
        print(f"保存结果时出错: {str(e)}")

if __name__ == "__main__":
    # 运行7月份动量筛选
    results = momentum_screen_for_july()
    
    if results:
        print(f"\n7月份筛选完成，共 {len(results)} 只股票")
    else:
        print("7月份筛选完成，但没有有效结果")