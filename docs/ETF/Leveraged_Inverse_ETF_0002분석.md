# Leveraged_Inverse_ETF_0002.py 분석

이 스크립트는 주식 데이터를 분석하고 시각화하는 데 사용되는 Python 스크립트입니다. 주요 기능은 다음과 같습니다:

1. **환경 변수 로드**: `.env` 파일에서 KRX_ID와 KRX_PW를 로드하여 로그인 정보를 저장합니다.
2. **설정**: 티커와 함수 이름을 설정합니다.
3. **날짜 관련 함수**: 최근 90일의 영업일을 가져오는 함수와 특정 날짜를 가장 가까운 영업일로 변환하는 함수가 있습니다.
4. **데이터 조회 함수**: 주어진 티커와 기능에 따라 OHLCV, 가격 변동, 펀더멘털 등 다양한 데이터를 조회합니다.
5. **초기 데이터 로드**: 초기 티커와 기능에 따라 데이터를 로드하고, Tkinter UI를 생성합니다.
6. **Tkinter UI**: 사용자가 종목, 기능, 날짜를 선택할 수 있는 UI를 제공하며, 선택된 데이터를 표시하고 CSV로 저장할 수 있습니다.

## 주요 기능 분석

### 1. 환경 변수 로드
```python
load_dotenv()
krx_id = os.getenv("KRX_ID")
krx_pw = os.getenv("KRX_PW")
```
- `.env` 파일에서 KRX_ID와 KRX_PW를 로드하여 로그인 정보를 저장합니다.

### 2. 설정
```python
REAL_TICKERS = {
    "005930": "삼성전자",
    "000660": "SK하이닉스",
    # ...
}
REAL_FUNCTION = {
    "000001": "전종목 티커 리스트 (get_market_ticker_list)",
    "000002": "종목명 조회 (get_market_ticker_name)",
    # ...
}
```
- 티커와 해당 종목명을 저장한 딕셔너리 `REAL_TICKERS`와 기능 코드와 설명을 저장한 딕셔너리 `REAL_FUNCTION`을 정의합니다.

### 3. 날짜 관련 함수
```python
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
```
- `get_recent_dates` 함수는 최근 90일의 영업일을 가져옵니다.
- `to_business_day` 함수는 특정 날짜를 가장 가까운 영업일로 변환합니다.

### 4. 데이터 조회 함수
```python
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
            # ...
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
```
- `get_portfolio_df` 함수는 주어진 티커와 기능에 따라 데이터를 조회합니다. 기능에 따라 다양한 데이터를 가져올 수 있습니다.

### 5. 초기 데이터 로드
```python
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
```
- 초기 티커와 기능에 따라 데이터를 로드하고, Tkinter UI를 생성합니다.

### 6. Tkinter UI
```python
def create_ui(initial_df: pd.DataFrame, etf_list: list, date_list: list):
    root = tk.Tk()
    root.title(f"주식 데이터 조회 프로그램  |  {ticker} ({ticker_name})")
    root.geometry("1450x920")
    root.minsize(1200, 750)

    # 상단 제목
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

    # 조회 조건 영역
    select_frame = ttk.LabelFrame(root, text=" 조회 조건 ", padding=12)
    select_frame.pack(fill="x", padx=12, pady=6)

    # 종목
    ttk.Label(select_frame, text="종목", font=("맑은 고딕", 10)).grid(row=0, column=0, sticky="w", padx=(0, 6))
    ticker_var = tk.StringVar()
    ticker_combo = ttk.Combobox(select_frame, textvariable=ticker_var, width=42, state="readonly", font=("맑은 고딕", 10))
    ticker_combo['values'] = [f"{code}  -  {name}" for code, name in etf_list]
    ticker_combo.current(0)
    ticker_combo.grid(row=0, column=1, padx=6, pady=4)

    # 조회 기능
    ttk.Label(select_frame, text="조회 기능", font=("맑은 고딕", 10)).grid(row=0, column=2, sticky="w", padx=(20, 6))
    func_var = tk.StringVar()
    func_combo = ttk.Combobox(select_frame, textvariable=func_var, width=48, state="readonly", font=("맑은 고딕", 10))
    func_combo['values'] = [f"{code}  -  {desc}" for code, desc in REAL_FUNCTION.items()]
    func_combo.current(2)
    func_combo.grid(row=0, column=3, padx=6, pady=4)

    # 날짜
    ttk.Label(select_frame, text="날짜", font=("맑은 고딕", 10)).grid(row=1, column=0, sticky="w", padx=(0, 6), pady=(8, 0))
    date_var = tk.StringVar(value=query_date)
    date_combo = ttk.Combobox(select_frame, textvariable=date_var, width=14, state="readonly", font=("맑은 고딕", 10))
    date_combo['values'] = date_list
    date_combo.grid(row=1, column=1, sticky="w", padx=6, pady=(8, 0))

    # Treeview
    tree_frame = ttk.Frame(root)
    tree_frame.pack(fill="both", expand=True, padx=12, pady=6)

    tree = ttk.Treeview(tree_frame, show="headings", selectmode="browse")
    vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    vsb.pack(side="right", fill="y")
    hsb.pack(side="bottom", fill="x")
    tree.pack(side="left", fill="both", expand=True)

    # 하단 버튼 + 상태
    btn_frame = ttk.Frame(root, padding=(12, 8))
    btn_frame.pack(fill="x")

    status_label = ttk.Label(btn_frame, text="준비 완료", foreground="#00640