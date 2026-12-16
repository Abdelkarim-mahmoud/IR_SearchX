from sentence_transformers import SentenceTransformer


class SemanticSearchEngine:

    def __init__(self, resources):
        self.corpus = resources["corpus"]
        self.semantic_index = resources["semantic_index"]
        self.model = SentenceTransformer(
            "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        )

    def search(self, query, top_k=10):

        query_embedding = self.model.encode(
            [query],
            normalize_embeddings=True
        )

        scores, indices = self.semantic_index.search(
            query_embedding.astype("float32"),
            top_k
        )

        results = []

        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue

            doc = self.corpus[idx]

            results.append({
                "doc_id": doc["doc_id"],
                "title": doc["title"],
                "source": doc["source"],
                "url": doc["url"],
                "content": doc["content"],
                "score": float(score)
            })

        return results
