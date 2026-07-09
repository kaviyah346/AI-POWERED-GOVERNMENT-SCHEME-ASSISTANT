import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# Configure the API key using environment variable
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    
# We will use gemini-1.5-pro or gemini-pro. gemini-1.5-flash is good for speeds.
MODEL_NAME = 'gemini-pro'

def generate_answer(query, schemes, user_data, language="English"):
    """
    Generate an answer using Google's Gemini SDK.
    """
    if not GEMINI_API_KEY:
        return "Error: GEMINI_API_KEY is not set. Please configure the .env file."
    
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        
        # Prepare context from retrieved schemes
        schemes_context = ""
        for i, s in enumerate(schemes):
            schemes_context += f"\n--- Scheme {i+1} ---\n"
            schemes_context += f"Name: {s.get('name')}\n"
            schemes_context += f"Description: {s.get('description')}\n"
            schemes_context += f"Benefits: {s.get('benefits')}\n"
            schemes_context += f"Documents Required: {', '.join(s.get('documents', []))}\n"
            schemes_context += f"Next Steps: {s.get('application_process')}\n"
            schemes_context += f"Eligibility Status: {'Yes' if s.get('is_eligible') else 'No'} - {s.get('eligibility_reason')}\n"

        # Construct prompt
        prompt = f"""
You are an expert Government Scheme Assistant. Your job is to help the user understand which government schemes they are eligible for and answer their query based on the context provided.

User Details:
- Age: {user_data.get('age', 'Not provided')}
- Income: {user_data.get('income', 'Not provided')}
- Gender: {user_data.get('gender', 'Not provided')}
- Occupation: {user_data.get('occupation', 'Not provided')}

User Query: "{query}"

Retrieved Schemes Context:
{schemes_context}

Instructions:
1. Answer the user's query clearly and concisely based ONLY on the retrieved schemes context.
2. For each scheme mentioned, clearly state if the user is eligible (Yes/No) and provide the reason based on their User Details and the Eligibility Status in the context.
3. List the required documents and explain the next steps/application process for the schemes.
4. If the retrieved schemes do not answer the user's query, politely say that you don't have information on that specific topic.
5. YOU MUST RESPOND IN THIS LANGUAGE: {language}.

Format your response in Markdown, making it easy to read with bullet points and bold text where appropriate.
"""

        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error communicating with Gemini LLM: {str(e)}"
