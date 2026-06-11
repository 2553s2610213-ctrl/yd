import streamlit as st
from google import genai
from google.genai import types
from google.genai.errors import APIError

# 페이지 설정
st.set_page_config(page_title="모닝루틴 챗봇 ☀️", page_icon="☀️", layout="centered")
st.title("☀️ 나의 모닝루틴 가이드 챗봇")
st.subheader("활기찬 아침을 위한 맞춤형 루틴을 만들어보세요!")

# Streamlit Secrets에서 API 키 불러오기
try:
    gemini_api_key = st.secrets["GEMINI_API_KEY"]
except KeyError:
    st.error("⚠️ Streamlit Secrets에 'GEMINI_API_KEY'가 설정되지 않았습니다. 로컬이나 배포 환경의 설정을 확인해주세요.")
    st.stop()

# Gemini 클라이언트 초기화 (최신 google-genai 라이브러리 방식)
@st.cache_resource
def get_gemini_client(api_key):
    return genai.Client(api_key=api_key)

try:
    client = get_gemini_client(gemini_api_key)
except Exception as e:
    st.error(f"클라이언트 초기화 중 오류가 발생했습니다: {e}")
    st.stop()

# 세션 상태(Session State)로 채팅 기록 유지
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant", 
            "content": "안녕하세요! 당신의 상쾌한 아침을 도울 모닝루틴 봇입니다. 🌅 현재 지키고 있는 루틴이나, 새로 만들고 싶은 아침 습관이 있다면 말씀해주세요!"
        }
    ]

# 기존 대화 기록 출력
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# 사용자 입력 받기
if user_input := st.chat_input("모닝루틴에 대해 궁금한 점을 물어보세요! (예: 5분 스트레칭 루틴 짜줘)"):
    
    # 1. 사용자 메시지 화면에 표시 및 세션 저장
    st.chat_message("user").write(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # 2. 챗봇 답변 생성 및 화면 표시
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        
        with st.spinner("생각 중... 🪵"):
            try:
                # 모닝루틴에 집중하도록 페르소나(System Instruction) 부여
                system_instruction = (
                    "당신은 아침 시간을 생산적이고 건강하게 만들어주는 '모닝루틴 전문가'입니다. "
                    "사용자의 수면 패턴, 목표, 직업 등을 고려해 실천 가능하고 구체적인 아침 루틴을 제안해주세요. "
                    "답변은 친절하고 격려하는 어조로 작성해주세요."
                )
                
                # 대화 맥락 유지를 위해 이전 기록을 Gemini 형식으로 변환
                # (단, 비용과 컨텍스트 제한을 고려해 최근 대화 위주로 전달하는 것이 좋지만, 여기서는 기본 전체 전달)
                history = []
                for msg in st.session_state.messages[:-1]: # 방금 넣은 user_input 제외한 이전 기록
                    role = "user" if msg["role"] == "user" else "model"
                    history.append(types.Content(
                        role=role,
                        parts=[types.Part.from_text(text=msg["content"])]
                    ))

                # gemini-2.5-flash-lite 모델 호출
                response = client.models.generate_content(
                    model='gemini-2.5-flash-lite',
                    contents=[
                        *history,
                        types.Content(role="user", parts=[types.Part.from_text(text=user_input)])
                    ],
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.7,
                    )
                )
                
                # 결과 출력 및 세션 저장
                ai_response = response.text
                response_placeholder.write(ai_response)
                st.session_state.messages.append({"role": "assistant", "content": ai_response})
                
            except APIError as ae:
                # Gemini API 관련 오류 처리
                error_msg = f"Gemini API 오류가 발생했습니다: {ae.message}"
                response_placeholder.error(error_msg)
            except Exception as e:
                # 기타 일반 오류 처리
                error_msg = f"알 수 없는 오류가 발생했습니다: {e}"
                response_placeholder.error(error_msg)
