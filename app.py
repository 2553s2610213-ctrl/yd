import streamlit as st

st.set_page_config(page_title="오늘의 똥 평가", page_icon="💩")

st.title("💩 오늘의 똥 평가 앱")

st.write("오늘의 상태를 선택해보세요.")

color = st.selectbox(
    "색깔",
    ["갈색", "노란색", "초록색", "검은색"]
)

shape = st.selectbox(
    "모양",
    ["바나나형", "딱딱함", "묽음", "조각조각"]
)

pain = st.radio(
    "배가 아팠나요?",
    ["아니오", "조금", "많이"]
)

st.divider()

score = 100
message = ""

# 점수 계산
if color != "갈색":
    score -= 20

if shape == "딱딱함":
    score -= 10
elif shape == "묽음":
    score -= 20
elif shape == "조각조각":
    score -= 15

if pain == "조금":
    score -= 10
elif pain == "많이":
    score -= 25

# 결과 메시지
if score >= 80:
    message = "아주 건강한 💩 입니다!"
elif score >= 60:
    message = "괜찮은 상태입니다 🙂"
else:
    message = "물 많이 마시고 건강 관리하세요 😢"

st.subheader("📊 결과")

st.metric("건강 점수", f"{score}점")

st.success(message)

st.caption("※ 재미용 앱입니다.")
