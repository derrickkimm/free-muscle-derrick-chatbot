"""
Free Muscle Derrick Chatbot
Rule-based fitness chatbot logic for a Flask portfolio project.

This file is designed to be imported by app.py:
    from chatbot import bot_response, calculate_bmi_data

Main function:
    bot_response(user_input: str) -> str

Notes:
- This is not medical advice.
- It gives beginner-friendly general fitness guidance.
- If user mentions injury, severe pain, illness, medication, etc., it recommends professional help.
"""

import random
import re
from datetime import datetime


# -----------------------------
# Safety / medical boundaries
# -----------------------------
MEDICAL_KEYWORDS = [
    "심한 통증", "가슴 통증", "호흡곤란", "어지러", "실신", "기절", "피가", "골절", "찢어", "붓기",
    "부상", "다쳤", "아파", "통증", "pain", "injury", "doctor", "병원", "의사", "약", "medication",
    "당뇨", "고혈압", "심장", "천식", "임신", "수술", "디스크", "허리디스크", "목디스크",
    "섭식장애", "폭식", "거식", "토할", "토함", "depression", "우울", "불안", "공황"
]

SAFETY_RESPONSE = (
    "운동 중 통증, 부상, 질병, 약 복용, 심한 어지러움 또는 호흡곤란이 있다면 운동을 중단하고 "
    "의사, 물리치료사, 또는 공인 트레이너와 상담하는 것이 안전합니다.\n\n"
    "일반적인 팁:\n"
    "- 날카로운 통증이 있으면 즉시 중단\n"
    "- 통증 부위는 무리하지 않기\n"
    "- 가벼운 스트레칭도 통증이 심하면 하지 않기\n"
    "- 증상이 계속되면 전문가에게 확인하기"
)


# -----------------------------
# Utility functions
# -----------------------------
def normalize(text: str) -> str:
    """Lowercase and remove excessive spaces."""
    return re.sub(r"\s+", " ", text.lower().strip())


def contains_any(text: str, keywords: list[str]) -> bool:
    return any(keyword.lower() in text for keyword in keywords)


def format_list(title: str, items: list[str]) -> str:
    bullet_items = "\n".join(f"- {item}" for item in items)
    return f"{title}\n{bullet_items}"


def calculate_bmi(height_cm: float, weight_kg: float) -> dict:
    """Return BMI data as a dictionary for Flask route or future use."""
    if height_cm <= 0 or weight_kg <= 0:
        raise ValueError("Height and weight must be positive numbers.")

    height_m = height_cm / 100
    bmi = weight_kg / (height_m ** 2)

    if bmi < 18.5:
        category = "저체중"
        advice = "근력운동과 충분한 식사를 통해 건강하게 체중을 늘리는 것을 고려해보세요."
    elif bmi < 25:
        category = "정상 체중"
        advice = "현재 범위는 일반적으로 정상으로 분류됩니다. 꾸준한 운동과 균형 잡힌 식단을 유지하세요."
    elif bmi < 30:
        category = "과체중"
        advice = "가벼운 칼로리 조절, 걷기, 근력운동을 함께 시작하면 좋습니다."
    else:
        category = "비만"
        advice = "무리한 다이어트보다 전문가 상담과 함께 안전한 운동/식단 계획을 세우는 것이 좋습니다."

    return {
        "bmi": round(bmi, 1),
        "category": category,
        "advice": advice,
    }


