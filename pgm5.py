import streamlit as st
import chromadb

from sentence_transformers import SentenceTransformer

# --------------------------------------------------
# Load Embedding Model
# --------------------------------------------------

@st.cache_resource
def load_embed_model():
    return SentenceTransformer(
        "all-MiniLM-L6-v2"
    )

# --------------------------------------------------
# Chunking Function
# --------------------------------------------------

def overlapping_chunks(
    text,
    n=3,
    overlap=1
):

    sentences = [
        s.strip()
        for s in text.replace("\n", " ").split(".")
        if s.strip()
    ]

    step = n - overlap

    chunks = []

    for i in range(
        0,
        len(sentences),
        step
    ):

        group = sentences[i:i+n]

        if group:
            chunks.append(
                ". ".join(group) + "."
            )

    return chunks

# --------------------------------------------------
# Build Collection
# --------------------------------------------------

def build_collection(
    text,
    embed_model
):

    chunks = overlapping_chunks(text)

    client = chromadb.Client()

    collection = client.create_collection(
        "rag_collection"
    )

    embeddings = embed_model.encode(
        chunks
    ).tolist()

    ids = [
        f"c_{i}"
        for i in range(len(chunks))
    ]

    collection.add(
        documents=chunks,
        embeddings=embeddings,
        ids=ids
    )

    return collection, len(chunks)

# --------------------------------------------------
# Streamlit UI
# --------------------------------------------------

embed_model = load_embed_model()

st.title(
    "Document Q&A"
)

uploaded_file = st.file_uploader(
    "Upload a .txt file",
    type=["txt"]
)

if uploaded_file:

    text = (
        uploaded_file
        .read()
        .decode("utf-8")
    )

    with st.spinner(
        "Indexing document..."
    ):

        collection, chunk_count = (
            build_collection(
                text,
                embed_model
            )
        )

    st.success(
        f"Indexed {chunk_count} chunks from {uploaded_file.name}"
    )

else:

    st.info(
        "Upload a document to get started."
    )