# 레버리지/인버스 + KOSPI200 ETF 조회 프로그램 (최종 업데이트 - 기간 시작일 선택 가능)
import tkinter as tk
from tkinter import ttk, messagebox
from pykrx import stock
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os
import sys

# ==================== 1. 환경 변수 로드 ====================
load_dotenv()

krx_id = os.getenv("KRX_ID")
krx_pw = os.getenv("KRX_PW")

if not krx_id or not krx_pw:
    print("❌ .env 파일에 KRX_ID와 KRX_PW를 설정해주세요!")
    sys.exit(1)

print("✅ KRX 로그인 정보 로드 완료")

REAL_TICKERS = {
    # ==================== 시장 전체 ====================
    "KOSPI": "KOSPI",
    "KOSDAQ": "KOSDAQ",
    "ALL": "ALL",

    # ==================== 인버스 2X (삼성·하이닉스) ====================
    "0193L0": "PLUS 삼성전자선물단일종목인버스2X",
    "0197X0": "SOL SK하이닉스선물단일종목인버스2X",

    # ==================== 레버리지 2X - 삼성전자 ====================
    "0193W0": "KODEX 삼성전자단일종목레버리지",
    "0195R0": "TIGER 삼성전자단일종목레버리지",
    "0193K0": "PLUS 삼성전자단일종목레버리지",
    "0192M0": "RISE 삼성전자단일종목레버리지",
    "0194N0": "KIWOOM 삼성전자선물단일종목레버리지",
    "0198B0": "1Q 삼성전자선물단일종목레버리지",
    "0194M0": "ACE 삼성전자단일종목레버리지",

    # ==================== 레버리지 2X - SK하이닉스 ====================
    "0193T0": "KODEX SK하이닉스단일종목레버리지",
    "0195S0": "TIGER SK하이닉스단일종목레버리지",
    "0197W0": "SOL SK하이닉스단일종목레버리지",
    "0192L0": "RISE SK하이닉스단일종목레버리지",
    "0194R0": "KIWOOM SK하이닉스선물단일종목레버리지",
    "0194T0": "ACE SK하이닉스단일종목레버리지",
    "0198D0": "1Q SK하이닉스선물단일종목레버리지",

    # ==================== KOSPI200 선물 레버리지 2X ====================
    "122630": "KODEX 레버리지",
    "123320": "TIGER 레버리지",
    "252400": "RISE 200선물레버리지",
    "267770": "TIGER 200선물레버리지",
    "253150": "PLUS 200선물레버리지",
    "253250": "KIWOOM 200선물레버리지",
    "304780": "HANARO 200선물레버리지",
    "152500": "ACE 레버리지",

    # ==================== KOSPI200 선물 인버스 (-1X) ====================
    "114800": "KODEX 인버스",
    "123310": "TIGER 인버스",
    "252410": "RISE 200선물인버스",
    "253240": "KIWOOM 200선물인버스",

    # ==================== KOSPI200 선물 인버스 2X ====================
    "252670": "KODEX 200선물인버스2X",
    "252710": "TIGER 200선물인버스2X",
    "253160": "PLUS 200선물인버스2X",

    # ==================== KOSPI200 현물 ETF ====================
    "069500": "KODEX 200",
    "102110": "TIGER 200",
    "148020": "RISE 200",
    "152100": "PLUS 200",
    "105190": "ACE 200",
    "069660": "KIWOOM 200",
    "293180": "HANARO 200",

    # TR 버전
    "278530": "KODEX 200TR",
    "310960": "TIGER 200TR",
    "361580": "RISE 200TR",
    "332500": "ACE 200TR",
    "332930": "HANARO 200TR",
}

# 요청하신 4개 항목만
REAL_FUNCTION = {
    "000001": "투자자별 거래량 (get_market_trading_volume_by_investor)",
    "000002": "공매도 현황 (get_shorting_status_by_date)",
    "000003": "시가총액 순위 (get_market_cap_rank)",
    "000004": "공매도 거래량 Top50 (get_shorting_volume_top50)",
}

ticker = "0197X0"
funcNM = "000001"   # 기본값: 투자자별 거래량

# ==================== 날짜 관련 함수 ====================
def get_recent_dates(days: int = 60) -> list:
    dates = []
    today = datetime.now()
    for i in range(days):
        d = today - timedelta(days=i)
        dates.append(d.strftime("%Y%m%d"))
    return dates

def to_business_day(date_str: str) -> str:
    return stock.get_nearest_business_day_in_a_week(date_str)