# -----------------------------
# Large knowledge base
# Each item has keywords + answers.
# Add more items by appending another dictionary.
# -----------------------------
KNOWLEDGE_BASE = [
    {
        "name": "greeting",
        "keywords": ["안녕", "hello", "hi", "hey", "반가워", "시작"],
        "answers": [
            "안녕하세요! 저는 Free Muscle Derrick Fitness Assistant입니다. 운동 루틴, 식단, BMI, 다이어트, 벌크업, 단백질, 유산소에 대해 물어보세요.",
            "반갑습니다! 오늘 목표가 체중감량, 근육증가, 건강관리 중 무엇인지 알려주시면 더 맞춤형으로 도와드릴게요."
        ]
    },
    {
        "name": "weight_loss",
        "keywords": ["다이어트", "체중감량", "살빼", "살 빼", "감량", "weight loss", "cutting", "컷팅"],
        "answers": [
            "체중감량의 핵심은 칼로리 적자입니다. 너무 굶기보다 하루 섭취량을 조금 줄이고, 단백질을 충분히 먹으며, 주 3~5회 운동을 유지하는 것이 좋습니다.\n\n추천 루틴:\n- 근력운동 주 3회\n- 걷기/자전거 20~40분 주 3~5회\n- 음료수, 야식, 과자 줄이기\n- 체중은 매일보다 주간 평균으로 보기",
            "다이어트는 식단 70%, 운동 30%처럼 느껴질 수 있습니다. 중요한 건 꾸준함입니다.\n\n실천 팁:\n- 매 끼니 단백질 포함\n- 밥 양 조금 줄이기\n- 튀김/당류 줄이기\n- 하루 7천~1만 보 걷기\n- 주 2~4회 근력운동"
        ]
    },
    {
        "name": "muscle_gain",
        "keywords": ["근육", "근육증가", "근육 키우", "벌크", "bulk", "bulking", "muscle gain", "몸 키우"],
        "answers": [
            "근육을 키우려면 운동, 영양, 휴식이 모두 필요합니다.\n\n핵심 원칙:\n- 점진적 과부하: 무게/횟수/세트를 조금씩 증가\n- 단백질 충분히 섭취\n- 하루 7~9시간 수면\n- 같은 부위는 최소 48시간 회복\n- 스쿼트, 벤치프레스, 데드리프트, 풀업 같은 복합운동 활용",
            "벌크업은 무조건 많이 먹는 것이 아니라, 운동 성과를 올릴 만큼만 조금 더 먹는 것입니다.\n\n추천:\n- 평소보다 200~400kcal 정도 더 섭취\n- 체중 1kg당 단백질 약 1.6g 전후 목표\n- 주 3~5회 근력운동\n- 매주 운동 기록하기"
        ]
    },
    {
        "name": "beginner_workout",
        "keywords": ["초보", "처음", "beginner", "입문", "처음 운동", "운동 시작"],
        "answers": [
            "초보자는 무리하지 않고 자세와 습관을 만드는 것이 가장 중요합니다.\n\n초보자 주 3회 루틴:\n월/수/금 또는 화/목/토\n- 스쿼트 3세트\n- 푸쉬업 3세트\n- 덤벨 로우 또는 밴드 로우 3세트\n- 런지 2~3세트\n- 플랭크 3세트\n\n처음에는 가벼운 강도로 시작하세요.",
            "운동 초보자 팁:\n- 첫 2주는 몸 적응 기간으로 생각하기\n- 근육통이 심하면 하루 쉬기\n- 무게보다 자세 먼저\n- 30~45분 정도로 짧게 시작\n- 기록을 남기면 성장 확인이 쉬워집니다."
        ]
    },
    {
        "name": "workout_routine",
        "keywords": ["운동 루틴", "루틴", "workout routine", "운동계획", "운동 계획", "프로그램"],
        "answers": [
            "기본 주 4일 루틴 예시:\n\n월: 상체 Push\n- 벤치프레스 또는 푸쉬업\n- 숄더프레스\n- 딥스 또는 삼두 운동\n\n화: 하체\n- 스쿼트\n- 런지\n- 힙브릿지\n- 카프레이즈\n\n목: 상체 Pull\n- 풀업 또는 랫풀다운\n- 덤벨 로우\n- 페이스풀\n- 이두 컬\n\n금: 전신 + 코어\n- 데드리프트 변형\n- 플랭크\n- 레그레이즈\n- 가벼운 유산소",
            "시간이 적다면 주 3회 전신 루틴이 좋습니다.\n\nDay A:\n- 스쿼트\n- 푸쉬업\n- 로우\n- 플랭크\n\nDay B:\n- 런지\n- 숄더프레스\n- 랫풀다운/풀업\n- 크런치\n\nA/B/A, 다음 주 B/A/B로 반복하세요."
        ]
    },
    {
        "name": "home_workout",
        "keywords": ["홈트", "집에서", "home workout", "맨몸", "기구 없이", "no equipment"],
        "answers": [
            "기구 없이 하는 홈트 루틴:\n\n- 스쿼트 15회 x 3세트\n- 푸쉬업 8~15회 x 3세트\n- 런지 10회씩 x 3세트\n- 힙브릿지 15회 x 3세트\n- 플랭크 30초 x 3세트\n- 버피 8~10회 x 2세트\n\n쉬는 시간은 45~90초 정도로 시작하세요.",
            "집에서 운동할 때는 강도 조절이 중요합니다. 쉬우면 반복 횟수를 늘리고, 어렵다면 무릎 푸쉬업처럼 쉬운 버전으로 바꾸세요."
        ]
    },
    {
        "name": "gym_workout",
        "keywords": ["헬스장", "gym", "웨이트", "기구", "머신", "헬스"],
        "answers": [
            "헬스장 초보자 루틴:\n\n- 레그프레스 3세트\n- 체스트프레스 3세트\n- 랫풀다운 3세트\n- 시티드 로우 3세트\n- 숄더프레스 머신 2~3세트\n- 플랭크 3세트\n\n머신은 자세를 배우기 쉬워서 초보자에게 좋습니다.",
            "헬스장에서는 처음부터 무거운 중량보다 안전한 자세를 우선하세요. 10~12회 정도 가능한 무게로 2~4세트부터 시작하면 좋습니다."
        ]
    },
    {
        "name": "diet_general",
        "keywords": ["식단", "diet", "meal", "음식", "뭐 먹", "먹어야", "식사"],
        "answers": [
            "균형 잡힌 식단 예시:\n\n아침:\n- 계란 2개\n- 오트밀 또는 통곡물 빵\n- 과일\n\n점심:\n- 닭가슴살/생선/두부\n- 현미밥 또는 고구마\n- 채소\n\n저녁:\n- 연어/계란/두부\n- 샐러드\n- 탄수화물은 목표에 맞게 조절\n\n간식:\n- 그릭요거트, 견과류, 과일",
            "좋은 식단은 극단적인 제한보다 지속 가능해야 합니다. 단백질, 탄수화물, 지방, 채소를 균형 있게 먹고, 단 음료와 과식 빈도를 줄이는 것이 좋습니다."
        ]
    },
    {
        "name": "protein",
        "keywords": ["단백질", "protein", "프로틴", "닭가슴살", "계란", "그릭요거트"],
        "answers": [
            "단백질은 근육 회복과 성장에 중요합니다.\n\n좋은 단백질 음식:\n- 닭가슴살\n- 계란\n- 생선\n- 소고기/돼지고기 살코기\n- 두부/콩\n- 그릭요거트\n- 우유\n- 프로틴 파우더\n\n운동하는 사람은 체중 1kg당 약 1.6g 전후를 목표로 많이 잡습니다.",
            "프로틴 파우더는 필수는 아니지만, 음식으로 단백질을 채우기 어려울 때 편리합니다. 식사를 먼저 챙기고 부족한 부분을 보충제로 채우는 방식이 좋습니다."
        ]
    },
    {
        "name": "carbs",
        "keywords": ["탄수화물", "carb", "carbs", "밥", "고구마", "오트밀"],
        "answers": [
            "탄수화물은 운동 에너지에 중요합니다. 다이어트 중에도 완전히 끊기보다 양과 종류를 조절하는 것이 좋습니다.\n\n좋은 탄수화물:\n- 현미밥\n- 고구마\n- 감자\n- 오트밀\n- 통곡물 빵\n- 과일",
            "운동 전에는 바나나, 고구마, 오트밀처럼 소화가 비교적 쉬운 탄수화물이 도움이 될 수 있습니다."
        ]
    },
    {
        "name": "fat",
        "keywords": ["지방", "healthy fat", "좋은 지방", "아보카도", "견과류", "올리브오일"],
        "answers": [
            "지방도 몸에 필요한 영양소입니다. 다이어트 중에도 너무 낮추면 지속하기 어렵습니다.\n\n좋은 지방 식품:\n- 아보카도\n- 견과류\n- 올리브오일\n- 연어\n- 계란 노른자\n- 땅콩버터 소량"
        ]
    },
    {
        "name": "cardio",
        "keywords": ["유산소", "cardio", "런닝", "조깅", "걷기", "자전거", "줄넘기", "수영"],
        "answers": [
            "유산소 운동은 체지방 감량과 심폐지구력 향상에 좋습니다.\n\n추천:\n- 빠르게 걷기\n- 조깅\n- 자전거\n- 수영\n- 줄넘기\n- 계단 오르기\n\n초보자는 20~30분 걷기부터 시작하고, 익숙해지면 시간이나 강도를 올리세요.",
            "다이어트 목적이라면 유산소만 하기보다 근력운동도 함께 해야 체형이 더 좋아지고 근손실을 줄일 수 있습니다."
        ]
    },
    {
        "name": "hiit",
        "keywords": ["hiit", "인터벌", "고강도", "고강도 인터벌"],
        "answers": [
            "HIIT는 짧은 시간에 강도 높게 운동하는 방식입니다.\n\n예시:\n- 30초 빠르게 뛰기\n- 60초 천천히 걷기\n- 6~10라운드 반복\n\n주의: 초보자나 관절/심장 문제가 있는 경우 무리하지 말고 낮은 강도부터 시작하세요."
        ]
    },
    {
        "name": "abs",
        "keywords": ["복근", "abs", "six pack", "식스팩", "뱃살", "배살"],
        "answers": [
            "복근을 보이게 하려면 복근 운동 + 체지방 감량이 필요합니다.\n\n추천 복근 운동:\n- 플랭크\n- 크런치\n- 레그레이즈\n- 바이시클 크런치\n- 마운틴 클라이머\n\n중요: 복근 운동만으로 뱃살이 특정 부위만 빠지지는 않습니다. 전체 체지방을 줄여야 합니다.",
            "식스팩은 복근 크기와 낮은 체지방률이 함께 필요합니다. 식단 관리, 전신 근력운동, 유산소를 같이 하세요."
        ]
    },
    {
        "name": "chest",
        "keywords": ["가슴", "chest", "벤치", "벤치프레스", "푸쉬업", "push up", "pushup"],
        "answers": [
            "가슴 운동 추천:\n\n- 푸쉬업\n- 벤치프레스\n- 덤벨프레스\n- 인클라인 프레스\n- 체스트 플라이\n\n초보자는 푸쉬업과 머신 체스트프레스부터 시작하면 좋습니다.",
            "가슴 운동 팁: 어깨가 너무 앞으로 말리지 않게 하고, 견갑을 안정적으로 잡은 상태에서 천천히 반복하세요."
        ]
    },
    {
        "name": "back",
        "keywords": ["등", "back", "풀업", "랫풀다운", "로우", "row", "pull up"],
        "answers": [
            "등 운동 추천:\n\n- 풀업 또는 어시스트 풀업\n- 랫풀다운\n- 시티드 로우\n- 덤벨 로우\n- 바벨 로우\n- 페이스풀\n\n등 운동은 팔로만 당기기보다 등으로 당기는 느낌을 연습하세요.",
            "등 운동 자세 팁: 허리를 과하게 꺾지 말고, 가슴을 살짝 열고, 팔꿈치를 몸쪽으로 당긴다는 느낌으로 해보세요."
        ]
    },
    {
        "name": "legs",
        "keywords": ["하체", "다리", "leg", "legs", "스쿼트", "런지", "허벅지", "엉덩이", "힙"],
        "answers": [
            "하체 운동 추천:\n\n- 스쿼트\n- 런지\n- 레그프레스\n- 힙브릿지\n- 루마니안 데드리프트\n- 레그컬\n- 카프레이즈\n\n하체 운동은 칼로리 소모도 크고 전신 체력 향상에 좋습니다.",
            "스쿼트 팁: 무릎이 안쪽으로 무너지지 않게 하고, 발 전체로 바닥을 밀며 일어나세요."
        ]
    },
    {
        "name": "shoulders",
        "keywords": ["어깨", "shoulder", "숄더", "레터럴", "사레레", "측면어깨"],
        "answers": [
            "어깨 운동 추천:\n\n- 숄더프레스\n- 사이드 레터럴 레이즈\n- 프론트 레이즈\n- 리어 델트 플라이\n- 페이스풀\n\n어깨는 부상 위험이 있으니 너무 무겁게 하기보다 정확한 자세로 반복하세요.",
            "넓은 어깨를 원한다면 측면 삼각근 운동인 사이드 레터럴 레이즈를 꾸준히 하고, 등 운동도 함께 해야 상체 라인이 좋아집니다."
        ]
    },
    {
        "name": "arms",
        "keywords": ["팔", "이두", "삼두", "arm", "arms", "biceps", "triceps", "컬", "딥스"],
        "answers": [
            "팔 운동 추천:\n\n이두:\n- 덤벨 컬\n- 바벨 컬\n- 해머 컬\n\n삼두:\n- 딥스\n- 케이블 푸쉬다운\n- 오버헤드 익스텐션\n\n팔은 가슴/등 운동에서도 사용되므로 과훈련을 조심하세요.",
            "팔을 키우려면 이두뿐 아니라 삼두도 중요합니다. 팔 둘레에서 삼두가 차지하는 비중이 크기 때문입니다."
        ]
    },
    {
        "name": "core",
        "keywords": ["코어", "core", "플랭크", "plank", "허리 안정"],
        "answers": [
            "코어 운동 추천:\n\n- 플랭크\n- 사이드 플랭크\n- 데드버그\n- 버드독\n- 팔로프 프레스\n\n코어는 복근뿐 아니라 허리와 골반 안정성에도 중요합니다."
        ]
    },
    {
        "name": "stretching",
        "keywords": ["스트레칭", "stretch", "유연성", "워밍업", "cool down", "쿨다운"],
        "answers": [
            "운동 전에는 동적 스트레칭, 운동 후에는 정적 스트레칭이 좋습니다.\n\n운동 전:\n- 팔 돌리기\n- 런지 워크\n- 가벼운 스쿼트\n- 고관절 돌리기\n\n운동 후:\n- 햄스트링 스트레칭\n- 가슴/어깨 스트레칭\n- 허벅지 앞쪽 스트레칭\n- 종아리 스트레칭",
            "스트레칭은 부상 예방과 회복에 도움이 됩니다. 단, 통증이 있는 상태에서 억지로 늘리지는 마세요."
        ]
    },
    {
        "name": "rest_recovery",
        "keywords": ["휴식", "회복", "rest", "recovery", "수면", "sleep", "잠", "근육통"],
        "answers": [
            "근육은 운동 중이 아니라 회복할 때 성장합니다.\n\n회복 팁:\n- 하루 7~9시간 수면\n- 같은 부위는 매일 하지 않기\n- 단백질과 탄수화물 섭취\n- 물 충분히 마시기\n- 가벼운 산책이나 스트레칭으로 회복 돕기",
            "근육통이 심하면 무리하지 말고 하루 쉬어도 됩니다. 쉬는 것도 운동 계획의 일부입니다."
        ]
    },
    {
        "name": "supplements",
        "keywords": ["보충제", "supplement", "크레아틴", "creatine", "프로틴 파우더", "pre workout", "프리워크아웃"],
        "answers": [
            "보충제는 식단을 대체하는 것이 아니라 부족한 부분을 보충하는 용도입니다.\n\n많이 쓰는 보충제:\n- 프로틴 파우더: 단백질 보충\n- 크레아틴: 고강도 운동 수행에 도움 가능\n- 카페인/프리워크아웃: 집중도 도움 가능\n- 멀티비타민: 부족한 영양 보완\n\n건강 문제나 약 복용 중이면 전문가와 상담하세요.",
            "크레아틴은 많은 운동인이 사용하는 보충제입니다. 다만 개인 건강 상태에 따라 다를 수 있으니, 신장 질환이나 약 복용이 있으면 전문가에게 확인하세요."
        ]
    },
    {
        "name": "water",
        "keywords": ["물", "수분", "water", "hydration", "마셔", "탈수"],
        "answers": [
            "수분 섭취는 운동 성과와 회복에 중요합니다.\n\n팁:\n- 운동 전 물 마시기\n- 운동 중 조금씩 마시기\n- 땀을 많이 흘리면 더 보충\n- 소변 색이 너무 진하면 수분 부족일 수 있음\n\n카페인 음료만으로 수분을 채우기보다 물도 함께 마시세요."
        ]
    },
    {
        "name": "calories",
        "keywords": ["칼로리", "calorie", "calories", "열량", "기초대사량", "tdee", "bmr"],
        "answers": [
            "체중 변화의 기본 원리:\n\n- 먹는 칼로리 > 쓰는 칼로리 = 체중 증가\n- 먹는 칼로리 < 쓰는 칼로리 = 체중 감량\n- 먹는 칼로리 ≈ 쓰는 칼로리 = 체중 유지\n\n다이어트는 너무 극단적으로 줄이는 것보다 조금씩 줄이는 것이 지속하기 쉽습니다.",
            "기초대사량(BMR)은 가만히 있어도 몸이 사용하는 에너지입니다. 실제 하루 소비량은 활동량까지 포함한 TDEE를 봐야 합니다."
        ]
    },
    {
        "name": "bmi",
        "keywords": ["bmi", "체질량", "비만도", "키 몸무게"],
        "answers": [
            "BMI 공식은 체중(kg) ÷ 키(m)의 제곱입니다.\n\n예시:\n70kg, 175cm라면\n70 ÷ (1.75 × 1.75) = 22.9\n\nBMI는 간단한 지표라서 근육량이 많은 사람에게는 정확하지 않을 수 있습니다.",
            "BMI는 체중과 키만으로 계산하는 지표입니다. 체지방률, 근육량, 허리둘레까지 함께 보면 더 정확한 건강 판단에 도움이 됩니다."
        ]
    },
    {
        "name": "body_fat",
        "keywords": ["체지방률", "body fat", "체지방", "인바디", "inbody"],
        "answers": [
            "체지방률은 몸무게 중 지방이 차지하는 비율입니다. BMI보다 체형 변화 파악에 더 도움이 될 수 있습니다.\n\n체지방 줄이는 방법:\n- 칼로리 적자\n- 단백질 충분히 섭취\n- 근력운동 유지\n- 유산소 추가\n- 수면 관리\n\n인바디는 참고용으로 보고, 같은 조건에서 측정하는 것이 좋습니다."
        ]
    },
    {
        "name": "pre_workout_meal",
        "keywords": ["운동 전", "운동전에", "pre workout", "운동 전 식사", "운동전"],
        "answers": [
            "운동 전 식사는 에너지를 주는 것이 목적입니다.\n\n추천:\n- 바나나\n- 오트밀\n- 고구마\n- 밥 조금 + 단백질\n- 물 충분히 마시기\n\n운동 직전에는 너무 기름지거나 무거운 음식은 피하는 것이 좋습니다."
        ]
    },
    {
        "name": "post_workout_meal",
        "keywords": ["운동 후", "운동후", "post workout", "운동 후 식사", "운동 끝나고"],
        "answers": [
            "운동 후에는 회복을 위해 단백질과 탄수화물을 챙기면 좋습니다.\n\n예시:\n- 닭가슴살 + 밥\n- 계란 + 고구마\n- 그릭요거트 + 과일\n- 생선 + 현미밥\n- 단백질 쉐이크 + 바나나\n\n운동 후 바로 못 먹어도 하루 전체 섭취량이 더 중요합니다."
        ]
    },
    {
        "name": "motivation",
        "keywords": ["동기", "motivation", "포기", "하기 싫", "귀찮", "의지", "꾸준"],
        "answers": [
            "운동 동기부여:\n\n완벽하게 시작할 필요는 없습니다. 오늘 10분이라도 움직이면 어제보다 발전한 것입니다.\n\n팁:\n- 너무 큰 목표보다 작은 목표부터\n- 운동 기록 남기기\n- 주 3회만 지켜도 성공\n- 쉬운 운동복으로 바로 시작하기\n- 결과보다 습관을 먼저 만들기",
            "몸은 하루아침에 바뀌지 않지만, 꾸준함은 반드시 결과를 만듭니다. 오늘 한 세트만 해도 시작한 것입니다."
        ]
    },
    {
        "name": "sets_reps",
        "keywords": ["세트", "반복", "몇번", "몇 회", "reps", "sets", "횟수"],
        "answers": [
            "목표별 세트/반복 수 추천:\n\n근육 증가:\n- 8~12회 x 3~4세트\n\n근지구력:\n- 12~20회 x 2~4세트\n\n근력 향상:\n- 3~6회 x 3~5세트\n\n초보자는 10~12회 가능한 무게로 시작하세요.",
            "세트 사이 휴식은 보통 60~120초 정도가 무난합니다. 무거운 복합운동은 2~3분 쉬어도 괜찮습니다."
        ]
    },
    {
        "name": "progressive_overload",
        "keywords": ["점진적 과부하", "progressive overload", "무게 늘", "중량", "성장 안", "정체기"],
        "answers": [
            "점진적 과부하는 근육 성장을 위한 핵심 원칙입니다.\n\n방법:\n- 무게를 조금 늘리기\n- 같은 무게로 반복 횟수 늘리기\n- 세트 수 늘리기\n- 자세와 가동범위 개선\n- 쉬는 시간 조금 줄이기\n\n매주 아주 조금씩 발전하는 것이 중요합니다.",
            "정체기가 오면 운동 기록을 확인하세요. 같은 무게와 횟수를 오래 반복했다면, 무게/횟수/세트 중 하나를 조금씩 올려보세요."
        ]
    },
    {
        "name": "plateau",
        "keywords": ["정체기", "plateau", "몸무게 안 빠", "변화가 없어", "근육 안 커", "안 늘어"],
        "answers": [
            "정체기는 흔합니다. 해결 방법:\n\n체중감량 정체기:\n- 실제 섭취량 다시 확인\n- 걸음 수 늘리기\n- 수면 확인\n- 2~3주 평균으로 보기\n\n근육증가 정체기:\n- 운동 기록 확인\n- 중량/횟수 조금 증가\n- 단백질과 칼로리 확인\n- 휴식 부족 확인"
        ]
    },
    {
        "name": "fast_results",
        "keywords": ["빨리", "빠르게", "fast", "한달", "1달", "2주", "단기간", "급하게"],
        "answers": [
            "빠른 결과를 원할 수 있지만 너무 급하면 부상이나 요요가 올 수 있습니다.\n\n현실적인 목표:\n- 체중감량: 주당 0.25~0.75kg 정도\n- 근육증가: 몇 달 이상 꾸준히 필요\n- 운동 습관: 최소 4~8주 유지\n\n빠른 것보다 꾸준한 것이 더 안전하고 효과적입니다."
        ]
    },
    {
        "name": "women_fitness",
        "keywords": ["여자", "여성", "female", "women", "woman"],
        "answers": [
            "여성도 근력운동을 하면 체형 관리, 건강, 자신감 향상에 도움이 됩니다.\n\n추천 운동:\n- 스쿼트\n- 런지\n- 힙브릿지\n- 덤벨 로우\n- 푸쉬업\n- 플랭크\n\n근력운동을 한다고 갑자기 몸이 너무 커지지는 않습니다."
        ]
    },
    {
        "name": "men_fitness",
        "keywords": ["남자", "남성", "male", "men", "man"],
        "answers": [
            "남성 피트니스 목표는 보통 근육 증가, 체지방 감량, 체력 향상입니다.\n\n추천:\n- 주 3~5회 근력운동\n- 가슴, 등, 하체, 어깨를 균형 있게 운동\n- 단백질 충분히 섭취\n- 술과 야식 줄이기\n- 충분한 수면"
        ]
    },
    {
        "name": "student_fitness",
        "keywords": ["학생", "student", "학교", "공부", "시험기간"],
        "answers": [
            "학생에게 좋은 운동 습관:\n\n- 하루 20~30분 걷기\n- 주 3회 홈트\n- 오래 앉아있으면 중간중간 스트레칭\n- 물 자주 마시기\n- 밤늦게 과식 줄이기\n\n운동은 공부 집중력과 스트레스 관리에도 도움이 됩니다."
        ]
    },
    {
        "name": "busy_schedule",
        "keywords": ["시간 없어", "바빠", "busy", "짧게", "10분", "15분", "quick workout"],
        "answers": [
            "시간이 없을 때 15분 루틴:\n\n3라운드 반복:\n- 스쿼트 15회\n- 푸쉬업 10회\n- 런지 10회씩\n- 플랭크 30초\n- 제자리 뛰기 30초\n\n짧아도 꾸준히 하면 운동 습관을 유지하는 데 좋습니다."
        ]
    },
    {
        "name": "equipment",
        "keywords": ["덤벨", "바벨", "밴드", "기구", "equipment", "dumbbell", "barbell", "resistance band"],
        "answers": [
            "운동 기구별 추천:\n\n덤벨:\n- 덤벨프레스\n- 덤벨 로우\n- 숄더프레스\n- 런지\n\n밴드:\n- 밴드 로우\n- 밴드 풀어파트\n- 밴드 스쿼트\n\n바벨:\n- 스쿼트\n- 벤치프레스\n- 데드리프트\n\n초보자는 덤벨과 머신부터 시작해도 충분합니다."
        ]
    },
    {
        "name": "deadlift",
        "keywords": ["데드리프트", "deadlift"],
        "answers": [
            "데드리프트는 등, 엉덩이, 햄스트링, 코어를 사용하는 강력한 운동입니다.\n\n기본 팁:\n- 허리를 둥글게 말지 않기\n- 바를 몸 가까이 유지\n- 엉덩이와 다리로 밀기\n- 가벼운 무게로 자세 먼저 연습\n\n허리 통증이 있으면 전문가에게 자세를 확인받는 것이 좋습니다."
        ]
    },
    {
        "name": "squat",
        "keywords": ["스쿼트", "squat"],
        "answers": [
            "스쿼트는 하체와 코어를 강화하는 대표 운동입니다.\n\n자세 팁:\n- 발은 어깨너비 정도\n- 무릎이 안쪽으로 무너지지 않게\n- 발 전체로 바닥 밀기\n- 허리는 중립 유지\n- 가능한 범위에서 천천히 내려가기"
        ]
    },
    {
        "name": "bench_press",
        "keywords": ["벤치프레스", "bench press", "bench"],
        "answers": [
            "벤치프레스는 가슴, 삼두, 어깨 전면을 사용하는 운동입니다.\n\n팁:\n- 견갑을 안정적으로 잡기\n- 발은 바닥에 고정\n- 바를 통제하면서 내리기\n- 너무 넓거나 좁은 그립 피하기\n- 처음에는 보조자나 머신 활용"
        ]
    },
    {
        "name": "pullup",
        "keywords": ["풀업", "턱걸이", "pullup", "pull up", "chin up"],
        "answers": [
            "풀업은 등과 팔을 강화하는 좋은 운동입니다.\n\n초보자 방법:\n- 어시스트 풀업 머신\n- 밴드 보조 풀업\n- 네거티브 풀업\n- 랫풀다운으로 기본 힘 만들기\n\n처음에는 1개도 어려운 것이 정상입니다."
        ]
    },
    {
        "name": "pushup",
        "keywords": ["푸쉬업", "팔굽혀펴기", "pushup", "push up"],
        "answers": [
            "푸쉬업은 가슴, 어깨, 삼두, 코어를 사용하는 좋은 맨몸 운동입니다.\n\n난이도 조절:\n- 쉬움: 벽 푸쉬업, 무릎 푸쉬업\n- 기본: 일반 푸쉬업\n- 어려움: 디클라인 푸쉬업, 다이아몬드 푸쉬업\n\n몸통이 처지지 않게 코어를 잡으세요."
        ]
    },
    {
        "name": "running",
        "keywords": ["달리기", "running", "run", "조깅", "러닝"],
        "answers": [
            "달리기 초보자 팁:\n\n- 처음에는 걷기+조깅 반복\n- 주 2~3회부터 시작\n- 무릎 통증이 있으면 강도 줄이기\n- 좋은 신발 착용\n- 운동 후 종아리와 햄스트링 스트레칭\n\n예시: 1분 뛰고 2분 걷기 x 8라운드"
        ]
    },
    {
        "name": "walking",
        "keywords": ["걷기", "walking", "만보", "걸음", "steps"],
        "answers": [
            "걷기는 가장 접근하기 쉬운 운동입니다.\n\n추천:\n- 하루 7천~1만 보 목표\n- 식후 10~15분 걷기\n- 엘리베이터 대신 계단 조금 사용\n- 빠르게 걷기 20~40분\n\n다이어트와 건강관리 모두에 좋습니다."
        ]
    },
    {
        "name": "meal_prep",
        "keywords": ["밀프렙", "meal prep", "도시락", "식단 준비", "준비식"],
        "answers": [
            "밀프렙은 식단을 꾸준히 지키는 데 도움이 됩니다.\n\n쉬운 구성:\n- 단백질: 닭가슴살, 계란, 두부, 생선\n- 탄수화물: 현미밥, 고구마, 감자\n- 채소: 브로콜리, 샐러드, 파프리카\n- 지방: 견과류, 올리브오일 조금\n\n3~4일치만 준비하면 신선도 관리가 쉽습니다."
        ]
    },
    {
        "name": "snacks",
        "keywords": ["간식", "snack", "야식", "배고파", "출출"],
        "answers": [
            "운동/다이어트 중 간식 추천:\n\n- 그릭요거트\n- 삶은 계란\n- 과일\n- 견과류 소량\n- 단백질 쉐이크\n- 당근/오이 스틱\n- 저지방 우유\n\n야식은 습관적으로 먹는 것인지 진짜 배고픈 것인지 먼저 확인해보세요."
        ]
    },
    {
        "name": "cheat_meal",
        "keywords": ["치팅", "cheat meal", "치트밀", "먹고싶", "피자", "햄버거"],
        "answers": [
            "치트밀은 가끔 즐겨도 괜찮지만, 하루 전체가 과식으로 이어지지 않게 조절하는 것이 좋습니다.\n\n팁:\n- 한 끼만 즐기기\n- 다음 끼니는 다시 평소대로\n- 죄책감보다 균형 잡기\n- 음료수와 디저트까지 과하게 겹치지 않기"
        ]
    },
    {
        "name": "breakfast",
        "keywords": ["아침", "breakfast", "아침식사"],
        "answers": [
            "건강한 아침 식사 예시:\n\n- 계란 2개 + 오트밀 + 바나나\n- 그릭요거트 + 과일 + 견과류\n- 통곡물 토스트 + 계란 + 우유\n- 두부 + 밥 조금 + 김/채소\n\n아침을 꼭 먹어야 하는 건 아니지만, 먹는다면 단백질을 포함하세요."
        ]
    },
    {
        "name": "lunch",
        "keywords": ["점심", "lunch", "점심식사"],
        "answers": [
            "점심 식사 추천:\n\n- 닭가슴살/생선/두부\n- 현미밥 또는 고구마\n- 채소 충분히\n- 국물은 너무 짜지 않게\n\n외식할 때는 튀김보다 구이/찜/샐러드 조합이 좋습니다."
        ]
    },
    {
        "name": "dinner",
        "keywords": ["저녁", "dinner", "저녁식사"],
        "answers": [
            "저녁 식사 추천:\n\n- 생선 또는 두부\n- 샐러드/채소\n- 고구마 또는 밥 소량\n- 계란 또는 그릭요거트\n\n다이어트 중이라도 너무 굶으면 야식으로 이어질 수 있으니 적당히 먹는 것이 좋습니다."
        ]
    },
    {
        "name": "vegetarian",
        "keywords": ["채식", "vegetarian", "vegan", "비건", "두부", "콩"],
        "answers": [
            "채식 위주의 단백질 식품:\n\n- 두부\n- 콩/렌틸콩\n- 병아리콩\n- 템페\n- 두유\n- 그릭요거트/계란: 채식 유형에 따라 가능\n- 식물성 프로틴\n\n비건 식단은 단백질과 비타민 B12 같은 영양소를 더 신경 써야 합니다."
        ]
    },
    {
        "name": "budget_fitness",
        "keywords": ["돈 없어", "저렴", "budget", "cheap", "싸게", "가성비"],
        "answers": [
            "가성비 좋은 피트니스 방법:\n\n운동:\n- 걷기\n- 홈트\n- 공원 운동기구\n- 저렴한 밴드/덤벨\n\n식단:\n- 계란\n- 두부\n- 닭가슴살 대용으로 참치/콩\n- 냉동채소\n- 오트밀\n- 현미밥\n\n비싼 장비 없이도 충분히 시작할 수 있습니다."
        ]
    },
    {
        "name": "tracking",
        "keywords": ["기록", "tracking", "track", "운동 기록", "식단 기록", "progress"],
        "answers": [
            "기록하면 성장이 훨씬 잘 보입니다.\n\n추천 기록:\n- 운동 날짜\n- 운동 종류\n- 무게/횟수/세트\n- 체중 주간 평균\n- 식단 사진 또는 간단 메모\n- 수면 시간\n\n기록은 완벽할 필요 없이 꾸준한 것이 중요합니다."
        ]
    },
    {
        "name": "warmup",
        "keywords": ["워밍업", "warmup", "warm up", "준비운동"],
        "answers": [
            "운동 전 워밍업은 부상 예방과 운동 성과에 도움이 됩니다.\n\n5~10분 예시:\n- 가볍게 걷기 또는 자전거\n- 팔/어깨 돌리기\n- 고관절 돌리기\n- 가벼운 스쿼트\n- 운동할 동작을 빈 무게로 연습"
        ]
    },
    {
        "name": "cooldown",
        "keywords": ["쿨다운", "cooldown", "cool down", "마무리 운동"],
        "answers": [
            "운동 후 쿨다운은 심박수를 천천히 낮추고 회복을 돕습니다.\n\n추천:\n- 5분 천천히 걷기\n- 하체 스트레칭\n- 가슴/등/어깨 스트레칭\n- 깊게 호흡하기\n- 물 마시기"
        ]
    },
    {
        "name": "age_fitness",
        "keywords": ["나이", "age", "40대", "50대", "중년", "나이가"],
        "answers": [
            "나이가 있을수록 운동은 더 중요하지만 강도 조절이 필요합니다.\n\n추천:\n- 걷기, 자전거, 수영처럼 관절 부담 적은 유산소\n- 머신 기반 근력운동\n- 가벼운 중량부터 시작\n- 충분한 워밍업\n- 통증이 있으면 전문가 상담\n\n기저질환이 있다면 운동 전 의사와 상담하는 것이 좋습니다."
        ]
    },
    {
        "name": "office_worker",
        "keywords": ["직장인", "office", "사무직", "앉아", "컴퓨터", "목", "거북목"],
        "answers": [
            "직장인에게 좋은 운동 습관:\n\n- 1시간마다 2~3분 일어나기\n- 목/어깨 스트레칭\n- 점심 후 10분 걷기\n- 주 3회 전신 근력운동\n- 등 운동으로 자세 개선\n\n추천 운동: 밴드 풀어파트, 페이스풀, 덤벨 로우, 플랭크"
        ]
    },
    {
        "name": "travel_workout",
        "keywords": ["여행", "출장", "travel", "hotel", "호텔", "밖에서"],
        "answers": [
            "여행/출장 중 간단 루틴:\n\n- 스쿼트 20회\n- 푸쉬업 10회\n- 런지 10회씩\n- 플랭크 30초\n- 버피 8회\n\n3라운드만 해도 충분히 몸을 움직일 수 있습니다. 식단은 완벽보다 과식만 줄이는 방향으로 가세요."
        ]
    },
    {
        "name": "mobility",
        "keywords": ["가동성", "mobility", "뻣뻣", "고관절", "발목", "어깨 가동성"],
        "answers": [
            "가동성은 관절이 안전하게 움직이는 능력입니다.\n\n추천:\n- 고관절 돌리기\n- 발목 가동성 운동\n- 흉추 회전 스트레칭\n- 어깨 원 그리기\n- 월슬라이드\n\n운동 전 5분만 해도 자세에 도움이 됩니다."
        ]
    },
    {
        "name": "posture",
        "keywords": ["자세", "posture", "라운드숄더", "굽은등", "거북목"],
        "answers": [
            "자세 개선에는 등/후면 어깨/코어 강화가 도움이 됩니다.\n\n추천 운동:\n- 페이스풀\n- 밴드 풀어파트\n- 덤벨 로우\n- 데드버그\n- 플랭크\n- 흉추 스트레칭\n\n오래 앉아있는 습관도 함께 줄여야 합니다."
        ]
    },
    {
        "name": "glutes",
        "keywords": ["엉덩이", "힙업", "glute", "glutes", "hip thrust", "힙쓰러스트"],
        "answers": [
            "힙업/엉덩이 운동 추천:\n\n- 힙브릿지\n- 힙쓰러스트\n- 런지\n- 불가리안 스플릿 스쿼트\n- 루마니안 데드리프트\n- 케이블 킥백\n\n엉덩이 운동은 자극을 느끼기 위해 천천히 반복하는 것이 좋습니다."
        ]
    },
    {
        "name": "fat_loss_myth",
        "keywords": ["부분감량", "뱃살만", "팔뚝살", "허벅지살", "spot reduction"],
        "answers": [
            "특정 부위만 골라서 지방을 빼는 것은 어렵습니다. 복근 운동을 많이 한다고 뱃살만 빠지는 것은 아닙니다.\n\n방법:\n- 전체 칼로리 적자\n- 전신 근력운동\n- 유산소\n- 꾸준한 식단\n\n특정 부위 운동은 그 부위 근육을 강화하는 데 도움 됩니다."
        ]
    },
    {
        "name": "maintenance",
        "keywords": ["유지", "체중 유지", "maintenance", "요요", "다이어트 후"],
        "answers": [
            "체중 유지의 핵심은 다이어트 후에도 지속 가능한 습관을 만드는 것입니다.\n\n추천:\n- 주 3회 운동 유지\n- 단백질 충분히 섭취\n- 체중 주간 평균 확인\n- 야식/음료수 빈도 조절\n- 너무 엄격하게 제한하지 않기\n\n유지는 감량만큼 중요한 단계입니다."
        ]
    },
    {
        "name": "sports_performance",
        "keywords": ["농구", "축구", "football", "basketball", "스포츠", "점프", "민첩성", "agility"],
        "answers": [
            "스포츠 퍼포먼스 향상에는 근력, 파워, 민첩성, 유산소가 모두 필요합니다.\n\n추천:\n- 스쿼트/런지로 하체 근력\n- 점프 스쿼트로 파워\n- 사이드 스텝으로 민첩성\n- 인터벌 러닝으로 체력\n- 코어 운동으로 안정성"
        ]
    },
    {
        "name": "mental_health_general",
        "keywords": ["스트레스", "stress", "기분", "mental", "멘탈", "우울", "불안"],
        "answers": [
            "운동은 스트레스 관리와 기분 전환에 도움이 될 수 있습니다.\n\n추천:\n- 10~20분 걷기\n- 가벼운 스트레칭\n- 너무 강하지 않은 근력운동\n- 햇빛 받으며 산책\n\n우울감이나 불안이 심하거나 오래 지속되면 전문가의 도움을 받는 것이 좋습니다."
        ]
    },
    {
        "name": "Muscle_Derrick",
        "keywords": ["머슬데릭", "머슬", "데릭", "muscle derrick", "김소명"],
        "answers": ["정진."
        ]

    },
    {
        "name": "quit",
        "keywords": ["종료", "bye", "goodbye", "그만", "끝", "나가기"],
        "answers": [
            "Free Muscle Derrick Chat Bot을 이용해주셔서 감사합니다. 건강한 하루 보내세요!",
            "좋은 운동 되세요! 꾸준함이 가장 중요합니다."
        ]
    },
]


