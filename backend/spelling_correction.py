
"""Spelling Correction - adapted directly from IR_SearchX notebook cells 26, 29-34."""

K = 3

def generate_kgrams(word, k=K):
    word = "$" + word.lower() + "$"
    return [
        word[i:i+k]
        for i in range(len(word) - k + 1)
    ]


def edit_distance(word1, word2):
    m = len(word1)
    n = len(word2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(m + 1):
        dp[i][0] = i

    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if word1[i - 1] == word2[j - 1]:
                cost = 0
            else:
                cost = 1

            dp[i][j] = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j - 1] + cost
            )

    return dp[m][n]


def spelling_correction(word, kgram_index, max_distance=2, top_n=5):
    word = word.lower()
    word_grams = set(generate_kgrams(word))
    candidate_terms = set()

    for gram in word_grams:
        candidate_terms.update(kgram_index.get(gram, set()))

    suggestions = []

    for candidate in candidate_terms:
        distance = edit_distance(word, candidate)

        if distance <= max_distance:
            suggestions.append((candidate, distance))

    suggestions.sort(key=lambda x: (x[1], x[0]))
    return suggestions[:top_n]


def ngram_similarity(word1, word2, n=3):
    def get_ngrams(word):
        word = "$" + word.lower() + "$"
        return {
            word[i:i+n]
            for i in range(len(word) - n + 1)
        }

    grams1 = get_ngrams(word1)
    grams2 = get_ngrams(word2)

    if not grams1 or not grams2:
        return 0.0

    intersection = len(grams1 & grams2)
    return (2 * intersection) / (len(grams1) + len(grams2))


def final_spelling_correction(
    word, kgram_index, term_frequency,
    max_distance=2, top_n=5
):
    word = word.lower()
    word_grams = set(generate_kgrams(word))
    candidate_terms = set()

    for gram in word_grams:
        candidate_terms.update(kgram_index.get(gram, set()))

    suggestions = []

    for candidate in candidate_terms:
        distance = edit_distance(word, candidate)

        if distance <= max_distance:
            similarity = ngram_similarity(word, candidate)
            frequency = term_frequency[candidate]

            suggestions.append({
                "word": candidate,
                "edit_distance": distance,
                "ngram_similarity": similarity,
                "frequency": frequency
            })

    suggestions.sort(
        key=lambda x: (
            x["edit_distance"],
            -x["frequency"],
            -x["ngram_similarity"]
        )
    )

    return suggestions[:top_n]
