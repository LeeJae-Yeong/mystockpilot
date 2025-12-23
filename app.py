import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import pandas_ta as ta
from datetime import datetime

# 페이지 설정 - 다크 모드
st.set_page_config(
    page_title="주식 대시보드",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 다크 모드 CSS 적용
st.markdown("""
    <style>
    .stApp {
        background-color: #0e1117;
    }
    .metric-card {
        background-color: #1e1e1e;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #333;
    }
    h1, h2, h3, p, label {
        color: #fafafa;
    }
    /* 한국 기준 색상: 상승=빨강, 하락=파랑 */
    /* inverse 타입 (상승): 빨강 유지 */
    [data-testid="stMetricDelta"][data-delta-type="inverse"] {
        color: #FF4444 !important;
    }
    /* normal 타입 (하락): 초록을 파랑으로 변경 */
    [data-testid="stMetricDelta"][data-delta-type="normal"] {
        color: #4444FF !important;
    }
    </style>
    """, unsafe_allow_html=True)

def get_stock_data(ticker, period):
    """주식 데이터 가져오기"""
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=period)
        
        if hist.empty:
            return None, None, None
        
        info = stock.info
        news = stock.news[:5] if stock.news else []
        
        return hist, info, news
    except Exception as e:
        st.error(f"데이터를 가져오는 중 오류 발생: {str(e)}")
        return None, None, None

def calculate_technical_indicators(df):
    """기술적 지표 계산"""
    df['MA20'] = ta.sma(df['Close'], length=20)
    df['MA60'] = ta.sma(df['Close'], length=60)
    df['RSI'] = ta.rsi(df['Close'], length=14)
    return df

def generate_ai_insight(df):
    """AI 인사이트 생성"""
    if df.empty or len(df) < 60:
        return "데이터가 부족하여 분석할 수 없습니다."
    
    latest = df.iloc[-1]
    
    # 이평선 정배열 여부 (단기 > 중기)
    ma_alignment = "정배열" if latest['MA20'] > latest['MA60'] else "역배열"
    
    # RSI 상태
    rsi_value = latest['RSI']
    if pd.isna(rsi_value):
        rsi_status = "계산 불가"
    elif rsi_value >= 70:
        rsi_status = "과매수"
    elif rsi_value <= 30:
        rsi_status = "과매도"
    else:
        rsi_status = "중립"
    
    # 인사이트 생성
    insights = []
    
    if ma_alignment == "정배열" and rsi_status == "과매도":
        insights.append("이평선 정배열이지만 과매도 구간으로 반등 가능성 있음")
    elif ma_alignment == "정배열" and rsi_status != "과매수":
        insights.append("현재 매수세가 강함 (이평선 정배열)")
    elif ma_alignment == "역배열" and rsi_status == "과매수":
        insights.append("이평선 역배열이며 과매수 구간으로 조정 가능성 있음")
    elif rsi_status == "과매도":
        insights.append("과매도 구간으로 반등 가능성 있음")
    elif rsi_status == "과매수":
        insights.append("과매수 구간으로 조정 가능성 있음")
    elif ma_alignment == "정배열":
        insights.append("이평선 정배열로 상승 추세")
    else:
        insights.append("현재 중립적 상태")
    
    return insights[0] if insights else "데이터 분석 중"

def format_number(value, is_currency=False):
    """숫자 포맷팅"""
    if pd.isna(value) or value is None:
        return "N/A"
    
    if is_currency:
        if abs(value) >= 1e12:
            return f"${value/1e12:.2f}T"
        elif abs(value) >= 1e9:
            return f"${value/1e9:.2f}B"
        elif abs(value) >= 1e6:
            return f"${value/1e6:.2f}M"
        else:
            return f"${value:,.2f}"
    else:
        return f"{value:,.2f}"

