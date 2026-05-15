import streamlit as st

st.markdown("## Test des tabs")

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9 = st.tabs([
    "Tab 1", "Tab 2", "Tab 3", "Tab 4", "Tab 5", "Tab 6", "Tab 7", "Tab 8", "Tab 9"
])

with tab1:
    st.write("Contenu du Tab 1")

with tab2:
    st.write("Contenu du Tab 2")

with tab3:
    st.write("Contenu du Tab 3")

with tab4:
    st.write("Contenu du Tab 4")

with tab5:
    st.write("Contenu du Tab 5")

with tab6:
    st.write("Contenu du Tab 6")

with tab7:
    st.write("Contenu du Tab 7")

with tab8:
    st.write("Contenu du Tab 8")

with tab9:
    st.write("Contenu du Tab 9")