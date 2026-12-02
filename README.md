AI Health Assistant — Gemini API + Streamlit
This version uses Google's Gemini API instead of the OpenAI API.
Users can type symptoms naturally; the app sends the recent conversation
to Gemini and displays the generated response.
1. Requirements
- Python 3.10 or newer
- A Gemini API key from Google AI Studio
- Internet connection
2. Install the packages
Open this project folder in VS Code, open Terminal, and run:
python -m pip install -r requirements.txt
3. Get a Gemini API key
Visit:

https://aistudio.google.com/app/apikey

Create an API key and keep it private.
4. Add the API key safely
The project contains a .streamlit folder. Inside it, create a file named
secrets.toml.

Put this inside .streamlit/secrets.toml:
GEMINI_API_KEY = "PASTE_YOUR_GEMINI_API_KEY_HERE"
Replace the example text with your real key.

Do not share this file or upload it to GitHub. The .gitignore file excludes
it from Git commits.

Alternatively, in Windows PowerShell, set the key for the current terminal:
$env:GEMINI_API_KEY="PASTE_YOUR_GEMINI_API_KEY_HERE"
5. Run the application
From the project folder, run:
python -m streamlit run app.py
The app normally opens at:

http://localhost:8501
6. Change the Gemini model (optional)
The default model is gemini-3.8-flash. If that model is not available to
your API key, change GEMINI_MODEL near the top of app.py to a model ID
currently available in your Google AI Studio account.
Important
- Gemini API usage is subject to Google's rate limits, availability, and
  pricing. Check your Google AI Studio account for current limits and costs.
- This is a learning prototype, not a clinically validated medical product.
  Gemini can make mistakes. Do not use it for emergencies, diagnosis,
  prescriptions, or treatment decisions.
- Before real-world use, obtain clinical review, privacy/security review,
  user consent, and any required legal/regulatory review.
- Avoid collecting identifying or sensitive patient information in a
  student prototype.