def get_all_stocks():
    """전체 주식 목록 반환"""
    all_stocks = {
        "🇺🇸 미국 주식": {
            "애플 (AAPL)": "AAPL",
            "마이크로소프트 (MSFT)": "MSFT",
            "구글 (GOOGL)": "GOOGL",
            "아마존 (AMZN)": "AMZN",
            "테슬라 (TSLA)": "TSLA",
            "메타 (META)": "META",
            "엔비디아 (NVDA)": "NVDA",
            "넷플릭스 (NFLX)": "NFLX",
            "월마트 (WMT)": "WMT",
            "존슨앤존슨 (JNJ)": "JNJ",
            "비스타 (V)": "V",
            "JP모건 (JPM)": "JPM",
            "프로크터앤갬블 (PG)": "PG",
            "코카콜라 (KO)": "KO",
            "페이팔 (PYPL)": "PYPL",
            "뱅크오브아메리카 (BAC)": "BAC",
            "인텔 (INTC)": "INTC",
            "AMD (AMD)": "AMD",
            "나이키 (NKE)": "NKE",
            "마스터카드 (MA)": "MA",
            "홈디포 (HD)": "HD",
            "디즈니 (DIS)": "DIS",
            "씨스코 (CSCO)": "CSCO",
            "오라클 (ORCL)": "ORCL",
            "IBM (IBM)": "IBM",
            "인튜이트 (INTU)": "INTU",
            "스퀘어 (SQ)": "SQ",
            "우버 (UBER)": "UBER",
        },
        "🇰🇷 한국 주식": {
            "삼성전자": "005930.KS",
            "SK하이닉스": "000660.KS",
            "네이버": "035420.KS",
            "카카오": "035720.KS",
            "LG에너지솔루션": "373220.KS",
            "현대차": "005380.KS",
            "POSCO홀딩스": "005490.KS",
            "셀트리온": "068270.KS",
            "KB금융": "105560.KS",
            "신한지주": "055550.KS",
            "하나금융지주": "086790.KS",
            "LG전자": "066570.KS",
            "삼성SDI": "006400.KS",
            "SK텔레콤": "017670.KS",
            "KT": "030200.KS",
            "LG화학": "051910.KS",
            "아모레퍼시픽": "090430.KS",
            "롯데케미칼": "011170.KS",
            "한화솔루션": "009830.KS",
            "CJ제일제당": "097950.KS",
            "한진": "002320.KS",
            "대한항공": "003490.KS",
            "한화": "000880.KS",
            "두산에너빌리티": "034020.KS",
        }
    }
    return all_stocks

def search_stocks(all_stocks, search_query):
    """주식 검색 함수"""
    if not search_query or not search_query.strip():
        return {}
    
    search_lower = search_query.lower().strip()
    results = {"🇺🇸 미국 주식": {}, "🇰🇷 한국 주식": {}}
    
    for category, stocks in all_stocks.items():
        for name, ticker in stocks.items():
            # 회사명이나 티커에 검색어가 포함되어 있으면 결과에 추가
            if search_lower in name.lower() or search_lower in ticker.lower():
                results[category][name] = ticker
    
    return results

def search_news_by_keyword(news, keyword):
    """뉴스에서 키워드로 검색"""
    if not keyword or not keyword.strip():
        return news
    
    keyword_lower = keyword.lower().strip()
    filtered_news = []
    
    for article in news:
        title = article.get('title', '').lower()
        if keyword_lower in title:
            filtered_news.append(article)
    
    return filtered_news

# 사이드바
st.sidebar.header("⚙️ 설정")

# 주식 검색 섹션
st.sidebar.markdown("### 🔍 주식 검색")

# session_state 초기화
if 'selected_ticker' not in st.session_state:
    st.session_state.selected_ticker = "AAPL"

# 전체 주식 목록
all_stocks = get_all_stocks()

# 탭으로 구분
tab1, tab2, tab3 = st.sidebar.tabs(["🔎 검색", "⭐ 인기 주식", "📝 직접 입력"])

