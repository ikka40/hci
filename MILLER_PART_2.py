import re

# Standard Levenshtein distance for basic typo correction
def levenshtein_distance(s1, s2):
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    return previous_row[-1]


class BookDatabaseNLI:
    def __init__(self):
        # Database records
        self.db = [
            {"title": "1984", "author": "george orwell", "year": 1949, "genre": "dystopian"},
            {"title": "animal farm", "author": "george orwell", "year": 1945, "genre": "satire"},
            {"title": "to kill a mockingbird", "author": "harper lee", "year": 1960, "genre": "classic"},
            {"title": "the great gatsby", "author": "f. scott fitzgerald", "year": 1925, "genre": "classic"},
            {"title": "brave new world", "author": "aldous huxley", "year": 1932, "genre": "dystopian"},
            {"title": "the hobbit", "author": "j.r.r. tolkien", "year": 1937, "genre": "fantasy"}
        ]

        # Step 1: Synonyms dictionary
        self.synonyms = {
            "find": "search", "show": "search", "lookup": "search", "get": "search", "fetch": "search",
            "written": "by", "penned": "by", "published": "in", "released": "in",
            "how many": "count", "total": "count", "number of": "count",
            "writer": "author", "creator": "author", "date": "year"
        }

        # Vocabulary for typo correction
        self.known_words = [
            "search", "find", "show", "count", "books", "book", "author", "by", 
            "orwell", "george", "lee", "harper", "fitzgerald", "huxley", "tolkien",
            "dystopian", "satire", "classic", "fantasy", "published", "year", "in"
        ]

    # --- STEP 1: Text Normalisation ---
    def normalize_text(self, text):
        # Lowercase
        text = text.lower()
        
        # Remove punctuation
        text = re.sub(r'[^\w\s]', '', text)

        words = text.split()
        corrected_words = []

        # Fix typos and map synonyms
        for word in words:
            # Typo correction (if word is not numeric and close to a known word)
            if not word.isdigit():
                closest = min(self.known_words, key=lambda w: levenshtein_distance(word, w))
                if levenshtein_distance(word, closest) <= 2:  # Typo threshold
                    word = closest

            # Map synonyms
            word = self.synonyms.get(word, word)
            corrected_words.append(word)

        normalized_str = " ".join(corrected_words)
        
        # Multi-word phrase synonym replacement
        for syn, target in self.synonyms.items():
            if " " in syn:
                normalized_str = normalized_str.replace(syn, target)

        return normalized_str

    # --- STEP 2: Intent Recognition ---
    def recognize_intent(self, text):
        if "count" in text or "how many" in text:
            return "count_books"
        elif "all" in text and "books" in text:
            return "list_all"
        elif any(verb in text for verb in ["search", "find", "show", "by", "in"]):
            return "search_books"
        return "unknown"

    # --- STEP 3: Entity Extraction ---
    def extract_entities(self, text):
        entities = {}

        # 1. Extract 4-digit Year
        year_match = re.search(r'\b(19\d\d|20\d\d)\b', text)
        if year_match:
            entities["year"] = int(year_match.group(1))

        # 2. Extract Author
        authors = ["george orwell", "harper lee", "f. scott fitzgerald", "aldous huxley", "j.r.r. tolkien", "orwell", "lee", "huxley", "tolkien"]
        for author in authors:
            if author in text:
                entities["author"] = author
                break

        # 3. Extract Genre
        genres = ["dystopian", "satire", "classic", "fantasy"]
        for genre in genres:
            if genre in text:
                entities["genre"] = genre
                break

        return entities

    # --- STEP 4: Response Generation & Clarification ---
    def process_query(self, raw_query):
        print(f"\n🗣️  User Query: '{raw_query}'")
        
        # Pipeline Steps
        norm_text = self.normalize_text(raw_query)
        intent = self.recognize_intent(norm_text)
        entities = self.extract_entities(norm_text)

        print(f"🔧 Normalized: '{norm_text}'")
        print(f"🎯 Intent: {intent} | Entities: {entities}")

        # Intent handling and Clarification
        if intent == "list_all":
            titles = [f"'{b['title']}' by {b['author'].title()}" for b in self.db]
            return f"🤖 Here are all the books in the database:\n   - " + "\n   - ".join(titles)

        elif intent in ["search_books", "count_books"]:
            # Clarification check: Require at least one entity to filter by
            if not entities:
                return "🤖 I understand you want to search for books, but could you specify an author, publication year, or genre?"

            # Filter database
            results = self.db
            if "author" in entities:
                results = [b for b in results if entities["author"] in b["author"]]
            if "year" in entities:
                results = [b for b in results if b["year"] == entities["year"]]
            if "genre" in entities:
                results = [b for b in results if b["genre"] == entities["genre"]]

            # Format Response
            if intent == "count_books":
                return f"🤖 I found {len(results)} matching book(s)."

            if not results:
                return "🤖 Sorry, I couldn't find any books matching your criteria."

            formatted_books = [f"'{b['title'].title()}' by {b['author'].title()} ({b['year']})" for b in results]
            return "🤖 Found the following books:\n   - " + "\n   - ".join(formatted_books)

        else:
            return "🤖 I'm not sure how to help with that. You can ask me to find books by author, year, genre, or count them!"


# --- Demonstration ---
if __name__ == "__main__":
    nli = BookDatabaseNLI()

    test_queries = [
        "Find books written by Orwel",              # Typo ('Orwel') + Synonym ('written')
        "How many dystopian books are there?",      # Intent ('count_books') + Genre ('dystopian')
        "Lookup books published in 1949",           # Synonym ('Lookup', 'published') + Year ('1949')
        "Show me books",                             # Incomplete query -> Triggers Clarification
        "Get books pennned by Harper Lee",          # Typo ('pennned') + Author ('harper lee')
    ]

    for q in test_queries:
        response = nli.process_query(q)
        print(response)