calendar_dates = get_recent_dates(60)
query_date = to_business_day(datetime.now().strftime("%Y%m%d"))

# 기본 시작일 = 종료일 기준 30일 전
default_start = (datetime.strptime(query_date, "%Y%m%d") - timedelta(days=30)).strftime("%Y%m%d")
default_start = to_business_day(default_start)

print(f"초기 조회일 (직전 영업일): {query_date}")
print(f"기본 시작일: {default_start}")

# ==================== 데이터 조회 함수 ====================
def get_portfolio_df(selected_ticker: str, start_date: str, end_date: str, selected_func: str) -> tuple:
    safe_end = to_business_day(end_date)
    safe_start = to_business_day(start_date)
    
    # 시작일이 종료일보다 늦으면 자동 보정
    if safe_start > safe_end:
        safe_start = (datetime.strptime(safe_end, "%Y%m%d") - timedelta(days=30)).strftime("%Y%m%d")
        safe_start = to_business_day(safe_start)
    
    is_market = selected_ticker in ["KOSPI", "KOSDAQ", "ALL"]
    
    try:
        df = None
        
        match selected_func:
            # 1. 투자자별 거래량 (기간) - 시장/종목 모두 지원
            case "000001":
                if is_market:
                    df = stock.get_market_trading_volume_by_investor(
                        safe_start, safe_end, selected_ticker, etf=True
                    )
                else:
                    df = stock.get_market_trading_volume_by_investor(
                        safe_start, safe_end, selected_ticker
                    )
                df = df.reset_index()

            # 2. 공매도 현황 (기간) - 개별 종목만 지원
            case "000002":
                if is_market:
                    raise ValueError(
                        "공매도 현황(get_shorting_status_by_date)은 개별 종목 티커만 지원합니다.\n"
                        "KOSPI/KOSDAQ/ALL을 선택하면 조회할 수 없습니다.\n"
                        "구체적인 ETF/주식 티커를 선택해주세요."
                    )
                df = stock.get_shorting_status_by_date(safe_start, safe_end, selected_ticker)
                df = df.reset_index()

            # 3. 시가총액 순위 (단일 날짜) + 종목명
            case "000003":
                market = selected_ticker if is_market else "ALL"
                df = stock.get_market_cap_by_ticker(safe_end, market=market)
                df = df.reset_index()
                
                if df.columns[0] != "티커":
                    df = df.rename(columns={df.columns[0]: "티커"})
                
                df["종목명"] = df["티커"].apply(lambda x: stock.get_market_ticker_name(x))
                
                cols = list(df.columns)
                cols.insert(1, cols.pop(cols.index("종목명")))
                df = df[cols]

            # 4. 공매도 거래량 Top50 (단일 날짜) + 종목명
            case "000004":
                market = selected_ticker if is_market and selected_ticker != "ALL" else "KOSPI"
                df = stock.get_shorting_volume_top50(safe_end, market=market)
                df = df.reset_index()
                
                if df.columns[0] != "티커":
                    df = df.rename(columns={df.columns[0]: "티커"})
                
                df["종목명"] = df["티커"].apply(lambda x: stock.get_market_ticker_name(x))
                
                cols = list(df.columns)
                cols.insert(1, cols.pop(cols.index("종목명")))
                df = df[cols]

            case _:
                print(f"⚠️ 알 수 없는 함수 코드 '{selected_func}' → 투자자별 거래량으로 조회")
                df = stock.get_market_trading_volume_by_investor(safe_start, safe_end, "KOSPI", etf=True)
                df = df.reset_index()
        
        if df is None or df.empty:
            raise ValueError(f"함수 '{selected_func}' / 기간 {safe_start}~{safe_end} 데이터 없음")
        
        return df, safe_start, safe_end
    
    except Exception as e:
        raise ValueError(f"조회 실패 (시작={safe_start}, 종료={safe_end}, 함수={selected_func}): {e}")


# ==================== 초기 데이터 로드 ====================
try:
    all_etfs = stock.get_etf_ticker_list(query_date)
    single_stock_lev_inv = []

    print("\n=== 레버리지·인버스 단일종목 ETF 목록 검색 중... ===")
    for t in all_etfs:
        try:
            name = stock.get_etf_ticker_name(t)
            if (("단일종목" in name or "선물단일종목" in name) and 
                ("레버리지" in name or "인버스" in name)):
                single_stock_lev_inv.append((t, name))
                print(f"  ✓ {t} : {name}")
        except:
            continue

    if not single_stock_lev_inv:
        print("⚠️ 자동 필터링 결과 없음 → 실제 티커 목록 사용")
        single_stock_lev_inv = [(code, name) for code, name in REAL_TICKERS.items()]

    etf_list = [(code, name) for code, name in REAL_TICKERS.items()]

    ticker_name = REAL_TICKERS.get(ticker, stock.get_etf_ticker_name(ticker))
    df, start_date, end_date = get_portfolio_df(ticker, default_start, query_date, funcNM)
    
    print(f"\n선택된 ETF: {ticker} ({ticker_name})")
    print(f"실제 조회 기간: {start_date} ~ {end_date}")
    print(f"=== 데이터 (총 {len(df)}개) ===")
    print(df.head(8))

