import re


class ClassicalSearchEngine:

    def __init__(self, resources):
        self.resources = resources
        self.corpus = resources["corpus"]
        self.inverted_index = resources["inverted_index"]
        self.doc_dictionary = resources["doc_dictionary"]
        self.positional_index = resources["positional_index"]
        self.kgram_index = resources["kgram_index"]

        self.documents = {
            doc["doc_id"]: doc for doc in self.corpus
        }

    def get_document(self, doc_id):
        return self.documents.get(doc_id)

    def boolean_search(self, query, operator="AND"):
        terms = query.lower().split()

        if not terms:
            return []

        postings = [
            set(self.inverted_index.get(term, {}).keys())
            for term in terms
        ]

        operator = operator.upper()

        if operator == "AND":
            result = postings[0].copy()
            for posting in postings[1:]:
                result &= posting

        elif operator == "OR":
            result = set()
            for posting in postings:
                result |= posting

        elif operator == "NOT":
            result = postings[0].copy()
            for posting in postings[1:]:
                result -= posting

        else:
            raise ValueError("Operator must be AND, OR, or NOT")

        return self._format_results(result)

    def phrase_search(self, phrase):
        terms = phrase.lower().split()

        if not terms:
            return []

        if any(term not in self.positional_index for term in terms):
            return []

        candidate_docs = set(
            self.positional_index[terms[0]].keys()
        )

        for term in terms[1:]:
            candidate_docs &= set(
                self.positional_index[term].keys()
            )

        matches = []

        for doc_id in candidate_docs:
            positions = self.positional_index[terms[0]][doc_id]

            for start in positions:
                if all(
                    start + i in self.positional_index[term].get(doc_id, [])
                    for i, term in enumerate(terms[1:], start=1)
                ):
                    matches.append(doc_id)
                    break

        return self._format_results(matches)

    def wildcard_search(self, pattern):
        pattern = pattern.lower().strip()
        regex = "^" + re.escape(pattern).replace(r"\*", ".*") + "$"

        matching_terms = [
            term for term in self.inverted_index
            if re.match(regex, term)
        ]

        doc_ids = set()

        for term in matching_terms:
            doc_ids.update(self.inverted_index[term].keys())

        return self._format_results(doc_ids)


    def tfidf_search(self, query, top_k=10):
        query_vector = self.resources["tfidf_vectorizer"].transform([query])
        scores = (
            self.resources["tfidf_matrix"] @ query_vector.T
        ).toarray().ravel()

        top_indices = scores.argsort()[::-1][:top_k]

        results = []
        for idx in top_indices:
            if scores[idx] <= 0:
                continue

            doc = self.corpus[idx]
            results.append({
                "doc_id": doc["doc_id"],
                "title": doc["title"],
                "source": doc["source"],
                "url": doc["url"],
                "content": doc["content"],
                "score": float(scores[idx])
            })

        return results

    def bm25_search(self, query, top_k=10):
        tokens = query.lower().split()
        scores = self.resources["bm25_index"].get_scores(tokens)

        top_indices = scores.argsort()[::-1][:top_k]

        results = []
        for idx in top_indices:
            if scores[idx] <= 0:
                continue

            doc = self.corpus[idx]
            results.append({
                "doc_id": doc["doc_id"],
                "title": doc["title"],
                "source": doc["source"],
                "url": doc["url"],
                "content": doc["content"],
                "score": float(scores[idx])
            })

        return results

    def _format_results(self, doc_ids):
        results = []

        for doc_id in doc_ids:
            doc = self.get_document(doc_id)

            if doc:
                results.append({
                    "doc_id": doc_id,
                    "title": doc.get("title", ""),
                    "source": doc.get("source", ""),
                    "url": doc.get("url", ""),
                    "content": doc.get("content", "")
                })

        return results
