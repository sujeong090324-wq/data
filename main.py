import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="봄·가을은 정말 짧아지고 있는가?",
    layout="wide"
)

st.title("🌸🍂 봄·가을은 정말 짧아지고 있는가?")
st.write("서울(1907~2026) 기온 데이터를 이용한 계절 길이 변화 분석")

# ---------------------------
# 데이터 불러오기
# ---------------------------

df = pd.read_csv("ta_20260601093156.csv")

df["날짜"] = pd.to_datetime(df["날짜"].astype(str).str.strip())

df["연도"] = df["날짜"].dt.year

temp_col = "평균기온(℃)"

# ---------------------------
# 계절 시작일 계산 함수
# ---------------------------

def find_season_dates(year_df):

    temps = year_df[temp_col].values
    dates = year_df["날짜"].values

    spring = None
    summer = None
    autumn = None
    winter = None

    for i in range(len(temps)-4):

        avg5 = np.mean(temps[i:i+5])

        if spring is None and avg5 >= 5:
            spring = dates[i]

        if spring is not None and summer is None and avg5 >= 20:
            summer = dates[i]

        if summer is not None and autumn is None and avg5 < 20:
            autumn = dates[i]

        if autumn is not None and winter is None and avg5 < 5:
            winter = dates[i]

    return spring, summer, autumn, winter


results = []

for year in sorted(df["연도"].unique()):

    year_df = df[df["연도"] == year].copy()

    if len(year_df) < 300:
        continue

    spring, summer, autumn, winter = find_season_dates(year_df)

    if None in [spring, summer, autumn, winter]:
        continue

    spring_len = (summer - spring).astype("timedelta64[D]").astype(int)

    summer_len = (autumn - summer).astype("timedelta64[D]").astype(int)

    autumn_len = (winter - autumn).astype("timedelta64[D]").astype(int)

    results.append(
        [
            year,
            spring_len,
            summer_len,
            autumn_len,
            pd.Timestamp(spring).dayofyear,
            pd.Timestamp(summer).dayofyear,
            pd.Timestamp(autumn).dayofyear,
            pd.Timestamp(winter).dayofyear
        ]
    )

season_df = pd.DataFrame(
    results,
    columns=[
        "연도",
        "봄길이",
        "여름길이",
        "가을길이",
        "봄시작",
        "여름시작",
        "가을시작",
        "겨울시작"
    ]
)

# ---------------------------
# 핵심 통계
# ---------------------------

st.header("📊 계절 길이 변화")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "평균 봄 길이",
        f"{season_df['봄길이'].mean():.1f}일"
    )

with col2:
    st.metric(
        "평균 가을 길이",
        f"{season_df['가을길이'].mean():.1f}일"
    )

with col3:
    st.metric(
        "평균 여름 길이",
        f"{season_df['여름길이'].mean():.1f}일"
    )

# ---------------------------
# 그래프
# ---------------------------

st.subheader("봄 길이 변화")

spring_chart = season_df.set_index("연도")[["봄길이"]]
st.line_chart(spring_chart)

st.subheader("가을 길이 변화")

autumn_chart = season_df.set_index("연도")[["가을길이"]]
st.line_chart(autumn_chart)

st.subheader("여름 길이 변화")

summer_chart = season_df.set_index("연도")[["여름길이"]]
st.line_chart(summer_chart)

# ---------------------------
# 최근 30년 vs 과거 30년
# ---------------------------

st.header("📈 과거와 현재 비교")

old = season_df.head(30)
new = season_df.tail(30)

compare = pd.DataFrame({
    "과거30년 평균":[
        old["봄길이"].mean(),
        old["가을길이"].mean(),
        old["여름길이"].mean()
    ],
    "최근30년 평균":[
        new["봄길이"].mean(),
        new["가을길이"].mean(),
        new["여름길이"].mean()
    ]
},
index=["봄","가을","여름"])

st.bar_chart(compare)

# ---------------------------
# 상관계수
# ---------------------------

st.header("🔍 통계적 분석")

spring_corr = season_df["연도"].corr(season_df["봄길이"])
autumn_corr = season_df["연도"].corr(season_df["가을길이"])
summer_corr = season_df["연도"].corr(season_df["여름길이"])

st.write(f"연도와 봄 길이 상관계수 : **{spring_corr:.3f}**")
st.write(f"연도와 가을 길이 상관계수 : **{autumn_corr:.3f}**")
st.write(f"연도와 여름 길이 상관계수 : **{summer_corr:.3f}**")

# ---------------------------
# 결론 자동 생성
# ---------------------------

st.header("📝 탐구 결론")

spring_change = new["봄길이"].mean() - old["봄길이"].mean()
autumn_change = new["가을길이"].mean() - old["가을길이"].mean()
summer_change = new["여름길이"].mean() - old["여름길이"].mean()

st.success(
    f"""
최근 30년과 과거 30년을 비교한 결과,

• 봄 길이 변화 : {spring_change:.1f}일

• 가을 길이 변화 : {autumn_change:.1f}일

• 여름 길이 변화 : {summer_change:.1f}일

만약 봄·가을 길이가 감소하고 여름 길이가 증가한다면,
'봄과 가을이 짧아지고 있다'는 가설을 통계적으로 지지한다고 볼 수 있다.
"""
)

st.subheader("분석 데이터")
st.dataframe(season_df)
