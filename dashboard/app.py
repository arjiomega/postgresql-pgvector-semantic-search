import logging

import streamlit as st
from services import (
    extract_placeholders,
    generate_answer,
    search_faqs,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


logger = logging.getLogger(__name__)


st.set_page_config(
    page_title="FAQ Semantic Search",
    page_icon="🔎",
    layout="wide",
)


# Dashboard header
st.title("🔎 FAQ Semantic Search")
st.write(
    "Find relevant FAQ answers using semantic search "
    "and personalize them with your information."
)

st.divider()


# Customer question
question = st.text_input(
    "Ask your question",
    placeholder="e.g. How can I track my package?",
)

if st.button("Search FAQs", type="primary"):
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Searching FAQs..."):
            try:
                st.session_state["faq_results"] = search_faqs(question, top_k=5)
                st.session_state["selected_faq"] = 0

            except Exception as error:
                logger.exception("FAQ search failed")
                st.error(f"Search failed: {error}")


# Display results
results = st.session_state.get("faq_results", [])

if results:
    st.subheader("Search Results")

    options = [
        f"FAQ {faq['id']} | {faq['category']} | Similarity: {faq['similarity']:.4f}"
        for faq in results
    ]

    selected_index = st.selectbox(
        "Select an FAQ",
        options=range(len(results)),
        format_func=lambda index: options[index],
    )

    faq = results[selected_index]

    st.markdown("### Matched FAQ")

    st.write("**FAQ ID:**", faq["id"])
    st.write("**Question:**", faq["question"])
    st.write("**Category:**", faq["category"])
    st.write("**Intent:**", faq["intent"])
    st.write("**Similarity:**", f"{faq['similarity']:.4f}")

    st.divider()

    st.subheader("Answer Template")
    st.text(faq["response"])

    # Detect placeholders
    placeholders = extract_placeholders(faq["response"])

    st.divider()
    st.subheader("Personalize Your Answer")

    values = {}

    if placeholders:
        st.write("Please provide the following information to complete the answer.")

        for placeholder in placeholders:
            values[placeholder] = st.text_input(
                placeholder,
                key=f"placeholder_{faq['id']}_{placeholder}",
                placeholder=f"Enter {placeholder}",
            )
    else:
        st.info("This FAQ does not require additional information.")

    # Generate personalized response
    if st.button("Generate Answer", type="primary"):
        missing = [
            placeholder for placeholder, value in values.items() if not value.strip()
        ]

        if missing:
            st.warning("Please fill in all required fields: " + ", ".join(missing))
        else:
            final_answer = generate_answer(faq["response"], values)

            st.session_state["final_answer"] = final_answer

    # Display generated answer
    if st.session_state.get("final_answer"):
        st.divider()
        st.subheader("Personalized Answer")

        st.success("Your answer is ready!")

        st.write(st.session_state["final_answer"])

        st.code(st.session_state["final_answer"], language=None)
