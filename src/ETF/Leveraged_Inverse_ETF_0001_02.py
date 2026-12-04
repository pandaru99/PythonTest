import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import pykrx
import pandas as pd
import os
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

# 설정
REAL_TICKERS = {
    "레버리지": ["KRX:KOSPI200", "KRX:KOSDAQ200"],
    "인버스": ["KRX:KOSPI200", "KRX:KOSDAQ200"]
}
REAL_FUNCTION = {
    "구성종목": "get_constituents",
    "일반 OHLCV": "get_ohlcv",
    "ETF OHLCV by Date": "get_ohlcv_by_date",
    "ETF 일별 OHLCV": "get_daily_ohlcv",
    "ETF 등락률": "get_change_rate",
    "ETF 추적오차": "get_tracking_error",
    "ETF 괴리율": "get_divergence_rate",
    "ETF 월별 OHLCV": "get_monthly_ohlcv"
}

# 날짜 관련 함수
def get_recent_dates(n=60):
    today = datetime.today()
    return [(today - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(n)]

def to_business_day(date):
    while date.weekday() >= 5:  # Saturday or Sunday
        date -= timedelta(days=1)
    return date.strftime('%Y-%m-%d')

# 데이터 조회 함수
def get_portfolio_df(ticker, function, date=None):
    if function == "get_ohlcv_by_date":
        return pykrx.get_ohlcv(ticker, date=date)
    elif function == "get_daily_ohlcv":
        return pykrx.get_daily_ohlcv(ticker)
    elif function == "get_monthly_ohlcv":
        return pykrx.get_monthly_ohlcv(ticker)
    else:
        return pykrx.get_ohlcv(ticker)

# 초기 데이터 로드
def create_ui():
    root = tk.Tk()
    root.title("레버리지/인버스 + KOSPI200 ETF 조회 프로그램")

    # ETF 선택
    ttk.Label(root, text="ETF 선택").grid(row=0, column=0, padx=10, pady=10)
    etf_var = tk.StringVar()
    etf_combobox = ttk.Combobox(root, textvariable=etf_var, values=["레버리지", "인버스"])
    etf_combobox.grid(row=0, column=1, padx=10, pady=10)

    # 조회 함수 선택
    ttk.Label(root, text="조회 함수 선택").grid(row=1, column=0, padx=10, pady=10)
    function_var = tk.StringVar()
    function_combobox = ttk.Combobox(root, textvariable=function_var, values=list(REAL_FUNCTION.keys()))
    function_combobox.grid(row=1, column=1, padx=10, pady=10)

    # 날짜 선택
    ttk.Label(root, text="날짜 선택").grid(row=2, column=0, padx=10, pady=10)
    date_var = tk.StringVar()
    date_entry = ttk.Entry(root, textvariable=date_var)
    date_entry.grid(row=2, column=1, padx=10, pady=10)

    # 조회 버튼
    def on_query():
        ticker = REAL_TICKERS[etf_var.get()][0]
        function = REAL_FUNCTION[function_var.get()]
        date = date_var.get() if function == "get_ohlcv_by_date" else None
        try:
            df = get_portfolio_df(ticker, function, date)
            tree.delete(*tree.get_children())
            for index, row in df.iterrows():
                tree.insert("", "end", values=(index, row['Open'], row['High'], row['Low'], row['Close'], row['Volume']))
        except Exception as e:
            messagebox.showerror("오류", str(e))

    query_button = ttk.Button(root, text="조회", command=on_query)
    query_button.grid(row=3, column=0, columnspan=2, pady=10)

    # Treeview
    tree = ttk.Treeview(root, columns=("Date", "Open", "High", "Low", "Close", "Volume"), show="headings")
    tree.heading("Date", text="날짜")
    tree.heading("Open", text="시가")
    tree.heading("High", text="고가")
    tree.heading("Low", text="저가")
    tree.heading("Close", text="종가")
    tree.heading("Volume", text="거래량")
    tree.grid(row=4, column=0, columnspan=2, padx=10, pady=10)

    # CSV 저장 버튼
    def on_save():
        try:
            df.to_csv("output.csv", index=False)
            messagebox.showinfo("성공", "CSV 파일이 저장되었습니다.")
        except Exception as e:
            messagebox.showerror("오류", str(e))

    save_button = ttk.Button(root, text="CSV 저장", command=on_save)
    save_button.grid(row=5, column=0, columnspan=2, pady=10)

    root.mainloop()

if __name__ == "__main__":
    create_ui()