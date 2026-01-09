import os
import requests
from dotenv import load_dotenv

# 1. .env 파일 로드
load_dotenv()

# 2. 키 가져오기 (혹시 모를 공백, 따옴표 강제 제거)
raw_key = os.getenv("KAKAO_REST_KEY")

if raw_key is None:
    print("🚨 .env 파일에서 KAKAO_REST_KEY를 못 찾았습니다.")
    exit()

# ★ 핵심: 앞뒤 공백 자르고, 따옴표도 잘라버리는 안전장치
clean_key = raw_key.strip().strip("'").strip('"')

print(f"------------------------------------------------")
print(f"🔑 정제된 키: {clean_key[:5]}... (총 {len(clean_key)}글자)")
print(f"📨 보낼 헤더: Authorization: KakaoAK {clean_key[:5]}...")
print(f"------------------------------------------------")

# 3. 요청 보내기
url = "https://dapi.kakao.com/v2/local/search/address.json"
headers = {"Authorization": f"KakaoAK {clean_key}"}
params = {"query": "경기도 용인시 처인구 모현읍 능원리 산2-1"}

response = requests.get(url, headers=headers, params=params)

if response.status_code == 200:
    print("🎉 [대성공] 드디어 뚫렸습니다!")
    print(f"📍 좌표: {response.json()['documents'][0]['x']}, {response.json()['documents'][0]['y']}")
else:
    print(f"💀 [최종 실패] 상태코드: {response.status_code}")
    print(f"💬 메시지: {response.text}")
    print("👉 여전히 403이면, 복사한 키가 'REST API 키'가 맞는지 100번 다시 확인하세요.")