from geopy.geocoders import Nominatim

def get_free_coordinate(address):
    # Nominatim은 회원가입/키 없이 바로 쓰는 무료 도구입니다.
    geolocator = Nominatim(user_agent="golf_pricing_app")
    
    print(f"📡 무료 지도(OSM)에서 위치 찾는 중: {address}")
    
    try:
        location = geolocator.geocode(address)
        
        if location:
            print("🎉 [성공] 돈 한 푼 안 들고 좌표 찾았습니다!")
            print(f"   - 위도(Lat): {location.latitude}")
            print(f"   - 경도(Lon): {location.longitude}")
            return location.latitude, location.longitude
        else:
            print("❌ 좌표를 못 찾았습니다. '동'이나 '시' 단위로 줄여서 검색해보세요.")
            return None, None
            
    except Exception as e:
        print(f"🚫 에러 발생: {e}")
        return None, None

# 테스트: 레이크사이드CC 주소
get_free_coordinate("경기도 용인시 처인구 모현읍 능원리 산2-1")