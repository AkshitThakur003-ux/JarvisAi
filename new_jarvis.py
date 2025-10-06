import wikipedia
import pyttsx3
import requests
# --- Utility Functions ---
def fetch_wikipedia_summary(query):
    try:
        summary = wikipedia.summary(query, sentences=2)
        return summary
    except Exception:
        return None

def fetch_joke():
    url = "https://v2.jokeapi.dev/joke/Any?type=single"
    try:
        response = requests.get(url)
        data = response.json()
        if response.status_code == 200 and 'joke' in data:
            return data['joke']
        else:
            return "Couldn't fetch a joke right now."
    except Exception as e:
        return f"Error: {e}"

def fetch_fact(query):
    url = f"https://api.duckduckgo.com/?q={query}&format=json&no_redirect=1&no_html=1"
    try:
        response = requests.get(url)
        data = response.json()
        if data.get('AbstractText'):
            return data['AbstractText']
        if data.get('Answer'):
            return data['Answer']
        # Check RelatedTopics for possible answers
        related = data.get('RelatedTopics', [])
        for topic in related:
            if isinstance(topic, dict) and topic.get('Text'):
                return topic['Text']
        return "Sorry, I couldn't find an answer to your question. Try rephrasing or asking something else."
    except Exception as e:
        return f"Error: {e}"
import speech_recognition as sr
import pyttsx3
import requests
import json
import re
import os
import subprocess
import webbrowser

# Configuration
API_KEY = os.getenv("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")
 # Replace with your own
API_URL = "https://openrouter.ai/api/v1/chat/completions"


HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://your-site-or-project.com",
    "X-Title": "Jarvis Assistant"
}

# Initialize
engine = pyttsx3.init()
engine.setProperty("rate", 180)

recognizer = sr.Recognizer()
microphone = sr.Microphone()

def callback(recognizer, audio):
    try:
        command = recognizer.recognize_google(audio)
        if command.lower() == "stop":
            engine.stop()
            print("Speech stopped by user")
    except:
        pass

stop_listening = recognizer.listen_in_background(microphone, callback)

def speak(text, allow_interruption=False):
    if allow_interruption:
        stop_listening(wait_for_stop=False)
        stop_listening_new = recognizer.listen_in_background(microphone, callback)
    engine.say(text)
    engine.runAndWait()
    if allow_interruption:
        stop_listening_new(wait_for_stop=False)

def listen():
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source)
        print("🎤 Listening...")
        audio = recognizer.listen(source)
    try:
        print("🔍 Recognizing...")
        query = recognizer.recognize_google(audio)
        print("You said:", query)
        return query
    except:
        return None

def clean_response(text):
    text = re.sub(r'\\n|\n|\r', ' ', text)
    text = re.sub(r'[*_#>\[\]{}|]', '', text)
    text = re.sub(r'\s{2,}', ' ', text)
    return text.strip()

def chat_with_deepseek(prompt):
    try:
        data = {
            "model": "deepseek/deepseek-r1-zero:free",
            "messages": [
                {"role": "system", "content": "You are Jarvis, an intelligent AI assistant."},
                {"role": "user", "content": prompt}
            ]
        }
        response = requests.post(API_URL, headers=HEADERS, data=json.dumps(data))
        print("🔁 API Status:", response.status_code)   # <--- added debug
        print("Response text:", response.text)         # <--- see actual error
        if response.status_code == 200:
            result = response.json()
            raw_answer = result["choices"][0]["message"]["content"]
            print("🧠 AI Raw Response:", raw_answer)
            return clean_response(raw_answer)
        else:
            return "Sorry, I couldn't get a response from the AI."
    except Exception as e:
        print("Exception:", str(e))
        return "There was a problem connecting to the AI."


# 💻 Control Functions
def shutdown():
    speak("Shutting down the system.")
    os.system("shutdown /s /t 1")

def open_chrome():
    speak("Opening Chrome.")
    path = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
    subprocess.Popen([path])

def search_google(query):
    speak(f"Searching Google for {query}")
    url = f"https://www.google.com/search?q={query}"
    webbrowser.open(url)

def open_folder(folder_name):
    speak(f"Opening folder {folder_name}")
    folder_path = os.path.join("C:\\Users\\YourUsername\\", folder_name)  # <--- Change this
    if os.path.exists(folder_path):
        os.startfile(folder_path)
    else:
        speak("Sorry, I can't find that folder.")

# 🔁 Main Loop
if __name__ == "__main__":
    speak("Hello, I am Jarvis. Say 'Jarvis' to activate me.", allow_interruption=False)

    while True:
        print("🕒 Waiting for wake word 'Jarvis'...")
        wake_input = listen()

        if wake_input and "jarvis" in wake_input.lower():
            speak("Yes? What would you like me to do?", allow_interruption=False)
            command = listen()

            if command:
                command_lower = command.lower()

                if any(word in command_lower for word in ["exit", "quit", "stop", "bye"]):
                    speak("Goodbye! Have a great day.", allow_interruption=False)
                    break

                elif "shutdown" in command_lower:
                    shutdown()
                    break

                elif "open chrome" in command_lower:
                    open_chrome()

                elif "search for" in command_lower or "google" in command_lower:
                    search_query = command_lower.replace("search for", "").replace("google", "").strip()
                    if search_query:
                        search_google(search_query)
                    else:
                        speak("What should I search for?")

                elif "open folder" in command_lower:
                    folder = command_lower.replace("open folder", "").strip()
                    open_folder(folder)

                elif "joke" in command_lower:
                    joke = fetch_joke()
                    print(joke)
                    speak(joke, allow_interruption=True)

                elif any(q in command_lower for q in ["who is", "what is", "when is", "where is", "prime minister", "president", "capital", "population", "current"]):
                    # Try Wikipedia first
                    answer = fetch_wikipedia_summary(command)
                    if answer:
                        print(answer)
                        speak(answer, allow_interruption=True)
                    else:
                        fact = fetch_fact(command)
                        print(fact)
                        speak(fact, allow_interruption=True)

                else:
                    response = chat_with_deepseek(command)
                    if response:
                        speak(response, allow_interruption=True)
                    else:
                        speak("I couldn't understand the response.", allow_interruption=False)
            else:
                speak("Sorry, I didn't catch that.", allow_interruption=False)