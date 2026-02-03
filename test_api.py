import google.generativeai as genai
import os
from dotenv import load_dotenv

# Loading environment variables
# I'm loading the .env file here to access my API key securely.
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    # If the variable is empty, I need to be warned so I can fix the .env file.
    print("ERROR: API Key not found! I need to check my .env file.")
else:
    # Just printing the first few characters to verify it loaded correctly, keeping the rest hidden for security.
    print(f"API Key found: {api_key[:5]}... (hidden)")
    
    try:
        # Configuring the library with the key I retrieved.
        genai.configure(api_key=api_key)
        
        print("\n--- List of Available Models ---")
        found_any = False
        
        # I'm iterating through all models available to my API key.
        for m in genai.list_models():
            # I only care about models that can generate content (text/chat), so I'm filtering the others out.
            if 'generateContent' in m.supported_generation_methods:
                print(f"- {m.name}")
                found_any = True
        
        if not found_any:
            # If nothing shows up, it might be a region issue or a permissions problem with my key.
            print("NO MODELS FOUND. There might be an API Key issue or region restriction.")
            
    except Exception as e:
        # Catching any errors here to understand what went wrong during the request.
        print(f"\nAn error occurred: {e}")