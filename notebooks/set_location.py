# notebooks/set_location.py

def get_fixed_location():
    """
    무료 지도 API가 한국 번지수를 못 찾아서,
    검증된 '레이크사이드CC' 좌표를 직접 고정값으로 사용합니다.
    """
    # 경기도 용인시 처인구 모현읍 능원리 산2-1 (레이크사이드CC)
    FIXED_LAT = 37.335887  # 위도
    FIXED_LNG = 127.153436 # 경도
    
    print(f"✅ [강제 성공] 좌표 설정 완료")
    print(f"   - 위도: {FIXED_LAT}")
    print(f"   - 경도: {FIXED_LNG}")
    
    return FIXED_LAT, FIXED_LNG

# 실행
get_fixed_location()