
import re
import heapq
import math
from collections import Counter, defaultdict

STOP = {
    "the", "a", "an", "and", "or", "but", "to", "of",
    "in", "on", "for", "with", "is", "are", "was", "were",
    "it", "this", "that", "by", "as", "at", "from",
    "be", "been", "being", "we", "our"
}

# Optional spaCy NLP support
try:
    import spacy
    try:
        NLP = spacy.load("en_core_web_sm")
    except OSError:
        NLP = None
except ImportError:
    NLP = None


# Trie Data Structure
class TrieNode:
    def __init__(self):
        self.children = {}
        self.end = False


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, phrase):
        node = self.root
        for ch in phrase.lower():
            node = node.children.setdefault(ch, TrieNode())
        node.end = True

    def search(self, phrase):
        node = self.root
        for ch in phrase.lower():
            if ch not in node.children:
                return False
            node = node.children[ch]
        return node.end


# Tokenization
def tokenize(text):
    if NLP:
        return [t.text for t in NLP(text) if not t.is_space]

    return re.findall(r"[A-Za-z0-9']+|[^\w\s]", text)


# Sentence Splitting
def split_sentences(text):
    if NLP:
        return [
            s.text.strip()
            for s in NLP(text).sents
            if s.text.strip()
        ]

    return [
        s.strip()
        for s in re.split(r'(?<=[.!?])\s+', text.strip())
        if s.strip()
    ]


# Dynamic Programming: Levenshtein Edit Distance
def edit_distance(a, b):
    a, b = a.lower(), b.lower()

    previous = list(range(len(b) + 1))

    for i, ca in enumerate(a, 1):
        current = [i]

        for j, cb in enumerate(b, 1):
            current.append(
                min(
                    current[-1] + 1,
                    previous[j] + 1,
                    previous[j - 1] + (ca != cb)
                )
            )

        previous = current

    return previous[-1]


# Lexical Similarity
def lexical_similarity(a, b):

    def counts(text):
        return Counter(
            w.lower()
            for w in re.findall(r"[A-Za-z']+", text)
            if w.lower() not in STOP
        )

    x = counts(a)
    y = counts(b)

    vocab = set(x) | set(y)

    if not vocab:
        return 1.0

    dot = sum(x[t] * y[t] for t in vocab)

    nx = math.sqrt(sum(v * v for v in x.values()))
    ny = math.sqrt(sum(v * v for v in y.values()))

    if not nx or not ny:
        return 0.0

    return round(dot / (nx * ny), 3)


# Readability Analysis
def readability(text):

    words = re.findall(r"[A-Za-z']+", text)
    sentences = split_sentences(text)

    def syllables(word):
        groups = len(
            re.findall(r"[aeiouy]+", word.lower())
        )

        if word.lower().endswith("e") and groups > 1:
            groups -= 1

        return max(1, groups)

    return {
        "average_words_per_sentence":
            round(len(words) / len(sentences), 1)
            if sentences else 0,

        "average_syllables_per_word":
            round(
                sum(syllables(w) for w in words) / len(words), 2
            ) if words else 0
    }


# Main Text Analysis
def analyze_text(text):

    all_tokens = tokenize(text)

    words = [
        t.lower()
        for t in all_tokens
        if re.fullmatch(r"[A-Za-z0-9']+", t)
    ]

    sentences = split_sentences(text)

    # HashMap / Frequency Map
    freq = Counter(
        w for w in words if w not in STOP
    )

    # Trie: Common phrase patterns
    phrase_trie = Trie()

    phrases = [
        "in order to",
        "due to the fact that",
        "at this point in time",
        "a large number of"
    ]

    for phrase in phrases:
        phrase_trie.insert(phrase)

    # Priority Queue: Long sentence detection
    queue = []

    for i, sentence in enumerate(sentences):

        word_count = len(
            re.findall(r"[A-Za-z0-9']+", sentence)
        )

        if word_count >= 15:
            heapq.heappush(
                queue,
                (-word_count, i, sentence)
            )

    review = []

    while queue:
        neg_len, _, sentence = heapq.heappop(queue)

        review.append({
            "sentence": sentence,
            "word_count": -neg_len,
            "reason": "Long sentence — consider reviewing for clarity."
        })

    # Graph: Sentence Relationship Analysis
    graph = defaultdict(set)

    sentence_words = [
        {
            w.lower()
            for w in re.findall(r"[A-Za-z']+", s)
            if w.lower() not in STOP
        }
        for s in sentences
    ]

    for i in range(len(sentence_words)):
        for j in range(i + 1, len(sentence_words)):

            if sentence_words[i] & sentence_words[j]:
                graph[i].add(j)
                graph[j].add(i)

    # Part of Speech Tagging
    pos_tags = []

    if NLP:
        for token in NLP(text):

            if not token.is_space and not token.is_punct:
                pos_tags.append({
                    "token": token.text,
                    "pos": token.pos_,
                    "tag": token.tag_
                })

    else:
        pos_tags = [
            {
                "token": w,
                "pos": "Unavailable",
                "tag": "Install spaCy model"
            }
            for w in words[:40]
        ]

    return {
        "word_count": len(words),

        "sentence_count": len(sentences),

        "unique_words": len(set(words)),

        "repeated_words": [
            {"word": w, "count": c}
            for w, c in freq.most_common(10)
            if c > 1
        ],

        "long_sentences": review[:5],

        "sentence_links": {
            str(k + 1): sorted(v + 1 for v in vals)
            for k, vals in graph.items()
        },

        "pos_tags": pos_tags[:40],

        "readability": readability(text),

        "nlp_status":
            "spaCy English model active"
            if NLP else
            "Basic mode — install spaCy English model for POS tagging"
    }


# Text Clarity Improvement
def improve_clarity(text):

    result = text
    changes = []

    replacements = [
        (r"\bin order to\b", "to"),
        (r"\bdue to the fact that\b", "because"),
        (r"\bat this point in time\b", "now"),
        (r"\ba large number of\b", "many")
    ]

    for pattern, replacement in replacements:

        def preserve_case(match):
            if match.group(0)[0].isupper():
                return replacement.capitalize()
            return replacement

        result, count = re.subn(
            pattern,
            preserve_case,
            result,
            flags=re.I
        )

        if count:
            changes.append({
                "from": pattern.replace(r"\b", ""),
                "to": replacement,
                "count": count
            })

    # Remove immediately repeated words
    cleaned = re.sub(
        r"\b([A-Za-z]+)(\s+\1\b)+",
        r"\1",
        result,
        flags=re.I
    )

    if cleaned != result:
        changes.append({
            "from": "immediately repeated word",
            "to": "single word",
            "count": 1
        })

    result = cleaned

    return {
        "original": text,

        "improved": result,

        "changes": changes,

        "similarity": lexical_similarity(text, result),

        "edit_distance": edit_distance(text, result),

        "readability": readability(result),

        "note": "Similarity is a word-overlap estimate, not proof of identical meaning. Please review every edit."
    }




   
	


    

  
