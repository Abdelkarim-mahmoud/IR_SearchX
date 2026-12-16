from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_DIR / "data"
PROCESSED_DIR = DATA_DIR / "processed"
INDEXES_DIR = PROJECT_DIR / "indexes"
REPORTS_DIR = PROJECT_DIR / "reports"

CORPUS_PATH = PROCESSED_DIR / "ir_searchx_corpus.json"

INVERTED_INDEX_PATH = INDEXES_DIR / "inverted_index.pkl"
DOC_DICTIONARY_PATH = INDEXES_DIR / "doc_dictionary.pkl"
POSITIONAL_INDEX_PATH = INDEXES_DIR / "positional_index.pkl"
KGRAM_INDEX_PATH = INDEXES_DIR / "kgram_index.pkl"

TFIDF_MATRIX_PATH = INDEXES_DIR / "tfidf_matrix.npz"
TFIDF_VECTORIZER_PATH = INDEXES_DIR / "tfidf_vectorizer.pkl"
BM25_INDEX_PATH = INDEXES_DIR / "bm25_index.pkl"

DOCUMENT_EMBEDDINGS_PATH = INDEXES_DIR / "document_embeddings.npy"
FAISS_SEMANTIC_PATH = INDEXES_DIR / "faiss_semantic.index"

RAG_CHUNKS_PATH = INDEXES_DIR / "rag_chunks.json"
RAG_CHUNK_EMBEDDINGS_PATH = INDEXES_DIR / "rag_chunk_embeddings.npy"
RAG_CHUNK_FAISS_PATH = INDEXES_DIR / "rag_chunk_faiss.index"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

DEFAULT_TOP_K = 10
RAG_TOP_K = 5
