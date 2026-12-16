import json
import pickle
import numpy as np
import faiss
import joblib

from config import settings


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def load_pickle(path):
    with open(path, "rb") as file:
        return pickle.load(file)


def load_numpy(path):
    return np.load(path)


def load_faiss(path):
    return faiss.read_index(str(path))


def load_resources():
    resources = {}

    required_files = {
        "corpus": settings.CORPUS_PATH,
        "inverted_index": settings.INVERTED_INDEX_PATH,
        "doc_dictionary": settings.DOC_DICTIONARY_PATH,
        "positional_index": settings.POSITIONAL_INDEX_PATH,
        "kgram_index": settings.KGRAM_INDEX_PATH,
        "tfidf_matrix": settings.TFIDF_MATRIX_PATH,
        "tfidf_vectorizer": settings.TFIDF_VECTORIZER_PATH,
        "bm25_index": settings.BM25_INDEX_PATH,
        "document_embeddings": settings.DOCUMENT_EMBEDDINGS_PATH,
        "semantic_index": settings.FAISS_SEMANTIC_PATH,
        "rag_chunks": settings.RAG_CHUNKS_PATH,
        "rag_chunk_embeddings": settings.RAG_CHUNK_EMBEDDINGS_PATH,
        "rag_chunk_index": settings.RAG_CHUNK_FAISS_PATH,
    }

    missing = [
        f"{name}: {path}"
        for name, path in required_files.items()
        if not path.exists()
    ]

    if missing:
        raise FileNotFoundError(
            "Missing project resources:\n" + "\n".join(missing)
        )

    resources["corpus"] = load_json(settings.CORPUS_PATH)
    resources["inverted_index"] = load_pickle(settings.INVERTED_INDEX_PATH)
    resources["doc_dictionary"] = load_pickle(settings.DOC_DICTIONARY_PATH)
    resources["positional_index"] = load_pickle(settings.POSITIONAL_INDEX_PATH)
    resources["kgram_index"] = load_pickle(settings.KGRAM_INDEX_PATH)
    resources["tfidf_matrix"] = __import__("scipy").sparse.load_npz(
        settings.TFIDF_MATRIX_PATH
    )
    resources["tfidf_vectorizer"] = joblib.load(settings.TFIDF_VECTORIZER_PATH)
    resources["bm25_index"] = load_pickle(settings.BM25_INDEX_PATH)
    resources["document_embeddings"] = load_numpy(
        settings.DOCUMENT_EMBEDDINGS_PATH
    )
    resources["semantic_index"] = load_faiss(settings.FAISS_SEMANTIC_PATH)
    resources["rag_chunks"] = load_json(settings.RAG_CHUNKS_PATH)
    resources["rag_chunk_embeddings"] = load_numpy(
        settings.RAG_CHUNK_EMBEDDINGS_PATH
    )
    resources["rag_chunk_index"] = load_faiss(
        settings.RAG_CHUNK_FAISS_PATH
    )

    return resources
