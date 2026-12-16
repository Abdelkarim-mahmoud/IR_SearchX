class SearchService:

    def __init__(
        self,
        classical_engine,
        semantic_engine,
        hybrid_engine,
        reranker,
        rag_engine
    ):
        self.classical = classical_engine
        self.semantic = semantic_engine
        self.hybrid = hybrid_engine
        self.reranker = reranker
        self.rag = rag_engine

    def search(self, query, method="hybrid", top_k=10, operator="AND"):

        if method == "boolean":
            return self.classical.boolean_search(query, operator=operator)

        elif method == "phrase":
            return self.classical.phrase_search(query)

        elif method == "wildcard":
            return self.classical.wildcard_search(query)

        elif method == "tfidf":
            return self.classical.tfidf_search(query, top_k)

        elif method == "bm25":
            return self.classical.bm25_search(query, top_k)

        elif method == "semantic":
            return self.semantic.search(query, top_k)

        elif method == "hybrid":
            return self.hybrid.search(query, top_k)

        elif method == "rerank":
            candidates = self.hybrid.search(
                query,
                top_k=max(top_k, 20)
            )
            return self.reranker.rerank(
                query,
                candidates,
                top_k
            )

        else:
            raise ValueError(f"Unknown search method: {method}")

    def ask(self, query, client, top_k=5):

        chunks = self.rag.retrieve(
            query,
            top_k=top_k
        )

        answer = self.rag.generate_answer(
            query,
            chunks,
            client
        )

        return {
            "answer": answer,
            "sources": chunks
        }
