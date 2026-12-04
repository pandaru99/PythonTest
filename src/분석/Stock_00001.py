import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager, rc
import os
import re

# 한글 폰트 설정
try:
    font_path = "C:/Windows/Fonts/malgun.ttf"
    font = font_manager.FontProperties(fname=font_path).get_name()
    rc('font', family=font)
except:
    plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 상승 파동 비율
RATIOS = [1, 7, 14, 21, 25, 38.20, 50, 61.80, 83.20, 100, 138.20, 161.80, 200, 238.20]

def make_filename(stock_name, base_prices, suffix):
    safe_name = re.sub(r'[\\/*?:"<>|]', "", stock_name)
    prices_str = "_".join([str(int(p)) for p in base_prices])
    return f"{safe_name}_{prices_str}_{suffix}"

def calculate_multiple(base_prices):
    data = {}
    for base in base_prices:
        # 소수점 3자리까지 계산
        prices = [round(base * (1 + r / 100), 3) for r in RATIOS]
        data[f"{base:,.3f}원"] = prices
    
    df = pd.DataFrame(data, index=[f"{r}%" for r in RATIOS])
    df.index.name = "상승률"
    return df

def save_to_excel(df, stock_name, base_prices):
    filename = make_filename(stock_name, base_prices, "상승파동비율_계산결과.xlsx")
    
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        info_df = pd.DataFrame({
            "항목": ["종목명", "조회가격(기준금액)"],
            "내용": [stock_name, ", ".join([f"{p:,.3f}원" for p in base_prices])]
        })
        info_df.to_excel(writer, sheet_name='종목정보', index=False)
        df.to_excel(writer, sheet_name='상승파동비율')
        
        for sheet_name in writer.sheets:
            worksheet = writer.sheets[sheet_name]
            for col in worksheet.columns:
                max_length = 0
                column = col[0].column_letter
                for cell in col:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                worksheet.column_dimensions[column].width = max_length + 4
    
    print(f"\n엑셀 파일 저장 완료: {os.path.abspath(filename)}")

def plot_graph(df, stock_name, base_prices):
    filename = make_filename(stock_name, base_prices, "상승파동비율_그래프.png")
    
    plt.figure(figsize=(16, 9))
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b']
    
    for i, col in enumerate(df.columns):
        plt.plot(df.index, df[col], marker='o', linewidth=2.5, markersize=8,
                 label=col, color=colors[i % len(colors)])
        
        # 각 포인트에 소수점 3자리 금액 표시
        for x, y in zip(df.index, df[col]):
            plt.annotate(f"{y:,.3f}", 
                        (x, y),
                        textcoords="offset points",
                        xytext=(0, 12),
                        ha='center',
                        fontsize=8,
                        color=colors[i % len(colors)],
                        fontweight='bold')
    
    price_text = ", ".join([f"{p:,.3f}원" for p in base_prices])
    title = f"{stock_name} 상승 파동 비율\n(조회가격: {price_text})"
    
    plt.title(title, fontsize=16, pad=20)
    plt.xlabel("상승률", fontsize=12)
    plt.ylabel("가격 (원)", fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(title="기준 금액", fontsize=11)
    plt.tight_layout()
    
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"그래프 이미지 저장 완료: {filename}")
    plt.show()

# ==================== 메인 실행 ====================
print("=" * 60)
print("        미래에셋증권 상승 파동 비율 계산기")
print("=" * 60)

stock_name = input("\n종목명을 입력하세요 (예: 미래에셋증권): ").strip()
if not stock_name:
    stock_name = "미입력종목"

print("\n기준 금액을 입력하세요 (여러 개는 콤마로 구분)")
print("예시: 17850, 20000, 25000")
user_input = input("입력: ").strip()

try:
    base_list = [float(x.strip().replace(",", "")) for x in user_input.split(",")]
    base_list = [b for b in base_list if b > 0]
    
    if not base_list:
        print("유효한 금액이 없습니다.")
    else:
        result_df = calculate_multiple(base_list)
        
        print("\n" + "=" * 60)
        print(f"종목명: {stock_name}")
        print(f"조회가격: {', '.join([f'{p:,.3f}원' for p in base_list])}")
        print("=" * 60)
        # 소수점 3자리로 출력
        pd.set_option('display.float_format', '{:,.3f}'.format)
        print(result_df.to_string())
        print("=" * 60)
        
        save_to_excel(result_df, stock_name, base_list)
        plot_graph(result_df, stock_name, base_list)
        
except Exception as e:
    print(f"오류 발생: {e}")