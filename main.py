import streamlit as st
import os
from acquisition.main_acq import run_acquisition
from exploitation.main_exp import run_exploitation

st.sidebar.title("Mode d'utilisation")
mode = st.sidebar.selectbox(
    "Choisissez le mode :",
    ["Accueil", "Acquisition", "Exploitation"],
    help="Accueil : Informations générales | Acquisition : Indexation de documents | Exploitation : Recherche et questions"
)

if mode == "Accueil":
    st.header("Bienvenue dans l'Agent RAG")
    st.markdown("""
    ##  Que voulez-vous faire ?
    
    ###  **Mode Acquisition** 
    - Connectez-vous à SharePoint ou Google Drive
    - Uploadez des fichiers (PDF, DOCX, HTML, images)
    - Configurez le chunking et indexez vos documents dans Qdrant
    - **→ Utilisez ce mode pour alimenter votre base de connaissances**
    
    ###  **Mode Exploitation**
    - Posez des questions en langage naturel
    - Recherchez dans vos documents indexés
    - Obtenez des réponses contextualisées via OpenAI
    - **→ Utilisez ce mode pour interroger vos documents**
    
    ---
    
    **Pour commencer :** Sélectionnez un mode dans la sidebar à gauche ⬅
    """)
    COLLECTION = os.getenv("QDRANT_COLLECTION", "Chunk")
    with st.expander("ℹ Informations Système"):
        st.write(f"""
        **Configuration actuelle :**
        - Qdrant Host: {os.getenv('QDRANT_HOST')}
        - Qdrant Port: {os.getenv('QDRANT_PORT', '6333')}
        - Collection: {COLLECTION}
        - OpenAI Model: {os.getenv('OPENAI_MODEL', 'gpt-4o-mini-2024-07-18')}
        """)
elif mode == "Acquisition":
    st.header("Mode : Acquisition de Documents")
    run_acquisition()
elif mode == "Exploitation":
    st.header("Mode : Exploitation / Recherche RAG")
    run_exploitation()
