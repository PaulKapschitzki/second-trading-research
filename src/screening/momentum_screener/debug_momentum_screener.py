import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import json
import os

def debug_momentum_screen():
    """
    调试版动量筛选器
    """
    print("开始调试版动量筛选...")
    
    # 简化的股票列表
    tickers = ["AAPL", "MSFT"]
    
    # 为每个股票计算简单的回报率
    for ticker in tickers:
        try:
            print(f"\n处理 {ticker}...")
            # 获取最近30天的数据
            end_date = datetime.now()
            start_date = end_date - timedelta(days=30)
            
            # 下载数据
            data = yf.download(ticker, start=start_date, end=end_date)
            
            print(f"数据类型: {type(data)}")
            print(f"数据长度: {len(data)}")
            
            if data is not None and len(data) > 0:
                print(f"列名: {data.columns.tolist()}")
                
                if 'Close' in data.columns:
                    close_data = data['Close']
                    print(f"Close列类型: {type(close_data)}")
                    print(f"Close列长度: {len(close_data)}")
                    
                    if len(close_data) > 0:
                        print(f"第一个Close值: {close_data.iloc[0]} (类型: {type(close_data.iloc[0])})")
                        print(f"最后一个Close值: {close_data.iloc[-1]} (类型: {type(close_data.iloc[-1])})")
                        
                        # 尝试获取数值
                        first_price = float(close_data.iloc[0])
                        last_price = float(close_data.iloc[-1])
                        
                        print(f"第一个价格 (float): {first_price}")
                        print(f"最后一个价格 (float): {last_price}")
                        
                        if first_price != 0:
                            returns = (last_price - first_price) / first_price
                            print(f"回报率: {returns:.4f} ({returns*100:.2f}%)")
                        else:
                            print("起始价格为0")
                    else:
                        print("Close数据为空")
                else:
                    print("没有Close列")
            else:
                print("数据为空或无效")
                
        except Exception as e:
            print(f"处理 {ticker} 时出错: {str(e)}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    # 运行调试版动量筛选
    debug_momentum_screen()