import tkinter as tk
from tkinter import ttk, messagebox, filedialog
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
    print("⚠️ .env 파일에 KRX_ID / KRX_PW가 없습니다. (대부분 조회는 가능)")
print("✅ 환경 설정 완료")

# ==================== 2. 설정 ====================
REAL_TICKERS = {
    "005930": "삼성전자",
    "000660": "SK하이닉스",
    "005935": "삼성전자우",
    "402340": "SK스퀘어",
    "009150": "삼성전기",
    "373220": "LG에너지솔루션",
    "005380": "현대차",
    "207940": "삼성바이오로직스",
    "032830": "삼성생명",
    "012450": "한화에어로스페이스",
    "105560": "KB금융",
    "028260": "삼성물산",
    "000270": "기아",
    "329180": "HD현대중공업",
    "034020": "두산에너빌리티",
    "055550": "신한지주",
    "068270": "셀트리온",
    "012330": "현대모비스",
    "034730": "SK",
    "006400": "삼성SDI",
    "086790": "하나금융지주",
    "035420": "NAVER",
    "066570": "LG전자",
    "010120": "LS ELECTRIC",
    "267260": "HD현대일렉트릭",
    "000810": "삼성화재",
    "042660": "한화오션",
    "298040": "효성중공업",
    "009540": "HD한국조선해양",
    "005490": "POSCO홀딩스",
    "010130": "고려아연",
    "316140": "우리금융지주",
    "015760": "한국전력",
    "042700": "한미반도체",
    "096770": "SK이노베이션",
    "006800": "미래에셋증권",
    "000150": "두산",
    "011200": "HMM",
    "138040": "메리츠금융지주",
    "051910": "LG화학",
    "010140": "삼성중공업",
    "017670": "SK텔레콤",
    "033780": "KT&G",
    "018260": "삼성에스디에스",
    "267250": "HD현대",
    "035720": "카카오",
    "079550": "LIG디펜스앤에어로스페이스",
    "003550": "LG",
    "024110": "기업은행",
    "064350": "현대로템",
    "010950": "S-Oil",
    "086280": "현대글로비스",
    "011070": "LG이노텍",
    "272210": "한화시스템",
    "003670": "포스코퓨처엠",
    "047810": "한국항공우주",
    "030200": "KT",
    "000720": "현대건설",
    "086520": "에코프로",
    "307950": "현대오토에버",
    "247540": "에코프로비엠",
    "071050": "한국금융지주",
    "259960": "크래프톤",
    "005940": "NH투자증권",
    "006260": "LS",
    "005830": "DB손해보험",
    "323410": "카카오뱅크",
    "047050": "포스코인터내셔널",
    "003490": "대한항공",
    "028050": "삼성E&A",
}

REAL_FUNCTION = {
    "000001": "전종목 티커 리스트 (get_market_ticker_list)",
    "000002": "종목명 조회 (get_market_ticker_name)",
    "000003": "OHLCV (get_market_ohlcv)",
    "000004": "가격 변동 (get_market_price_change)",
    "000005": "펀더멘털 PER/PBR (get_market_fundamental)",
    "000006": "시가총액 (get_market_cap)",
    "000007": "외국인 한도소진률 (get_exhaustion_rates_of_foreign_investment)",
}

# 초기값
ticker = "005930"
funcNM = "000003"

# ==================== 날짜 관련 함수 ====================
def get_recent_dates(days: int = 90) -> list:
    dates = []
    today = datetime.now()
    for i in range(days):
        d = today - timedelta(days=i)
        dates.append(d.strftime("%Y%m%d"))
    return dates

def to_business_day(date_str: str) -> str:
    try:
        return stock.get_nearest_business_day_in_a_week(date_str)
    except:
        return date_str

calendar_dates = get_recent_dates(90)
query_date = to_business_day(datetime.now().strftime("%Y%m%d"))
print(f"초기 조회일 (직전 영업일): {query_date}")