with tab1:
    # 검색 입력
    search_query = st.text_input(
        "주식 검색",
        placeholder="회사명 또는 티커 입력 (예: 애플, AAPL, 삼성)",
        key="stock_search_input",
        help="목록에 있는 주식은 검색되며, 목록에 없는 주식도 티커를 직접 입력할 수 있습니다"
    )
    
    if search_query and search_query.strip():
        # 검색 실행 (목록에서 검색)
        search_results = search_stocks(all_stocks, search_query)
        
        # 검색 결과 표시
        total_results = sum(len(stocks) for stocks in search_results.values())
        
        if total_results > 0:
            st.markdown(f"**📋 목록 검색 결과: {total_results}개**")
            
            # 미국 주식 결과
            if search_results["🇺🇸 미국 주식"]:
                st.markdown("**🇺🇸 미국**")
                for name, ticker_code in search_results["🇺🇸 미국 주식"].items():
                    if st.button(f"📌 {name} ({ticker_code})", key=f"search_us_{ticker_code}", use_container_width=True):
                        st.session_state.selected_ticker = ticker_code
                        st.rerun()
            
            # 한국 주식 결과
            if search_results["🇰🇷 한국 주식"]:
                st.markdown("**🇰🇷 한국**")
                for name, ticker_code in search_results["🇰🇷 한국 주식"].items():
                    if st.button(f"📌 {name} ({ticker_code})", key=f"search_kr_{ticker_code}", use_container_width=True):
                        st.session_state.selected_ticker = ticker_code
                        st.rerun()
            
            st.markdown("---")
        
        # 목록에 없는 경우 직접 입력 옵션 제공
        st.markdown("**💡 목록에 없는 주식은 티커를 직접 입력하세요**")
        col1, col2 = st.columns([3, 1])
        with col1:
            direct_ticker = st.text_input(
                "티커 직접 입력",
                value=search_query if total_results == 0 else "",
                placeholder="예: GM, F, 000270.KS",
                key="direct_ticker_input",
                label_visibility="collapsed"
            )
        with col2:
            if st.button("✅ 적용", key="apply_direct_ticker", use_container_width=True):
                if direct_ticker and direct_ticker.strip():
                    st.session_state.selected_ticker = direct_ticker.strip().upper()
                    st.rerun()
        
        if total_results == 0:
            st.info(f"💡 '{search_query}'가 목록에 없습니다. 티커를 알고 계시면 위에서 직접 입력하거나, '직접 입력' 탭을 사용하세요.")
    else:
        st.info("🔍 검색어를 입력하세요\n\n**검색 방법:**\n- 목록에 있는 주식: 회사명이나 티커로 검색\n- 목록에 없는 주식: 티커를 직접 입력\n\n**예시:**\n- 애플, AAPL, 삼성전자\n- 또는 직접 티커 입력: GM, F, 000270.KS")

with tab2:
    # 인기 주식 목록 (처음 8개만 표시)
    popular_us = dict(list(all_stocks["🇺🇸 미국 주식"].items())[:8])
    popular_kr = dict(list(all_stocks["🇰🇷 한국 주식"].items())[:8])
    
    st.markdown("**🇺🇸 미국 주식**")
    for name, ticker_code in popular_us.items():
        if st.button(f"📌 {name}", key=f"pop_us_{ticker_code}", use_container_width=True):
            st.session_state.selected_ticker = ticker_code
            st.rerun()
    
    st.markdown("**🇰🇷 한국 주식**")
    for name, ticker_code in popular_kr.items():
        if st.button(f"📌 {name}", key=f"pop_kr_{ticker_code}", use_container_width=True):
            st.session_state.selected_ticker = ticker_code
            st.rerun()

with tab3:
    ticker_input = st.text_input(
        "종목 코드 직접 입력", 
        value=st.session_state.selected_ticker, 
        key="ticker_input", 
        help="예: AAPL, TSLA, 005930.KS (삼성전자)"
    )
    if ticker_input:
        st.session_state.selected_ticker = ticker_input
        if st.button("✅ 적용", key="apply_ticker", use_container_width=True):
            st.rerun()

# 현재 선택된 티커 사용
ticker = st.session_state.selected_ticker
st.sidebar.markdown(f"**현재 선택:** `{ticker}`")

st.sidebar.markdown("---")

# 기간 선택
period_options = {
    "1개월": "1mo",
    "3개월": "3mo",
    "6개월": "6mo",
    "1년": "1y",
    "2년": "2y",
    "5년": "5y"
}

period_label = st.sidebar.selectbox("기간 선택", list(period_options.keys()), index=3)
period = period_options[period_label]

st.sidebar.markdown("---")
st.sidebar.markdown("### 💡 도움말")

with st.sidebar.expander("📋 티커 코드 확인 방법", expanded=False):
    st.markdown("""
    **🇺🇸 미국 주식:**
    - [Yahoo Finance](https://finance.yahoo.com) - 검색창에 회사명 입력
    - 예: Apple 검색 → AAPL 확인
    
    **🇰🇷 한국 주식:**
    - [네이버 금융](https://finance.naver.com) - 종목검색에서 회사명 입력
    - [다음 금융](https://finance.daum.net) - 종목검색 사용
    - 형식: `종목코드.KS` (코스피) 또는 `종목코드.KQ` (코스닥)
    - 예: 삼성전자 검색 → 005930 확인 → `005930.KS` 입력
    
    **티커 형식:**
    - 미국: `AAPL`, `TSLA`, `MSFT` (대문자)
    - 한국: `005930.KS`, `035420.KS` (코스피)
    - 한국: `123456.KQ` (코스닥)
    """)

