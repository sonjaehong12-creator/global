import streamlit as st
import anthropic
from datetime import date, timedelta
import json

# ── 페이지 설정 ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="📚 AI 시험 학습 계획 생성기",
    page_icon="📚",
    layout="wide",
)

# ── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white; border: none; border-radius: 10px;
        padding: 0.6rem 2rem; font-size: 1rem; font-weight: bold;
        transition: transform 0.2s;
    }
    .stButton>button:hover { transform: scale(1.03); }
    .plan-box {
        background: white; border-radius: 12px;
        padding: 1.5rem; margin: 0.5rem 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        border-left: 5px solid #667eea;
    }
    .header-title {
        font-size: 2.2rem; font-weight: 800;
        background: linear-gradient(135deg, #667eea, #764ba2);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
</style>
""", unsafe_allow_html=True)

# ── 헤더 ─────────────────────────────────────────────────────────────────────
st.markdown('<p class="header-title">📚 AI 시험 학습 계획 생성기</p>', unsafe_allow_html=True)
st.markdown("과목과 시험 정보를 입력하면 **맞춤형 일일 학습 계획**을 자동으로 만들어 드립니다.")
st.divider()

# ── 입력 폼 ──────────────────────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("📋 시험 정보")
    exam_name = st.text_input("시험 이름", placeholder="예: 정보처리기사, 토익, 기말고사")
    subjects = st.text_area(
        "공부할 과목/단원 (줄바꿈으로 구분)",
        placeholder="예:\n자료구조\n운영체제\n데이터베이스\n알고리즘",
        height=150,
    )
    exam_date = st.date_input("시험 날짜", min_value=date.today() + timedelta(days=1))

with col2:
    st.subheader("⏰ 학습 조건")
    daily_hours = st.slider("하루 공부 가능 시간 (시간)", 1, 12, 3)
    level = st.selectbox(
        "현재 실력 수준",
        ["🔰 입문 (처음 배우는 수준)", "📖 기초 (기본 개념은 앎)", "📗 중급 (어느 정도 알고 있음)", "🏆 고급 (심화 내용 보완 필요)"],
    )
    goal = st.selectbox(
        "목표 점수/합격 기준",
        ["합격 (최소 점수)", "70점 이상", "80점 이상", "90점 이상", "만점 도전"],
    )
    weak_points = st.text_input(
        "특별히 약한 부분 (선택)",
        placeholder="예: 암기 과목, 수학 계산 등",
    )

st.divider()

# ── 생성 버튼 ─────────────────────────────────────────────────────────────────
if st.button("🚀 학습 계획 생성하기", use_container_width=True):
    if not exam_name or not subjects:
        st.warning("⚠️ 시험 이름과 과목을 입력해 주세요.")
    else:
        days_left = (exam_date - date.today()).days
        subject_list = [s.strip() for s in subjects.strip().split("\n") if s.strip()]

        prompt = f"""
당신은 전문 학습 코치입니다. 아래 정보를 바탕으로 한국어로 상세한 시험 학습 계획을 작성하세요.

[시험 정보]
- 시험명: {exam_name}
- 시험까지 남은 일수: {days_left}일
- 공부할 과목/단원: {', '.join(subject_list)}
- 하루 공부 가능 시간: {daily_hours}시간
- 현재 수준: {level}
- 목표: {goal}
- 약점: {weak_points if weak_points else '없음'}

다음 형식으로 출력하세요:

## 📊 학습 계획 요약
(전체 전략 2~3줄 요약)

## 📅 주차별 학습 계획
(주차별로 어떤 과목을 얼마나 공부할지 상세히)

## 📆 일일 학습 루틴 예시
(하루 일과표 형식으로 시간대별 구체적 활동)

## ✅ 자가 테스트 방법
각 과목별로:
- 효과적인 자가 테스트 방법 2~3가지
- 테스트 주기 및 방법

## ⚡ 마지막 1주일 전략
(시험 직전 집중 전략)

## 💡 추가 학습 팁
(해당 시험에 특화된 팁 3가지)
"""

        with st.spinner("🤖 AI가 맞춤 학습 계획을 만들고 있습니다..."):
            try:
                client = anthropic.Anthropic()
                full_response = ""
                result_placeholder = st.empty()

                with client.messages.stream(
                    model="claude-sonnet-4-20250514",
                    max_tokens=2000,
                    messages=[{"role": "user", "content": prompt}],
                ) as stream:
                    for text in stream.text_stream:
                        full_response += text
                        result_placeholder.markdown(
                            f'<div class="plan-box">{full_response}▌</div>',
                            unsafe_allow_html=True,
                        )

                result_placeholder.markdown(
                    f'<div class="plan-box">{full_response}</div>',
                    unsafe_allow_html=True,
                )

                # 다운로드 버튼
                st.download_button(
                    label="📥 학습 계획 텍스트로 저장",
                    data=full_response,
                    file_name=f"{exam_name}_학습계획.txt",
                    mime="text/plain",
                )

            except Exception as e:
                st.error(f"오류가 발생했습니다: {e}\n\nANTHROPIC_API_KEY 환경변수를 확인해 주세요.")

# ── 푸터 ─────────────────────────────────────────────────────────────────────
st.divider()
st.markdown(
    "<center><small>Powered by Claude AI · Streamlit</small></center>",
    unsafe_allow_html=True,
)