# -----------------------------
# Intent-specific tools
# -----------------------------
def get_goal_plan(text: str) -> str | None:
    """More detailed goal plans if user asks for a plan with a goal."""
    if contains_any(text, ["체중감량 계획", "다이어트 계획", "살빼는 계획", "weight loss plan"]):
        return (
            "4주 체중감량 계획:\n\n"
            "Week 1: 습관 만들기\n"
            "- 하루 20분 걷기\n- 단 음료 줄이기\n- 매 끼니 단백질 포함\n\n"
            "Week 2: 운동 추가\n"
            "- 전신 근력운동 주 3회\n- 걷기 30분 주 3~5회\n\n"
            "Week 3: 식단 정리\n"
            "- 야식 줄이기\n- 밥/면 양 조금 조절\n- 채소 늘리기\n\n"
            "Week 4: 유지 가능한 루틴 찾기\n"
            "- 체중 주간 평균 확인\n- 너무 힘든 부분 조정\n- 다음 4주 목표 설정"
        )
    if contains_any(text, ["근육증가 계획", "벌크업 계획", "muscle gain plan", "근육 계획"]):
        return (
            "4주 근육증가 계획:\n\n"
            "Week 1: 자세 익히기\n"
            "- 주 3회 전신운동\n- 운동 기록 시작\n\n"
            "Week 2: 볼륨 유지\n"
            "- 각 운동 3세트\n- 단백질 충분히 섭취\n\n"
            "Week 3: 점진적 과부하\n"
            "- 가능한 운동은 1~2회 반복 추가\n- 자세가 안정되면 중량 소폭 증가\n\n"
            "Week 4: 회복 점검\n"
            "- 수면 7시간 이상 목표\n- 같은 부위 피로가 심하면 세트 조절"
        )
    return None


