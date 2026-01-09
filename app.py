import streamlit as st
import requests
import datetime
import math
import pandas as pd

# ==========================================
# 🛑 [필수] 기상청 일반 인증키(Decoding)
# 따옴표 안의 내용을 본인의 키로 바꾸세요.
KMA_KEY = "NwgEa6HGLI8PMX4mZ7CHJQQ8+IOpTUvBwyouT5ZETsIlretb26K4827i188UjdSfyc+SKM1aG4+O1FUEmRzz7g=="
# ==========================================

# [설정] M3 느낌을 위한 페이지 설정
st.set_page_config(
    page_title="AI 골프 캐디 Pro",
    page_icon="⛳",
    layout="centered", # 중앙 정렬로 깔끔하게
    initial_sidebar_state="collapsed"
)

# ---------------------------------------------------------
# [로직 1] 기상청 격자 변환 (변경 없음)
# ---------------------------------------------------------
def map_to_grid(lat, lng):
    RE = 6371.00877; GRID = 5.0; SLAT1 = 30.0; SLAT2 = 60.0
    OLON = 126.0; OLAT = 38.0; XO = 43; YO = 136
    DEGRAD = math.pi / 180.0
    re = RE / GRID
    slat1 = SLAT1 * DEGRAD; slat2 = SLAT2 * DEGRAD
    olon = OLON * DEGRAD; olat = OLAT * DEGRAD
    sn = math.tan(math.pi * 0.25 + slat2 * 0.5) / math.tan(math.pi * 0.25 + slat1 * 0.5)
    sn = math.log(math.cos(slat1) / math.cos(slat2)) / math.log(sn)
    sf = math.tan(math.pi * 0.25 + slat1 * 0.5)
    sf = pow(sf, sn) * math.cos(slat1) / sn
    ro = math.tan(math.pi * 0.25 + olat * 0.5)
    ro = re * sf / pow(ro, sn)
    ra = math.tan(math.pi * 0.25 + lat * DEGRAD * 0.5)
    ra = re * sf / pow(ra, sn)
    theta = lng * DEGRAD - olon
    if theta > math.pi: theta -= 2.0 * math.pi
    if theta < -math.pi: theta += 2.0 * math.pi
    theta *= sn
    x = int(ra * math.sin(theta) + XO + 0.5)
    y = int(ro - ra * math.cos(theta) + YO + 0.5)
    return x, y

# ---------------------------------------------------------
# [로직 2] (NEW) 단기 예보(미래) API 호출 및 필터링
# ---------------------------------------------------------
@st.cache_data(ttl=3600) # 1시간 동안 데이터를 캐싱(저장)해서 속도 향상
def get_forecast(lat, lng, target_date_str, target_time_str):
    nx, ny = map_to_grid(lat, lng)
    
    # 가장 최근의 안정적인 예보 발표 시각(Base Time) 찾기 (전날 23시 기준)
    # -> 이렇게 해야 오늘, 내일, 모레 데이터를 안정적으로 다 받아올 수 있음
    now = datetime.datetime.now()
    yesterday = now - datetime.timedelta(days=1)
    base_date = yesterday.strftime("%Y%m%d")
    base_time = "2300"

    # 주소가 바뀜! getUltraSrtNcst -> getVilageFcst (단기예보)
    url = "http://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getVilageFcst"
    params = {
        "serviceKey": KMA_KEY,
        "pageNo": "1", "numOfRows": "1000", # 데이터를 많이 받아와서 필터링해야 함
        "dataType": "JSON",
        "base_date": base_date, "base_time": base_time,
        "nx": nx, "ny": ny
    }

    try:
        response = requests.get(url, params=params)
        data = response.json()
        items = data['response']['body']['items']['item']
        
        # 받아온 수백 개의 데이터 중에서 사용자가 원하는 날짜/시간만 찾기
        result = {}
        found = False
        for item in items:
            # fcstDate: 예보 날짜, fcstTime: 예보 시간
            if item['fcstDate'] == target_date_str and item['fcstTime'] == target_time_str:
                found = True
                cat = item['category']
                val = item['fcstValue']
                
                # 필요한 정보만 골라담기 (TMP: 1시간 기온, POP: 강수확률, PCP: 강수량, REH: 습도, WSD: 풍속)
                if cat == 'TMP': result['temp'] = val
                elif cat == 'POP': result['pop'] = val # Probability of Precipitation
                elif cat == 'PCP': result['rain_amount'] = val
                elif cat == 'WSD': result['wind'] = val

        if found:
            return result
        else:
            return "No Data" # 해당 시간의 예보가 아직 안 나옴
            
    except Exception as e:
        st.error(f"API 오류 발생: {e}")
        return None

