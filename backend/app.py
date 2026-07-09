from flask import Flask, request, jsonify
from flask_cors import CORS
from rag import retrieve_schemes
from logic import filter_schemes
from llm import generate_answer

app = Flask(__name__)
# Enable CORS for all routes so frontend can communicate with it
CORS(app)

@app.route('/ask', methods=['POST'])
def ask():
    """
    Main endpoint for answering user queries using RAG + LLM.
    Expects JSON:
    {
       "query": "string",
       "user_data": {
           "age": "int",
           "income": "int",
           "gender": "string",
           "occupation": "string"
       },
       "language": "string" # Optional
    }
    """
    data = request.json
    if not data or 'query' not in data:
        return jsonify({"error": "Missing 'query' in request body"}), 400
        
    query = data.get('query')
    user_data = data.get('user_data', {})
    language = data.get('language', 'English')
    
    try:
        # Step 1: Retrieve relevant schemes using RAG (Sentence Transformers)
        raw_schemes = retrieve_schemes(query, top_k=3)
        
        # Step 2: Apply basic eligibility rules
        filtered_schemes = filter_schemes(raw_schemes, user_data)
        
        # Step 3: Generate answer using Gemini LLM
        answer = generate_answer(query, filtered_schemes, user_data, language)
        
        return jsonify({
            "answer": answer,
            "retrieved_schemes": filtered_schemes
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/recommend', methods=['POST'])
def recommend():
    """
    Endpoint that just returns recommendations without LLM processing.
    Expects JSON:
    {
       "user_data": { ... }
    }
    """
    data = request.json
    if not data or 'user_data' not in data:
        return jsonify({"error": "Missing 'user_data' in request body"}), 400
        
    user_data = data.get('user_data')
    
    # Just retrieving all schemes and filtering them. 
    # Or we could just use a dummy query like 'all schemes'
    from rag import load_schemes
    all_schemes = load_schemes()
    filtered = filter_schemes(all_schemes, user_data)
    
    # Sort eligible first
    recommendations = sorted(filtered, key=lambda x: x.get('is_eligible', False), reverse=True)
    
    return jsonify({
        "recommendations": recommendations[:5] # Top 5
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
