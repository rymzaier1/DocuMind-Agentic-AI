import streamlit as st
import uuid
from src.agents.agent import ask_agent

st.set_page_config(
    page_title="DocuMind Agentic AI",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 DocuMind Agentic AI")
st.subheader("Assistant intelligent de recherche multi-sources")

st.write(
    "Posez vos questions : l'agent peut rechercher des informations "
    "dans les documents PDF, la base SQL et sur Internet."
)
# Identifiant unique pour chaque session utilisateur
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "history" not in st.session_state:
    st.session_state.history = []

question = st.chat_input("Posez votre question...")

if question:
    with st.spinner("DocuMind Agent analyse votre question..."):
        result = ask_agent(
             question,
             session_id=st.session_state.session_id
)

    st.session_state.history.append({
        "question": question,
        "answer": result["answer"],
        "tools": result["tools"],
        "sources": result["sources"]
    })

for item in st.session_state.history:
    with st.chat_message("user"):
        st.write(item["question"])

    with st.chat_message("assistant"):
        st.markdown(item["answer"])

        if item["tools"]:
            st.markdown("**Outils utilisés :**")
            st.write(", ".join(item["tools"]))

        if item["sources"]:
            with st.expander("Afficher les résultats des outils"):
                for source in item["sources"]:
                    st.markdown(f"**Outil : {source['tool']}**")
                    st.text(source["result"])
                    st.divider()