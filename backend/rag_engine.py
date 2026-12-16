from sentence_transformers import SentenceTransformer


class RAGEngine:

    def __init__(self, resources):
        self.rag_chunks = resources["rag_chunks"]
        self.rag_index = resources["rag_chunk_index"]

        self.embedding_model = SentenceTransformer(
            "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        )

    def retrieve(self, query, top_k=5):

        query_embedding = self.embedding_model.encode(
            [query],
            normalize_embeddings=True
        )

        scores, indices = self.rag_index.search(
            query_embedding.astype("float32"),
            top_k
        )

        retrieved_chunks = []

        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue

            chunk = self.rag_chunks[idx]

            retrieved_chunks.append({
                "chunk_id": chunk["chunk_id"],
                "doc_id": chunk["doc_id"],
                "title": chunk["title"],
                "source": chunk["source"],
                "url": chunk["url"],
                "text": chunk["text"],
                "score": float(score)
            })

        return retrieved_chunks

    def generate_answer(self, query, retrieved_chunks, client, model="openai/gpt-oss-120b"):

        if not retrieved_chunks:
            return "I could not find relevant information in the available documents."

        context = ""

        for i, chunk in enumerate(retrieved_chunks, start=1):
            context += (
                f"\\n[Source {i}]\\n"
                f"Title: {chunk['title']}\\n"
                f"URL: {chunk['url']}\\n"
                f"Content: {chunk['text']}\\n"
            )

        prompt = f"""
You are a helpful research assistant.

Answer the user's question using ONLY the information in the provided context.

Rules:
1. Do not use outside knowledge.
2. If the context does not contain enough information, clearly say that the information is insufficient.
3. Answer in the same language as the user's question.
4. Add citations using [Source 1], [Source 2], etc.
5. Do not invent facts or sources.

Context:
{context}

User Question:
{query}

Answer:
"""

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0,
            max_completion_tokens=1500
        )

        return response.choices[0].message.content