# ==================== 데이터 조회 함수 ====================
def get_portfolio_df(selected_ticker: str, selected_date: str, selected_func: str) -> tuple:
    safe_date = to_business_day(selected_date)
    start_dt = datetime.strptime(safe_date, "%Y%m%d") - timedelta(days=40)
    start_date = start_dt.strftime("%Y%m%d")

    try:
        df = None

        match selected_func:
            case "000001":
                tickers = stock.get_market_ticker_list(safe_date, market="ALL")
                df = pd.DataFrame({"티커": tickers})
                df["종목명"] = df["티커"].apply(lambda x: stock.get_market_ticker_name(x))

            case "000002":
                name = stock.get_market_ticker_name(selected_ticker)
                df = pd.DataFrame({"티커": [selected_ticker], "종목명": [name]})

            case "000003":
                df = stock.get_market_ohlcv(start_date, safe_date, selected_ticker)
                if df is None or df.empty:
                    df = stock.get_market_ohlcv(safe_date, safe_date, selected_ticker)
                df = df.reset_index()
                if len(df.columns) > 0:
                    df = df.rename(columns={df.columns[0]: "날짜"})

            case "000004":
                df = stock.get_market_price_change(start_date, safe_date, market="ALL")
                if selected_ticker in df.index:
                    df = df.loc[[selected_ticker]].reset_index()
                else:
                    df = df.reset_index()
                df = df.rename(columns={df.columns[0]: "티커"})

            case "000005":
                df = stock.get_market_fundamental(start_date, safe_date, selected_ticker)
                if df is None or df.empty:
                    df = stock.get_market_fundamental(safe_date, safe_date, selected_ticker)
                df = df.reset_index()
                if len(df.columns) > 0:
                    df = df.rename(columns={df.columns[0]: "날짜"})

            case "000006":
                df = stock.get_market_cap(start_date, safe_date, selected_ticker)
                if df is None or df.empty:
                    df = stock.get_market_cap(safe_date, safe_date, selected_ticker)
                df = df.reset_index()
                if len(df.columns) > 0:
                    df = df.rename(columns={df.columns[0]: "날짜"})

            case "000007":
                df = stock.get_exhaustion_rates_of_foreign_investment(safe_date, market="ALL")
                if selected_ticker in df.index:
                    df = df.loc[[selected_ticker]].reset_index()
                else:
                    df = df.reset_index()
                df = df.rename(columns={df.columns[0]: "티커"})

            case _:
                df = stock.get_market_ohlcv(start_date, safe_date, selected_ticker)
                df = df.reset_index()
                if len(df.columns) > 0:
                    df = df.rename(columns={df.columns[0]: "날짜"})

        if df is None or df.empty:
            raise ValueError("데이터가 없습니다.")

        return df, safe_date

    except Exception as e:
        raise ValueError(f"조회 실패: {e}")


# ==================== 초기 데이터 로드 ====================
try:
    etf_list = [(code, name) for code, name in REAL_TICKERS.items()]
    ticker_name = REAL_TICKERS.get(ticker, stock.get_market_ticker_name(ticker))
    df, query_date = get_portfolio_df(ticker, query_date, funcNM)
    print(f"\n선택된 종목: {ticker} ({ticker_name})")
    print(f"실제 조회 영업일: {query_date}")
    print(f"=== 데이터 (총 {len(df)}행) ===")
    print(df.head(3))
except Exception as e:
    print(f"❌ 초기 오류: {e}")
    df = pd.DataFrame({"메시지": ["초기 데이터 로드 실패"]})
    ticker_name = "삼성전자"


