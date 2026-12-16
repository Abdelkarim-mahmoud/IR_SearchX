class HybridSearchEngine:

    def __init__(self, classical_engine, semantic_engine):
        self.classical_engine = classical_engine
        self.semantic_engine = semantic_engine

    def search(self, query, top_k=10, candidate_k=50, rrf_k=60):

        bm25_results = self.classical_engine.bm25_search(
            query,
            top_k=candidate_k
        )

        semantic_results = self.semantic_engine.search(
            query,
            top_k=candidate_k
        )

        fused_scores = {}
        documents = {}

        for rank, doc in enumerate(bm25_results, start=1):
            doc_id = doc["doc_id"]
            fused_scores[doc_id] = fused_scores.get(doc_id, 0) + (
                1 / (rrf_k + rank)
            )
            documents[doc_id] = doc

        for rank, doc in enumerate(semantic_results, start=1):
            doc_id = doc["doc_id"]
            fused_scores[doc_id] = fused_scores.get(doc_id, 0) + (
                1 / (rrf_k + rank)
            )
            documents[doc_id] = doc

        ranked_ids = sorted(
            fused_scores,
            key=fused_scores.get,
            reverse=True
        )

        results = []

        for doc_id in ranked_ids[:top_k]:
            result = documents[doc_id].copy()
            result["score"] = float(fused_scores[doc_id])
            results.append(result)

        return results
