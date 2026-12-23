"""Web page: type a question, see the answer and the SQL behind it."""
import streamlit as st

from agent import ask

# Remember answers, so repeated questions do not call Gemini again
ask = st.cache_data(ask, max_entries=200, show_spinner=False)

st.title("Ask Your Data Assistant")
st.caption("Ask about 96,203 online orders from Brazil, January 2017 to August 2018.")

question = st.text_input("Your question", placeholder="Which state has the most late orders?", max_chars=300)

if question:
    try:
        with st.spinner("Working on it..."):
            result = ask(question)
    except Exception as error:
        st.error(f"Could not reach Gemini: {error}")
        st.stop()

    # Escape $ so that "R$" is not shown as a maths formula
    st.success(result["answer"].replace("$", "\\$"))

    if result["table"] is not None:
        st.dataframe(result["table"], hide_index=True)
        with st.expander("See the SQL"):
            st.code(result["sql"], language="sql")
    if result["errors"]:
        with st.expander(f"The agent hit {len(result['errors'])} error(s) on the way"):
            for message in result["errors"]:
                st.write(message)
