import requests
import datetime
import math

# ==========================================
# 🛑 기상청 서비스 키 (Decoding/일반 인증키)를 여기에 붙여넣으세요
# (Encoding 키가 안 되면 Decoding 키를 넣어보세요. 보통 Decoding이 잘 됩니다.)
KMA_KEY = "NwgEa6HGLI8PMX4mZ7CHJQQ8+IOpTUvBwyouT5ZETsIlretb26K4827i188UjdSfyc+SKM1aG4+O1FUEmRzz7g=="
# ==========================================

# 1. 격자 변환 함수 (아까 그 공식)
def map_to_grid(lat, lng):
    RE, GRID, SLAT1, SLAT2, OLON, OLAT, XO, YO = 6371.00877, 5.0, 30.0, 60.0, 126.0, 38.0, 43, 136
    DEGRAD = math.pi / 180.0
    re = RE / GRID
    slat1, slat2, olon, olat = SLAT1 * DEGRAD, SLAT2 * DEGRAD, OLON * DEGRAD, OLAT * DEGRAD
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

# 2. 현재 시간 계산 (기상청 포맷: YYYYMMDD, HHMM)
def get_base_time():
    now = datetime.datetime.now()
    # 기상청 초단기실황은 매시간 40분쯤 업데이트 됩니다.
    # 안전하게 1시간 전 데이터를 요청합니다.
    if now.minute < 45:
        now = now - datetime.timedelta(hours=1)
    
    base_date = now.strftime("%Y%m%d")
    base_time = now.strftime("%H00") # 정시 기준
    return base_date, base_time

# 3. 실제 API 호출
def check_weather_api():
    # 레이크사이드CC 좌표
    nx, ny = map_to_grid(37.335887, 127.153436)
    base_date, base_time = get_base_time()
    
    print(f"📡 요청 정보: 날짜={base_date}, 시간={base_time}, 격자=({nx}, {ny})")
    
    # 초단기 실황 조회 (지금 비 오는지, 기온 몇 도인지)
    url = "http://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getUltraSrtNcst"
    
    params = {
        "serviceKey": KMA_KEY,
        "pageNo": "1",
        "numOfRows": "10",
        "dataType": "JSON",
        "base_date": base_date,
        "base_time": base_time,
        "nx": nx,
        "ny": ny
    }
    
    try:
        response = requests.get(url, params=params)
        
        # 응답 확인
        if response.status_code == 200:
            try:
                data = response.json()
                items = data['response']['body']['items']['item']
                
                print("\n🎉 [성공] 기상청 데이터 수신 완료!")
                for item in items:
                    category = item['category']
                    obsrValue = item['obsrValue']
                    if category == 'T1H':
                        print(f"🌡️ 현재 기온: {obsrValue}℃")
                    elif category == 'RN1':
                        print(f"☔ 시간당 강수량: {obsrValue}mm")
                    elif category == 'REH':
                        print(f"💧 습도: {obsrValue}%")
                return True
            except:
                print(f"\n💀 [실패] 데이터 포맷 에러 (키가 틀렸거나 승인 대기중)")
                print(f"응답 내용: {response.text[:200]}")
                return False
        else:
            print(f"\n🚫 통신 에러: {response.status_code}")
            print(f"내용: {response.text}")
            return False
            
    except Exception as e:
        print(f"\n🚫 코드 에러: {e}")
        return False

# 실행
check_weather_api()