def extract_bmi_from_text(text: str) -> str | None:
    """Try to calculate BMI from a text like '키 175 몸무게 70 BMI'."""
    if "bmi" not in text and "비만도" not in text:
        return None

    numbers = re.findall(r"\d+(?:\.\d+)?", text)
    if len(numbers) >= 2:
        # Guess height as larger number and weight as smaller if one is above 120
        vals = [float(n) for n in numbers[:2]]
        if vals[0] > 120:
            height, weight = vals[0], vals[1]
        elif vals[1] > 120:
            height, weight = vals[1], vals[0]
        else:
            return None
        try:
            data = calculate_bmi(height, weight)
            return f"BMI 계산 결과:\n- BMI: {data['bmi']}\n- 분류: {data['category']}\n- 조언: {data['advice']}"
        except ValueError:
            return None
    return None


def daily_tip() -> str:
    tips = [
        "오늘의 팁: 운동 기록을 남기면 성장 속도를 더 잘 확인할 수 있습니다.",
        "오늘의 팁: 물을 충분히 마시는 것만으로도 운동 컨디션이 좋아질 수 있습니다.",
        "오늘의 팁: 완벽한 식단보다 지속 가능한 식단이 더 중요합니다.",
        "오늘의 팁: 근육은 휴식할 때 성장합니다. 수면도 운동의 일부입니다.",
        "오늘의 팁: 10분 운동도 0분보다 훨씬 낫습니다.",
        "오늘의 팁: 다이어트 중에도 단백질은 꼭 챙기세요.",
        "오늘의 팁: 운동 전 워밍업 5분은 부상 예방에 도움이 됩니다."
    ]
    return tips[datetime.now().weekday() % len(tips)]