# ---------------------------------------------------------
# [UI] 화면 구성 (Material Design 스타일 흉내 내기)
# ---------------------------------------------------------
st.title("⛳ AI 골프 캐디 Pro")
st.markdown("#### \"내일 라운딩, 비 올까?\"")
st.markdown("기상청 슈퍼컴퓨터가 예측한 정확한 예보를 확인하세요.")
st.divider() # 구분선

# 1. 입력 컨트롤 영역 (카드 형태로 디자인)
with st.container(border=True): # M3 카드 스타일 적용
    st.subheader("🗓️ 라운딩 정보 입력")
    
    # 레이크사이드CC (고정)
    FIXED_LAT = 37.335887
    FIXED_LNG = 127.153436
    st.info("📍 골프장: **레이크사이드CC** (현재 고정)")

    col_d, col_t = st.columns(2)
    with col_d:
        # 오늘부터 3일 뒤까지만 선택 가능하게 제한 (단기예보 한계)
        today = datetime.date.today()
        max_date = today + datetime.timedelta(days=2) 
        target_date = st.date_input("날짜 선택", today, min_value=today, max_value=max_date)
    with col_t:
        # 시간은 1시간 단위로 선택하도록 유도
        target_time_val = st.time_input("티오프 시간 (시작 시간)", datetime.time(8, 0))

    # 버튼 디자인 강조
    check_btn = st.button("🌤️ 날씨 예보 확인하기", type="primary", use_container_width=True)

# 2. 결과 출력 영역
if check_btn:
    # 입력값을 API 형식 문자열로 변환 (예: 20231027, 0800)
    target_date_str = target_date.strftime("%Y%m%d")
    target_time_str = target_time_val.strftime("%H00") # 분은 00으로 고정

    st.divider()
    st.markdown(f"### 🎯 예측 결과 ({target_date.strftime('%m월 %d일')} {target_time_str[:2]}시 기준)")

    with st.spinner("기상청 미래 데이터 분석 중...⏳"):
        forecast_data = get_forecast(FIXED_LAT, FIXED_LNG, target_date_str, target_time_str)

    if forecast_data == "No Data":
        st.warning("⚠️ 선택하신 시간의 예보 데이터가 아직 생성되지 않았습니다. 조금 더 가까운 시간을 선택해주세요.")
    elif forecast_data:
        # 결과 카드 (M3 스타일)
        with st.container(border=True):
            # 1열: 핵심 정보 (강수 확률)
            c1, c2, c3 = st.columns(3)
            pop = int(forecast_data.get('pop', 0)) # 강수확률
            
            with c1:
                st.metric("🌡️ 예상 기온", f"{forecast_data.get('temp', '?')} ℃")
            with c2:
                st.metric("💧 강수 확률", f"{pop} %")
            with c3:
                wind = float(forecast_data.get('wind', 0))
                st.metric("💨 예상 풍속", f"{wind} m/s")
            
            st.divider()

            # AI 캐디의 최종 조언
            if pop >= 60:
                st.error("☔ **[경고] 비 올 확률이 높습니다!**")
                st.write("우비와 우산을 꼭 챙기시거나, 스크린 골프로 변경을 고려하세요.")
            elif pop >= 30:
                st.warning("☁️ **[주의] 흐리고 비가 살짝 올 수도 있습니다.**")
                st.write("혹시 모르니 방수되는 옷을 입는 게 좋겠습니다.")
            else:
                st.balloons()
                st.success("☀️ **[쾌청] 골프 치기 완벽한 날씨입니다!**")
                st.write("라베(Life Best Score) 도전하기 딱 좋은 날이네요. 즐거운 라운딩 되세요!")

    else:
        st.error("기상청 연결 실패. API 키를 확인해주세요.")

# 사이드바 (개발자 정보)
with st.sidebar:
    st.header("ℹ️ 정보")
    st.markdown("Design inspired by **Material 3** principles (Clean Layout).")
    st.text("Data source: 기상청 단기예보 API")
    st.success("상태: Pro 버전 업그레이드 완료")