with st.sidebar.expander("📝 주요 종목 코드", expanded=False):
    st.markdown("""
    **한국 종목:**
    - 삼성전자: `005930.KS`
    - SK하이닉스: `000660.KS`
    - 네이버: `035420.KS`
    - 카카오: `035720.KS`
    - LG에너지솔루션: `373220.KS`
    - 현대차: `005380.KS`
    
    **미국 종목:**
    - 애플: `AAPL`
    - 테슬라: `TSLA`
    - 마이크로소프트: `MSFT`
    - 아마존: `AMZN`
    """)

# 메인 컨텐츠
st.title("📈 전문가급 주식 대시보드")

if ticker and ticker.strip():
    with st.spinner("데이터를 불러오는 중..."):
        hist, info, news = get_stock_data(ticker, period)
    
    if hist is not None and not hist.empty:
        # 기술적 지표 계산
        hist = calculate_technical_indicators(hist)
        
        # 현재가 및 변동 정보
        current_price = hist['Close'].iloc[-1]
        prev_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
        change = current_price - prev_close
        change_pct = (change / prev_close * 100) if prev_close > 0 else 0
        
        # 색상 결정 (한국 기준: 상승=빨강, 하락=파랑)
        price_color = "#FF4444" if change >= 0 else "#4444FF"
        
        # 상단 Metrics
        st.markdown("### 📊 현재 가격 정보")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # 한국 기준: 상승=빨강, 하락=파랑
            # inverse 사용: 상승일 때 빨강, 하락일 때 초록(이후 CSS로 파랑으로 변경)
            delta_color = "inverse" if change >= 0 else "normal"
            change_display = f"{change:+.2f} ({change_pct:+.2f}%)"
            st.metric(
                "현재가",
                f"${current_price:.2f}",
                change_display,
                delta_color=delta_color
            )
        
        # 재무 지표
        market_cap = info.get('marketCap', None)
        pe_ratio = info.get('trailingPE', None)
        high_52w = info.get('fiftyTwoWeekHigh', None)
        low_52w = info.get('fiftyTwoWeekLow', None)
        
        with col2:
            st.metric("시가총액", format_number(market_cap, True))
        
        with col3:
            st.metric("PER", format_number(pe_ratio))
        
        with col4:
            if high_52w and low_52w:
                st.metric("52주 범위", f"${low_52w:.2f} - ${high_52w:.2f}")
            else:
                st.metric("52주 범위", "N/A")
        
        # 차트 생성
        st.markdown("### 📈 주가 차트")
        
        # 캔들스틱 차트 + 거래량
        fig = make_subplots(
            rows=3, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.05,
            row_heights=[0.5, 0.2, 0.3],
            subplot_titles=("주가 및 이동평균선", "거래량", "RSI"),
            specs=[[{"secondary_y": False}],
                   [{"secondary_y": False}],
                   [{"secondary_y": False}]]
        )
        
        # 캔들스틱
        fig.add_trace(
            go.Candlestick(
                x=hist.index,
                open=hist['Open'],
                high=hist['High'],
                low=hist['Low'],
                close=hist['Close'],
                name="주가"
            ),
            row=1, col=1
        )
        
        # 이동평균선
        if 'MA20' in hist.columns and not hist['MA20'].isna().all():
            fig.add_trace(
                go.Scatter(
                    x=hist.index,
                    y=hist['MA20'],
                    name="MA20",
                    line=dict(color='orange', width=1)
                ),
                row=1, col=1
            )
        
        if 'MA60' in hist.columns and not hist['MA60'].isna().all():
            fig.add_trace(
                go.Scatter(
                    x=hist.index,
                    y=hist['MA60'],
                    name="MA60",
                    line=dict(color='purple', width=1)
                ),
                row=1, col=1
            )
        
        # 거래량
        colors = ['#FF4444' if hist['Close'].iloc[i] >= hist['Open'].iloc[i] 
                 else '#4444FF' for i in range(len(hist))]
        fig.add_trace(
            go.Bar(
                x=hist.index,
                y=hist['Volume'],
                name="거래량",
                marker_color=colors
            ),
            row=2, col=1
        )
        
        # RSI
        if 'RSI' in hist.columns and not hist['RSI'].isna().all():
            fig.add_trace(
                go.Scatter(
                    x=hist.index,
                    y=hist['RSI'],
                    name="RSI",
                    line=dict(color='yellow', width=2)
                ),
                row=3, col=1
            )
            
            # RSI 가이드라인 (70, 30)
            fig.add_hline(y=70, line_dash="dash", line_color="red", 
                         annotation_text="과매수 (70)", row=3, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="blue",
                         annotation_text="과매도 (30)", row=3, col=1)
        
        # 차트 레이아웃 설정
        fig.update_layout(
            height=800,
            template="plotly_dark",
            xaxis_rangeslider_visible=False,
            showlegend=True,
            legend=dict(x=0, y=1)
        )
        
        fig.update_xaxes(title_text="날짜", row=3, col=1)
        fig.update_yaxes(title_text="가격 ($)", row=1, col=1)
        fig.update_yaxes(title_text="거래량", row=2, col=1)
        fig.update_yaxes(title_text="RSI", row=3, col=1, range=[0, 100])
        
        st.plotly_chart(fig, use_container_width=True)
        
        # AI Insight
        st.markdown("### 🤖 AI 인사이트")
        insight = generate_ai_insight(hist)
        st.info(f"💡 {insight}")
        
        # 뉴스 피드 (키워드 검색 기능 포함)
        if news:
            st.markdown("### 📰 최근 뉴스")
            
            # 키워드 검색
            col_search1, col_search2 = st.columns([3, 1])
            with col_search1:
                search_keyword = st.text_input(
                    "🔍 키워드로 뉴스 검색",
                    placeholder="예: 인공지능, 배당, 실적...",
                    key="news_search_keyword",
                    label_visibility="visible"
                )
            with col_search2:
                clear_search = st.button("초기화", key="clear_search")
                if clear_search:
                    search_keyword = ""
                    st.rerun()
            
            # 키워드로 필터링
            filtered_news = search_news_by_keyword(news, search_keyword)
            
            if search_keyword and search_keyword.strip():
                st.info(f"'{search_keyword}' 검색 결과: {len(filtered_news)}개 기사")
            
            if filtered_news:
                # 최대 10개까지 표시 (원래는 5개였지만 검색 결과를 더 보여주기 위해 증가)
                display_news = filtered_news[:10]
                for i, article in enumerate(display_news, 1):
                    with st.container():
                        title = article.get('title', '제목 없음')
                        # 키워드 하이라이트 (검색어가 있을 경우)
                        if search_keyword and search_keyword.strip():
                            keyword_lower = search_keyword.lower()
                            title_lower = title.lower()
                            if keyword_lower in title_lower:
                                # 키워드를 강조 표시
                                highlighted_title = title.replace(
                                    search_keyword,
                                    f"**{search_keyword}**"
                                )
                                st.markdown(f"**{i}. {highlighted_title}**")
                            else:
                                st.markdown(f"**{i}. {title}**")
                        else:
                            st.markdown(f"**{i}. {title}**")
                        
                        if article.get('link'):
                            st.markdown(f"🔗 [기사 보기]({article['link']})")
                        
                        # 발행일
                        if article.get('pubDate'):
                            try:
                                pub_date = datetime.fromtimestamp(article['pubDate'])
                                st.caption(f"발행일: {pub_date.strftime('%Y-%m-%d %H:%M')}")
                            except (ValueError, TypeError, OSError):
                                pass
                        st.markdown("---")
            else:
                if search_keyword and search_keyword.strip():
                    st.warning(f"'{search_keyword}' 키워드에 해당하는 뉴스를 찾을 수 없습니다.")
                else:
                    st.info("뉴스 정보를 불러올 수 없습니다.")
        else:
            st.markdown("### 📰 최근 뉴스")
            st.info("뉴스 정보를 불러올 수 없습니다.")
    
    else:
        st.error(f"'{ticker}' 종목의 데이터를 불러올 수 없습니다. 종목 코드를 확인해주세요.")

else:
    st.info("사이드바에서 종목 코드를 입력해주세요.")

