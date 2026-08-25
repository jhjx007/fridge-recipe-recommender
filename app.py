import streamlit as st

from matcher import match_recipes
from recipes_data import COMMON_INGREDIENTS, RECIPES

st.set_page_config(
    page_title="냉장고 요리 추천",
    page_icon="🧊",
    layout="wide",
)

st.markdown(
    """
    <style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        color: #64748b;
        margin-bottom: 1.5rem;
    }
    .chip-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-top: 0.5rem;
    }
    .chip {
        background: #e0f2fe;
        color: #0369a1;
        border-radius: 999px;
        padding: 0.25rem 0.75rem;
        font-size: 0.9rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "owned_ingredients" not in st.session_state:
    st.session_state.owned_ingredients = []


def add_ingredient(name: str) -> None:
    cleaned = name.strip()
    if not cleaned:
        return
    if cleaned not in st.session_state.owned_ingredients:
        st.session_state.owned_ingredients.append(cleaned)


def remove_ingredient(name: str) -> None:
    st.session_state.owned_ingredients = [
        item for item in st.session_state.owned_ingredients if item != name
    ]


st.markdown('<div class="main-title">🧊 냉장고 요리 추천</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-title">남은 재료를 입력하면 만들 수 있는 요리를 추천해 드립니다.</div>',
    unsafe_allow_html=True,
)

left, right = st.columns([1, 1.4], gap="large")

with left:
    st.subheader("내 냉장고")
    typed = st.text_input("재료 입력", placeholder="예: 계란, 김치, 두부")
    add_col, clear_col = st.columns(2)
    with add_col:
        if st.button("재료 추가", use_container_width=True):
            add_ingredient(typed)
            st.rerun()
    with clear_col:
        if st.button("전체 삭제", use_container_width=True):
            st.session_state.owned_ingredients = []

    if st.session_state.owned_ingredients:
        chips = "".join(
            f'<span class="chip">{item}</span>'
            for item in st.session_state.owned_ingredients
        )
        st.markdown(f'<div class="chip-row">{chips}</div>', unsafe_allow_html=True)

        for item in st.session_state.owned_ingredients:
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(item)
            with col2:
                if st.button("삭제", key=f"remove-{item}"):
                    remove_ingredient(item)
                    st.rerun()
    else:
        st.info("재료를 추가해 주세요.")

    st.markdown("**자주 쓰는 재료**")
    quick_cols = st.columns(4)
    for index, ingredient in enumerate(COMMON_INGREDIENTS[:16]):
        with quick_cols[index % 4]:
            if st.button(ingredient, key=f"quick-{ingredient}", use_container_width=True):
                add_ingredient(ingredient)
                st.rerun()

with right:
    st.subheader("추천 요리")
    min_match = st.slider("최소 매칭률 (%)", min_value=0, max_value=100, value=50, step=10)

    results = match_recipes(st.session_state.owned_ingredients, RECIPES)
    filtered = [item for item in results if item["match_ratio"] * 100 >= min_match]

    if not st.session_state.owned_ingredients:
        st.warning("왼쪽에서 재료를 먼저 추가해 주세요.")
    elif not filtered:
        st.warning("조건에 맞는 요리가 없습니다. 매칭률을 낮춰 보세요.")
    else:
        for recipe in filtered:
            percent = int(recipe["match_ratio"] * 100)
            badge = "✅ 바로 가능" if percent == 100 else f"🟡 {percent}% 매칭"
            with st.expander(f"{recipe['name']} · {badge}", expanded=percent >= 80):
                meta_col1, meta_col2, meta_col3 = st.columns(3)
                meta_col1.metric("조리 시간", f"{recipe['time_min']}분")
                meta_col2.metric("난이도", recipe["difficulty"])
                meta_col3.metric("매칭률", f"{percent}%")

                st.markdown("**필요 재료**")
                st.write(", ".join(recipe["ingredients"]))

                if recipe["missing_ingredients"]:
                    st.markdown("**부족한 재료**")
                    st.error(", ".join(recipe["missing_ingredients"]))
                else:
                    st.success("모든 재료가 준비되어 있습니다.")

                st.markdown("**조리 방법**")
                for step_index, step in enumerate(recipe["steps"], start=1):
                    st.write(f"{step_index}. {step}")
