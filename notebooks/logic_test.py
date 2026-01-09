# logic_test.py - G-Price 가격 결정 로직 테스트

def calculate_price(base_price, is_weekend, rain_prob, minutes_left):
    """
    [Report 02]에 정의된 공식을 그대로 코드로 옮긴 함수
    """
    
    # 1. 기준가 설정 (주말이면 1.5배)
    multiplier = 1.5 if is_weekend else 1.0
    current_price = base_price * multiplier
    print(f"--- [계산 시작] ---")
    print(f"💰 기준 가격: {int(current_price)}원 (주말여부: {is_weekend})")

    # 2. 날씨 할인율 (비 올 확률)
    weather_discount = 0.0
    if rain_prob >= 70:
        weather_discount = 0.6
    elif rain_prob >= 50:
        weather_discount = 0.3
    elif rain_prob >= 30:
        weather_discount = 0.1
    
    print(f"☔️ 강수 확률 {rain_prob}% -> 날씨 할인율: {int(weather_discount*100)}%")

    # 3. 임박 티타임 할인율 (남은 시간)
    time_discount = 0.0
    if minutes_left <= 30:
        time_discount = 0.5
    elif minutes_left <= 60:
        time_discount = 0.3
    elif minutes_left <= 180:
        time_discount = 0.2
        
    print(f"⏰ 티업 {minutes_left}분 전 -> 임박 할인율: {int(time_discount*100)}%")

    # 4. 중복 할인 처리 (날씨 + 임박*0.5)
    # 임박 할인은 50%만 적용
    final_discount = weather_discount + (time_discount * 0.5)
    
    # 최종 가격 계산
    final_price = current_price * (1 - final_discount)
    
    return int(final_price), int(final_discount * 100)

# ==========================================
# 사용자 시뮬레이션 (값을 바꿔가며 테스트해보세요)
# ==========================================
MY_BASE_PRICE = 200000  # 평일 20만원
IS_SATURDAY = True      # 주말인가요?
RAIN_TODAY = 60         # 비 올 확률 60%
TIME_LEFT = 45          # 티업 45분 전

# 계산기 실행
final_price, total_rate = calculate_price(MY_BASE_PRICE, IS_SATURDAY, RAIN_TODAY, TIME_LEFT)

print(f"-------------------")
print(f"✅ 최종 권장 가격: {final_price}원")
print(f"📉 총 할인율: {total_rate}%")
print(f"-------------------")