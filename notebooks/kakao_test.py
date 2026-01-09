# notebooks/kakao_test.py
import os
import requests
from dotenv import load_dotenv

# 1. 금고(.env)에서 키 꺼내기
load_dotenv()
rest_api_key = os.getenv("KAKAO_REST_KEY")

# --- 🔍 [범인 색출] 키가 제대로 읽혔는지 확인 ---
print(f"------------------------------------------------")
if rest_api_key is None:
    print("🚨 [비상] .env 파일에서 키를 못 찾았습니다! 변수명 오타 확인 요망.")
else:
    # 보안을 위해 앞 5자리와 전체 길이만 보여줍니다.
    print(f"🔑 로드된 키(앞 5자리): {rest_api_key[:5]}...") 
    print(f"📏 키 길이: {len(rest_api_key)}글자 (공백 포함)")
print(f"------------------------------------------------")

def get_location(address):
    url = "https://dapi.kakao.com/v2/local/search/address.json"
    headers = {"Authorization": f"KakaoAK {rest_api_key}"}
    params = {"query": address}

    print(f"📡 카카오에게 물어보는 중: {address}")
    
    response = requests.get(url, headers=headers, params=params)
    
    if response.status_code == 200:
        data = response.json()
        if data['documents']:
            x = data['documents'][0]['x']
            y = data['documents'][0]['y']
            print(f"✅ 성공! 좌표를 찾았습니다.")
            print(f"   - 경도(x): {x}")
            print(f"   - 위도(y): {y}")
        else:
            print("❌ 주소를 찾을 수 없습니다.")
    else:
        print(f"🚫 에러 발생! 상태 코드: {response.status_code}")
        print("👉 키 값에 공백이 있거나, REST API 키가 아닌 다른 키를 넣었을 확률 99%")

# 실행
get_location("경기도 용인시 처인구 모현읍 능원리 산2-1")