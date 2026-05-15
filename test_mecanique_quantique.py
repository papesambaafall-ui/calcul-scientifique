import streamlit as st

def mecanique_quantique_page_test():
    st.markdown("## ⚛️ Test Mécanique Quantique")
    st.markdown("*Test des tabs Formalisme et Postulats*")
    st.markdown("---")

    tab_form, tab_post = st.tabs([
        "🧮 Formalisme mathématique",
        "📐 Postulats",
    ])

    with tab_form:
        st.markdown("## 🧮 Chapitre — Formalisme mathématique de la MQ")
        st.markdown("*Espace de Hilbert, notation de Dirac, opérateurs, commutateurs*")
        st.success("✅ Tab Formalisme chargé avec succès")

    with tab_post:
        st.markdown("## 📐 Chapitre — Postulats de la mécanique quantique")
        st.markdown("*Superposition, mesure, réduction du paquet*")
        st.success("✅ Tab Postulats chargé avec succès")

# Test direct
if __name__ == "__main__":
    mecanique_quantique_page_test()