# ==================== Tkinter UI ====================
def create_ui(initial_df: pd.DataFrame, etf_list: list, date_list: list):
    root = tk.Tk()
    root.title(f"주식 데이터 조회 프로그램  |  {ticker} ({ticker_name})")
    root.geometry("1450x920")
    root.minsize(1200, 750)

    # ===== 상단 제목 =====
    top_frame = ttk.Frame(root, padding=(12, 8))
    top_frame.pack(fill="x")

    title_label = ttk.Label(
        top_frame,
        text=f"현재 종목 : {ticker}  ({ticker_name})",
        font=("맑은 고딕", 15, "bold")
    )
    title_label.pack(side="left")

    info_label = ttk.Label(
        top_frame,
        text=f"조회 영업일 : {query_date}",
        font=("맑은 고딕", 11)
    )
    info_label.pack(side="right")

    # ===== 조회 조건 영역 =====
    select_frame = ttk.LabelFrame(root, text=" 조회 조건 ", padding=12)
    select_frame.pack(fill="x", padx=12, pady=6)

    # 종목
    ttk.Label(select_frame, text="종목", font=("맑은 고딕", 10)).grid(row=0, column=0, sticky="w", padx=(0, 6))
    ticker_var = tk.StringVar()
    ticker_combo = ttk.Combobox(select_frame, textvariable=ticker_var, width=42, state="readonly", font=("맑은 고딕", 10))
    ticker_combo['values'] = [f"{code}  -  {name}" for code, name in etf_list]
    # 초기값 정확히 맞추기
    for i, (code, name) in enumerate(etf_list):
        if code == ticker:
            ticker_combo.current(i)
            break
    else:
        ticker_combo.current(0)
    ticker_combo.grid(row=0, column=1, padx=6, pady=4)

    # 조회 기능
    ttk.Label(select_frame, text="조회 기능", font=("맑은 고딕", 10)).grid(row=0, column=2, sticky="w", padx=(20, 6))
    func_var = tk.StringVar()
    func_combo = ttk.Combobox(select_frame, textvariable=func_var, width=48, state="readonly", font=("맑은 고딕", 10))
    func_combo['values'] = [f"{code}  -  {desc}" for code, desc in REAL_FUNCTION.items()]
    # 초기 기능 설정
    for i, code in enumerate(REAL_FUNCTION.keys()):
        if code == funcNM:
            func_combo.current(i)
            break
    else:
        func_combo.current(2)
    func_combo.grid(row=0, column=3, padx=6, pady=4)

    # 날짜
    ttk.Label(select_frame, text="날짜", font=("맑은 고딕", 10)).grid(row=1, column=0, sticky="w", padx=(0, 6), pady=(8, 0))
    date_var = tk.StringVar(value=query_date)
    date_combo = ttk.Combobox(select_frame, textvariable=date_var, width=14, state="readonly", font=("맑은 고딕", 10))
    date_combo['values'] = date_list
    date_combo.grid(row=1, column=1, sticky="w", padx=6, pady=(8, 0))

    # ===== Treeview =====
    tree_frame = ttk.Frame(root)
    tree_frame.pack(fill="both", expand=True, padx=12, pady=6)

    tree = ttk.Treeview(tree_frame, show="headings", selectmode="browse")
    vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    vsb.pack(side="right", fill="y")
    hsb.pack(side="bottom", fill="x")
    tree.pack(side="left", fill="both", expand=True)

    # ===== 하단 버튼 + 상태 =====
    btn_frame = ttk.Frame(root, padding=(12, 8))
    btn_frame.pack(fill="x")

    status_label = ttk.Label(btn_frame, text="준비 완료", foreground="#006400", font=("맑은 고딕", 10))
    status_label.pack(side="left")

    def populate_tree(dataframe: pd.DataFrame):
        tree.delete(*tree.get_children())
        cols = list(dataframe.columns)
        tree["columns"] = cols

        for col in cols:
            tree.heading(col, text=col, anchor="center")
            tree.column(col, width=130, anchor="center", minwidth=80)

        for _, row in dataframe.iterrows():
            values = [str(v) if pd.notna(v) else "" for v in row.values]
            tree.insert("", "end", values=values)

        status_label.config(text=f"총 {len(dataframe):,}행 로드 완료", foreground="#006400")

    def reload_data(event=None):
        try:
            selected_ticker_str = ticker_var.get()
            selected_ticker = selected_ticker_str.split(" - ")[0].strip()

            selected_func_str = func_var.get()
            selected_func = selected_func_str.split(" - ")[0].strip()

            selected_date = date_var.get()

            status_label.config(text="조회 중... 잠시만 기다려주세요", foreground="#0000AA")
            root.update_idletasks()

            new_df, real_date = get_portfolio_df(selected_ticker, selected_date, selected_func)

            name = REAL_TICKERS.get(selected_ticker, stock.get_market_ticker_name(selected_ticker))
            root.title(f"주식 데이터 조회 프로그램  |  {selected_ticker} ({name})")
            title_label.config(text=f"현재 종목 : {selected_ticker}  ({name})")
            info_label.config(text=f"조회 영업일 : {real_date}")

            populate_tree(new_df)

        except Exception as e:
            messagebox.showerror("조회 오류", str(e))
            status_label.config(text="조회 실패", foreground="#CC0000")

    def save_csv():
        try:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV 파일", "*.csv"), ("모든 파일", "*.*")],
                title="CSV로 저장"
            )
            if not file_path:
                return
            cols = tree["columns"]
            data = [tree.item(item)["values"] for item in tree.get_children()]
            pd.DataFrame(data, columns=cols).to_csv(file_path, index=False, encoding="utf-8-sig")
            messagebox.showinfo("저장 완료", f"파일이 저장되었습니다.\n{file_path}")
        except Exception as e:
            messagebox.showerror("저장 오류", str(e))

    ttk.Button(btn_frame, text="CSV 저장", command=save_csv, width=12).pack(side="right", padx=4)
    ttk.Button(btn_frame, text="수동 조회", command=reload_data, width=12).pack(side="right", padx=4)

    # ===== 콤보박스 선택 시 자동 조회 =====
    ticker_combo.bind("<<ComboboxSelected>>", reload_data)
    func_combo.bind("<<ComboboxSelected>>", reload_data)
    date_combo.bind("<<ComboboxSelected>>", reload_data)

    # Enter 키로도 조회
    root.bind("<Return>", reload_data)

    # 초기 데이터 표시
    populate_tree(initial_df)

    root.mainloop()


if __name__ == "__main__":
    create_ui(df, etf_list, calendar_dates)