TEXTCLARITY — PHASE 2
1. Keep a backup of your existing project folder.
2. Extract this ZIP into a NEW folder named TextClarity_Phase2.
3. Open that folder in File Explorer, click the address bar, type cmd and press Enter.
4. Run: python -m pip install -r requirements.txt
5. Run: python -m spacy download en_core_web_sm
6. Run: python app.py
7. Open http://127.0.0.1:5000 in Chrome.

Features: tokenization, sentence segmentation, POS tagging (after spaCy model install),
word frequency map, Trie pattern storage, priority queue sentence review, sentence graph,
readability indicators, dynamic-programming edit distance, and lexical similarity estimate.
This project improves clarity and does not guarantee AI-detector scores. Review edits for meaning.