except Exception as e:
    print(f"❌ 초기 오류: {e}")
    sys.exit(1)


# ==================== Tkinter UI ====================
def create_ui(initial_df: pd.DataFrame, etf_list: list, date_list: list):
    root = tk.Tk()
    root.title(f"{REAL_FUNCTION[funcNM]} - 데이터 조회")
    root.geometry("1400x900")

    # ----- 상단 정보 -----
    info_frame = ttk.Frame(root, padding="10")
    info_frame.pack(fill="x")

    title_label = ttk.Label(info_frame, text=f"함수: {REAL_FUNCTION[funcNM]}",
                            font=("나눔고딕", 13, "bold"))
    title_label.pack(anchor="w")

    date_label = ttk.Label(info_frame, 
                           text=f"조회 기간: {start_date} ~ {end_date}",
                           foreground="darkblue")
    date_label.pack(anchor="w")

    guide_label = ttk.Label(info_frame, 
                            text="※ 기간 함수(투자자별 거래량, 공매도 현황)는 시작일~종료일 사용 / 단일 날짜 함수는 종료일만 사용",
                            foreground="blue")
    guide_label.pack(anchor="w")

    # ----- 선택 영역 -----
    select_frame = ttk.Frame(root, padding="8")
    select_frame.pack(fill="x")

    # 1. ETF 콤보박스 (참고용)
    ttk.Label(select_frame, text="① 지수 선택:").grid(row=0, column=0, sticky="w", padx=5)
    etf_names = [f"{t} | {n}" for t, n in etf_list]
    combo_etf = ttk.Combobox(select_frame, values=etf_names, width=80, state="readonly")
    combo_etf.grid(row=0, column=1, columnspan=3, padx=5, sticky="w")
    
    for i, (t, n) in enumerate(etf_list):
        if t == ticker:
            combo_etf.current(i)
            break
    else:
        if etf_names:
            combo_etf.current(0)

    # 2. 함수 선택
    ttk.Label(select_frame, text="② 조회 함수:").grid(row=1, column=0, sticky="w", padx=5, pady=3)
    func_names = [f"{code} | {desc}" for code, desc in REAL_FUNCTION.items()]
    combo_func = ttk.Combobox(select_frame, values=func_names, width=80, state="readonly")
    combo_func.grid(row=1, column=1, columnspan=3, padx=5, sticky="w", pady=3)
    
    for i, code in enumerate(REAL_FUNCTION.keys()):
        if code == funcNM:
            combo_func.current(i)
            break
    else:
        combo_func.current(0)

    # 3. 시작일 선택
    ttk.Label(select_frame, text="③ 시작일:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
    combo_start = ttk.Combobox(select_frame, values=date_list, width=15, state="readonly")
    combo_start.grid(row=2, column=1, sticky="w", padx=5, pady=5)
    combo_start.set(start_date)

    # 4. 종료일 선택
    ttk.Label(select_frame, text="④ 종료일:").grid(row=2, column=2, sticky="w", padx=15, pady=5)
    combo_end = ttk.Combobox(select_frame, values=date_list, width=15, state="readonly")
    combo_end.grid(row=2, column=3, sticky="w", padx=5, pady=5)
    combo_end.set(end_date)

    applied_label = ttk.Label(select_frame, text=f"→ 적용 기간: {start_date} ~ {end_date}", foreground="green")
    applied_label.grid(row=3, column=1, columnspan=3, sticky="w", padx=5, pady=3)

    # ----- Treeview -----
    tree_frame = ttk.Frame(root)
    tree_frame.pack(fill="both", expand=True, padx=10, pady=5)

    tree = ttk.Treeview(tree_frame, show="headings", height=26)
    
    scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    def populate_tree(df: pd.DataFrame):
        for item in tree.get_children():
            tree.delete(item)
        
        new_columns = list(df.columns)
        tree["columns"] = new_columns
        
        for col in tree["columns"]:
            tree.heading(col, text="")
            tree.column(col, width=0)
        
        for col in new_columns:
            tree.heading(col, text=col)
            
            if col in ["티커", "종목명", "구성종목명", "날짜", "투자자", "구분"]:
                tree.column(col, width=140, anchor="center")
            elif col in ["계약수", "비중", "NAV", "괴리율"]:
                tree.column(col, width=100, anchor="e")
            elif col in ["시가", "고가", "저가", "종가", "거래량", "거래대금", "기초지수", "금액", "시가총액"]:
                tree.column(col, width=110, anchor="e")
            else:
                tree.column(col, width=120, anchor="e")
        
        for _, row in df.iterrows():
            values = [row[col] for col in new_columns]
            tree.insert("", tk.END, values=values)

    populate_tree(initial_df)

    current = {
        "df": initial_df,
        "ticker": ticker,
        "funcNM": funcNM,
        "name": ticker_name,
        "start": start_date,
        "end": end_date
    }

    def reload_data(new_ticker=None, new_start=None, new_end=None, new_func=None):
        if new_ticker is None:
            new_ticker = current["ticker"]
        if new_start is None:
            new_start = current["start"]
        if new_end is None:
            new_end = current["end"]
        if new_func is None:
            new_func = current["funcNM"]

        try:
            title_label.config(text=f"조회 중... ({REAL_FUNCTION.get(new_func, new_func)})")
            root.update()

            new_df, safe_start, safe_end = get_portfolio_df(new_ticker, new_start, new_end, new_func)
            new_name = REAL_TICKERS.get(new_ticker, stock.get_etf_ticker_name(new_ticker))

            populate_tree(new_df)
            
            title_label.config(text=f"함수: {REAL_FUNCTION.get(new_func, new_func)}")
            date_label.config(text=f"조회 기간: {safe_start} ~ {safe_end}")
            applied_label.config(text=f"→ 적용 기간: {safe_start} ~ {safe_end}")
            root.title(f"{REAL_FUNCTION.get(new_func, new_func)} - {safe_start} ~ {safe_end}")

            combo_start.set(safe_start)
            combo_end.set(safe_end)

            current["df"] = new_df
            current["ticker"] = new_ticker
            current["funcNM"] = new_func
            current["name"] = new_name
            current["start"] = safe_start
            current["end"] = safe_end

            print(f"✅ 조회 완료 → 함수: {new_func} | 기간: {safe_start} ~ {safe_end} | 항목수: {len(new_df)}")
            print("컬럼:", list(new_df.columns))

        except Exception as e:
            messagebox.showerror("조회 오류", str(e))
            title_label.config(text=f"함수: {REAL_FUNCTION.get(current['funcNM'], current['funcNM'])}")

    def on_etf_select(event=None):
        selected = combo_etf.get()
        if selected:
            new_ticker = selected.split(" | ")[0].strip()
            if new_ticker != current["ticker"]:
                reload_data(new_ticker=new_ticker)

    def on_func_select(event=None):
        selected = combo_func.get()
        if selected:
            new_func = selected.split(" | ")[0].strip()
            if new_func != current["funcNM"]:
                reload_data(new_func=new_func)

    def on_start_select(event=None):
        selected_start = combo_start.get()
        if selected_start:
            reload_data(new_start=selected_start, new_end=combo_end.get())

    def on_end_select(event=None):
        selected_end = combo_end.get()
        if selected_end:
            reload_data(new_start=combo_start.get(), new_end=selected_end)

    combo_etf.bind("<<ComboboxSelected>>", on_etf_select)
    combo_func.bind("<<ComboboxSelected>>", on_func_select)
    combo_start.bind("<<ComboboxSelected>>", on_start_select)
    combo_end.bind("<<ComboboxSelected>>", on_end_select)

    # ----- 하단 버튼 -----
    btn_frame = ttk.Frame(root)
    btn_frame.pack(pady=10)

    def save_to_csv():
        fname = f"{current['funcNM']}_{current['start']}_{current['end']}.csv"
        current["df"].to_csv(fname, encoding="utf-8-sig", index=False)
        print(f"✅ 저장 완료: {fname}")
        messagebox.showinfo("저장 완료", f"파일이 저장되었습니다.\n{fname}")

    ttk.Button(btn_frame, text="CSV로 저장", command=save_to_csv).pack(side="left", padx=8)
    ttk.Button(btn_frame, text="닫기", command=root.destroy).pack(side="left", padx=8)

    root.mainloop()


if __name__ == "__main__":
    create_ui(df, etf_list, calendar_dates)