# -----------------------------
# Main chatbot function
# -----------------------------
def bot_response(user_input: str) -> str:
    """Return a chatbot answer based on user input."""
    text = normalize(user_input)

    if not text:
        return "질문을 입력해주세요. 예: '초보자 운동 루틴 추천해줘', '다이어트 식단 알려줘', 'BMI 계산 방법 알려줘'"

    # Safety first
    if contains_any(text, MEDICAL_KEYWORDS):
        # Allow general pain keyword to still be safe; this is intentional.
        return SAFETY_RESPONSE

    # Special commands
    if contains_any(text, ["오늘의 팁", "daily tip", "팁 하나", "랜덤 팁"]):
        return daily_tip()

    # BMI extraction
    bmi_result = extract_bmi_from_text(text)
    if bmi_result:
        return bmi_result

    # Goal plan
    plan = get_goal_plan(text)
    if plan:
        return plan

    # Knowledge base matching
    matched_answers = []
    matched_names = set()

    for item in KNOWLEDGE_BASE:
        if contains_any(text, item["keywords"]):
            if item["name"] not in matched_names:
                matched_answers.append(random.choice(item["answers"]))
                matched_names.add(item["name"])

    # If multiple topics match, combine up to 2 answers so it feels smarter.
    if matched_answers:
        if len(matched_answers) == 1:
            return matched_answers[0]
        return "\n\n---\n\n".join(matched_answers[:2])

    # Default fallback
    return (
        "좋은 질문입니다! 제가 아직 정확히 이해하지 못했어요.\n\n"
        "이런 식으로 질문해보세요:\n"
        "- 초보자 운동 루틴 추천해줘\n"
        "- 다이어트 식단 알려줘\n"
        "- 근육 키우는 법 알려줘\n"
        "- 단백질 음식 추천해줘\n"
        "- 복근 만드는 법 알려줘\n"
        "- 홈트 루틴 알려줘\n"
        "- 운동 후 뭐 먹어야 해?\n"
        "- 유산소 얼마나 해야 해?\n"
        "- 키 175 몸무게 70 BMI 계산해줘\n"
        "- 오늘의 팁 알려줘"
    )


# -----------------------------
# Optional quick test
# -----------------------------
if __name__ == "__main__":
    print("Free Muscle Derrick Chatbot Test Mode")
    print("Type '종료' to quit.\n")

    while True:
        user = input("You: ")
        if user.strip().lower() in ["종료", "quit", "exit"]:
            print("Bot:", bot_response("종료"))
            break
        print("Bot:", bot_response(user))
        print()
