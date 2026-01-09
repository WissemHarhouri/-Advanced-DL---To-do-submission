import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "acquisition")))

import streamlit as st
from dotenv import load_dotenv
from qdrant_client import QdrantClient



# Local imports
from .cleaning.cleaner import preprocess_text_for_rag
from .extractors.docx_extractor import extract_text_from_docx_bytes
from .extractors.html_extractor import extract_text_from_html_bytes
# from .extractors.ocr_extractor import extract_text_from_image_bytes
from .extractors.pdf_extractor import extract_text_from_pdf_bytes
from .extractors.url_extractor import fetch_and_extract_text_from_url
from .pipeline_runner import process_and_index_document_in_memory
from .chunking.splitter import chunk_text

def run_acquisition():

    load_dotenv()
    # No API key needed for local BGE embeddings
    qdrant_client = QdrantClient(host=os.getenv("QDRANT_HOST"), port=int(os.getenv("QDRANT_PORT", 6333)))
    COLLECTION = os.getenv("QDRANT_COLLECTION")

    st.title("Agent d'indexation: Qdrant")

    # Choix de l'entrée
    option = st.selectbox(
        "Choisissez le type d'entrée",
        ["Texte", "Fichier PDF", "Fichier DOCX", "Fichier HTML", "Fichier CSV", "URL", "Image (OCR)"],
    )

    extracted_text = ""
    doc_name = "doc_streamlit"

    if option == "Texte":
        extracted_text = st.text_area("Collez le texte ici", value="", height=200)

    elif option == "Fichier PDF":
        uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])
        if uploaded_file:
            extracted_text = extract_text_from_pdf_bytes(uploaded_file.read())
            doc_name = uploaded_file.name

    elif option == "Fichier DOCX":
        uploaded_file = st.file_uploader("Upload DOCX", type=["docx"])
        if uploaded_file:
            extracted_text = extract_text_from_docx_bytes(uploaded_file.read())
            doc_name = uploaded_file.name

    elif option == "Fichier HTML":
        uploaded_file = st.file_uploader("Upload HTML", type=["html", "htm"])
        if uploaded_file:
            extracted_text = extract_text_from_html_bytes(uploaded_file.read())
            doc_name = uploaded_file.name

    elif option == "Fichier CSV":
        uploaded_file = st.file_uploader("Upload CSV", type=["csv"])
        if uploaded_file:
            import csv
            import io
            # Read CSV file
            csv_content = uploaded_file.read().decode('utf-8')
            csv_reader = csv.reader(io.StringIO(csv_content))
            
            # Extract text from CSV
            extracted_lines = []
            for row in csv_reader:
                extracted_lines.append(" | ".join(str(cell).strip() for cell in row if cell.strip()))
            
            extracted_text = "\n".join(extracted_lines)
            doc_name = uploaded_file.name

    elif option == "URL":
        url = st.text_input("Entrez l'URL")
        if url:
            text, name = fetch_and_extract_text_from_url(url)
            if text:
                extracted_text = text
                doc_name = name
            else:
                st.warning("Aucun texte extrait depuis cette URL.")

    # elif option == "Image (OCR)":
    #     uploaded_file = st.file_uploader("Upload image", type=["png", "jpg", "jpeg"])
    #     if uploaded_file:
    #         extracted_text = extract_text_from_image_bytes(uploaded_file.read())
    #         doc_name = uploaded_file.name

    # Choix de la méthode de chunking
    chunk_methods = {
        "Paragraphe (\n\n)": "Découpe le texte à chaque double saut de ligne (idéal pour documents structurés)",
        "Taille Fixe (Mots)": "Découpe le texte en morceaux de taille fixe en nombre de mots (précis pour gros documents)",
    }
    chunk_method = st.selectbox(
        "Méthode de découpage (chunking)",
        options=list(chunk_methods.keys()),
        format_func=lambda x: f"{x} - {chunk_methods[x]}",
    )

    # Suggestion dynamique pour le nombre de chunks
    suggestion = ""
    n_chunks = None
    if chunk_method == "Taille Fixe (Mots)":
        suggestion = "Astuce : pour un document court, 1 à 3 chunks suffisent. Pour un long, 10 à 20."
        n_chunks = st.number_input(
            "Nombre de chunks souhaité (approximatif)", min_value=1, max_value=100, value=5
        )
    else:
        suggestion = "Astuce : la découpe par paragraphe dépend de la structure du texte."
    st.caption(suggestion)

    # Initialize session state for chunks
    if "chunks_debug" not in st.session_state:
        st.session_state.chunks_debug = []
        st.session_state.cleaned_text_debug = ""
        st.session_state.doc_name_to_use_debug = ""
        st.session_state.chunk_size_words_debug = 150
        st.session_state.error_debug = None

    # Display extracted text from any source
    if extracted_text:
        st.text_area("Texte extrait", extracted_text, height=200, key="main_acq_extracted_text")

        # --- Étape 1 : Nettoyer et prévisualiser les chunks ---
        if st.button("Nettoyer et prévisualiser les chunks"):
            cleaned_text = preprocess_text_for_rag(extracted_text)
            doc_name_to_use = doc_name

            chunk_size_words = 150
            if chunk_method == "Taille Fixe (Mots)" and n_chunks:
                n_words = len(cleaned_text.split())
                chunk_size_words = max(10, n_words // n_chunks)

            chunks_debug = []
            error_debug = None
            try:
                if chunk_method in ["Paragraphe (\n\n)", "Paragraphe"]:
                    paragraphs = [p.strip() for p in cleaned_text.split("\n\n") if p.strip()]
                    chunks_debug = [{"section": "paragraph", "content": p} for p in paragraphs]
                elif chunk_method in ["Taille Fixe (Mots)", "Taille Fixe"]:
                    fixed_chunks = chunk_text(
                        cleaned_text, chunk_size=chunk_size_words, overlap=20
                    )
                    chunks_debug = [{"section": "fixed_chunk", "content": c} for c in fixed_chunks]
                else:
                    paragraphs = [p.strip() for p in cleaned_text.split("\n\n") if p.strip()]
                    chunks_debug = [{"section": "paragraph", "content": p} for p in paragraphs]
            except Exception as e:
                error_debug = str(e)
                chunks_debug = []

            # Store in session state
            st.session_state.chunks_debug = chunks_debug
            st.session_state.cleaned_text_debug = cleaned_text
            st.session_state.doc_name_to_use_debug = doc_name_to_use
            st.session_state.chunk_size_words_debug = chunk_size_words
            st.session_state.error_debug = error_debug
            
            st.success(f"✅ Chunking complété ! {len(chunks_debug)} chunks créés")

        # --- Affichage persistant des chunks générés ---
        if st.session_state.chunks_debug:
            st.subheader("Chunks générés (avant indexation)")
            st.info(f"📊 Total: {len(st.session_state.chunks_debug)} chunks")
            if st.session_state.error_debug:
                st.error(f"Erreur lors du chunking : {st.session_state.error_debug}")
            else:
                for i, chunk in enumerate(st.session_state.chunks_debug):
                    st.markdown(f"**Chunk {i+1} — Section : {chunk['section']}**")
                    st.code(chunk['content'])

            # --- Étape 2 : Indexation effective sur validation utilisateur ---
            if st.button("Indexer ces chunks dans Qdrant"):
                with st.spinner("⏳ Indexation en cours..."):
                    try:
                        count, _ = process_and_index_document_in_memory(
                            doc_text_to_process=st.session_state.cleaned_text_debug,
                            doc_name_for_processing=st.session_state.doc_name_to_use_debug,
                            source_type_for_processing=option.lower(),
                            api_key=None,  # OpenAI key will be picked up from env
                            embedding_model_name=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
                            chunk_method=chunk_method,
                            doc_counter=1,
                            chunk_size_words=st.session_state.chunk_size_words_debug,
                        )
                        st.success(f"✅ Indexation terminée ! {count} chunks indexés dans Qdrant")
                    except Exception as e:
                        st.error(f"❌ Erreur lors de l'indexation : {str(e)}")
                        import traceback
                        st.error(traceback.format_exc())

