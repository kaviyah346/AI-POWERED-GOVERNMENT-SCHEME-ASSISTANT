import json
import os
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer

# Load the model
try:
    print("Loading Sentence Transformer model...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
except Exception as e:
    print(f"Error loading model: {e}")
    model = None

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, 'data', 'schemes.json')
EMBEDDINGS_PATH = os.path.join(BASE_DIR, 'data', 'embeddings.pkl')

def load_schemes():
    """Load schemes from the JSON file."""
    if not os.path.exists(DATA_PATH):
        print(f"Error: Could not find {DATA_PATH}")
        return []
    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def generate_embeddings():
    """Generate or load embeddings for all schemes."""
    schemes = load_schemes()
    if not schemes:
        return [], []

    # If embeddings already exist, load them
    if os.path.exists(EMBEDDINGS_PATH):
        print("Loading existing embeddings from file...")
        with open(EMBEDDINGS_PATH, 'rb') as f:
            embeddings = pickle.load(f)
        return schemes, embeddings

    print("Generating new embeddings...")
    # Create text representation for each scheme for embedding
    scheme_texts = []
    for s in schemes:
        # Combine relevant fields for embedding
        text = f"Name: {s['name']}. Category: {s['category']}. Description: {s['description']}. Benefits: {s['benefits']}"
        scheme_texts.append(text)

    if model:
        embeddings = model.encode(scheme_texts)
        # Save embeddings
        with open(EMBEDDINGS_PATH, 'wb') as f:
            pickle.dump(embeddings, f)
        print("Embeddings saved locally.")
    else:
        embeddings = []
    return schemes, embeddings

def cosine_similarity(vec1, vec2):
    """Compute cosine similarity between two vectors."""
    dot_product = np.dot(vec1, vec2)
    norm_a = np.linalg.norm(vec1)
    norm_b = np.linalg.norm(vec2)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot_product / (norm_a * norm_b)

def retrieve_schemes(query, top_k=3):
    """Retrieve top-k relevant schemes for a given query."""
    schemes, embeddings = generate_embeddings()
    if not model or not schemes or len(embeddings) == 0:
        return []

    # Encode query
    query_embedding = model.encode([query])[0]

    # Calculate similarities
    similarities = []
    for i, emb in enumerate(embeddings):
        sim = cosine_similarity(query_embedding, emb)
        similarities.append((sim, schemes[i]))

    # Sort descending based on similarity
    similarities.sort(key=lambda x: x[0], reverse=True)

    # Return top K schemes
    # Return just the scheme objects
    results = [s[1] for s in similarities[:top_k]]
    return results

if __name__ == "__main__":
    # Test block
    print("Testing embeddings creation...")
    res = retrieve_schemes("I am looking for farming loans.")
    for r in res:
         print(r['name'])
