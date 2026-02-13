from flask import Flask, render_template, request, jsonify
from openai import OpenAI 
import re
from difflib import SequenceMatcher
import time
import os
from dotenv import load_dotenv

# --- LOAD ENVIRONMENT VARIABLES ---
load_dotenv()

app = Flask(__name__)

# --- CONFIGURATION FROM ENVIRONMENT VARIABLES ---
API_KEY = os.getenv("OPENROUTER_API_KEY") # CHANGED key name
MODEL_NAME = os.getenv("MODEL_NAME", "google/gemma-3-27b-it:free")
SITE_URL = os.getenv("SITE_URL", "http://localhost:5000") # Added for OpenRouter rankings
SITE_NAME = os.getenv("SITE_NAME", "College AI Chatbot")   # Added for OpenRouter rankings

# --- VALIDATION ---
if not API_KEY or API_KEY == "PASTE_YOUR_OPENROUTER_KEY_HERE":
    raise ValueError("No OPENROUTER_API_KEY found. Please set it in your .env file.")

# --- INITIALIZE OPENROUTER CLIENT (ONCE AT STARTUP) ---
client = None
try:
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=API_KEY,
    )
    app.logger.info(f"Successfully configured OpenRouter client with model: {MODEL_NAME}")
except Exception as e:
    app.logger.error(f"Failed to configure OpenRouter client: {e}")
    client = None

# --- DATA LOADING AND PARSING FUNCTIONS (UNCHANGED) ---

def load_college_text_data(file_path):
    """Load college data from a text file as a string."""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    except FileNotFoundError:
        app.logger.warning(f"Data file not found: {file_path}. Please run scrape.py to generate it.")
        return f"Data for this college ({file_path}) is currently unavailable."

def parse_student_records(file_path):
    """Parse a text file into a structured list of student records."""
    students = []
    current_branch = None
    current_batch = None
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            for line in file:
                line = line.strip()
                if line.startswith("==============================================="):
                    continue
                # Regex for branch headers
                if "Branch Students" in line and "Batch" in line:
                    match = re.search(r"about\s+(.*?)\s(.*?)\sBranch Students\s(\d{4}-\d{4})\s*Batch", line, re.IGNORECASE)
                    if match:
                        current_branch = match.group(2).strip()
                        current_batch = match.group(3).strip()
                elif line.startswith("S.NO,Name,Registration Number"):
                    continue
                elif line:
                    parts = line.split(',')
                    if len(parts) >= 3:
                        s_no = parts[0].strip()
                        reg_no = parts[-1].strip().upper()
                        name = ','.join(parts[1:-1]).strip()
                        students.append({
                            'branch': current_branch,
                            'batch': current_batch,
                            's_no': s_no,
                            'name': name,
                            'reg_no': reg_no
                        })
    except FileNotFoundError:
        app.logger.error(f"Could not parse student records because file does not exist: {file_path}")
    except Exception as e:
        app.logger.error(f"Error parsing student data from {file_path}: {e}")
    return students

# --- LOAD ALL COLLEGE DATA AT STARTUP (UNCHANGED) ---

def load_all_data():
    college_configs = {
        "vignannirula": {"name": "Vignan Nirula", "data_file": "vignannirula.txt"},
        "vignanlara": {"name": "Vignan Lara", "data_file": "vignanlara.txt"}
    }
    loaded_data = {}
    for college_id, config in college_configs.items():
        data_file = config["data_file"]
        loaded_data[college_id] = {
            "name": config["name"],
            "raw_data": load_college_text_data(data_file),
            "student_records": parse_student_records(data_file)
        }
        app.logger.info(f"Loaded data for {config['name']}: {len(loaded_data[college_id]['student_records'])} student records.")
    return loaded_data

college_data_sources = load_all_data()

# --- HELPER FUNCTIONS ---

def extract_potential_identifiers(query):
    reg_no_pattern = r'\b(?:\d{5}[A-Za-z]\d{4}|\d{5}[A-Za-z]\d{2}[A-Za-z]\d)\b'
    name_pattern = r'\b[A-Za-z][a-zA-Z]+(?: [A-Za-z][a-zA-Z]+)+\b'
    reg_nos = re.findall(reg_no_pattern, query, re.IGNORECASE)
    names = re.findall(name_pattern, query, re.IGNORECASE)
    return reg_nos, names

def find_students_by_reg_no(student_records, reg_no):
    reg_no = reg_no.upper().strip()
    return [student for student in student_records if student['reg_no'] == reg_no]

def find_students_by_name(student_records, name, threshold=0.5):
    name = name.lower().strip()
    matching_students = []
    for student in student_records:
        student_name = student['name'].lower()
        ratio = SequenceMatcher(None, name, student_name).ratio()
        if ratio >= threshold:
            matching_students.append(student)
    return matching_students

_regex_patterns = [
    (re.compile(r'(?<!#)#(?!#)'), '\n# '),
    (re.compile(r'(?<!#)##(?!#)'), '\n## '),
    (re.compile(r'(?<!#)###(?!#)'), '\n### '),
    (re.compile(r'(?<![-])\n-*'), '\n\n '),
    (re.compile(r'(?<!\d.)\n\d.(?!\d.)'), '\n\n1. '),
    (re.compile(r'(|[^\n]+|)\n(?!||\s*[-:])'), r'\1\n|' + '-' * 20 + '|\n'),
    (re.compile(r'(\w+)?\n'), r'\n\1\n'),
    (re.compile(r'\n\n'), r'\n\n\n')
]

def format_markdown_response(text):
    for pattern, repl in _regex_patterns:
        text = pattern.sub(repl, text)
    return text

# --- CHANGED: GENERATION LOGIC FOR OPENROUTER ---
def generate_with_retry(client_instance, prompt, retries=3, delay=2):
    for attempt in range(1, retries + 1):
        try:
            completion = client_instance.chat.completions.create(
                extra_headers={
                    "HTTP-Referer": SITE_URL,
                    "X-Title": SITE_NAME,
                },
                model=MODEL_NAME,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=1,
                top_p=0.95,
                max_tokens=1800 # Changed from max_output_tokens to max_tokens for OpenAI/OpenRouter
            )
            # Return just the content string
            return completion.choices[0].message.content
            
        except Exception as e:
            app.logger.error(f"Attempt {attempt} failed during content generation: {e}")
            if attempt == retries:
                raise
            time.sleep(delay)

# --- ROUTES ---

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    # Check if the client was initialized successfully
    if client is None:
        return jsonify({'response': "Error: The AI client is not configured. Please check the server logs.", 'status': 'error'}), 503

    try:
        data = request.json
        user_message = data.get('message', '').strip()
        if not user_message:
            return jsonify({'response': "Please enter a valid question.", 'status': 'error'}), 400

        # --- DYNAMIC COLLEGE SELECTION ---
        college_id = data.get('college', 'vignannirula').lower()
        selected_college = college_data_sources.get(college_id)
        
        if not selected_college:
             return jsonify({'response': "Invalid college selected. Please refresh and try again.", 'status': 'error'}), 400

        college_name = selected_college["name"]
        college_data = selected_college["raw_data"]
        student_records = selected_college["student_records"]
        chatbot_persona = f"{college_name} AI"

        prev_message = data.get('prev_message', '').strip()
        language = data.get('language', 'English')

        reg_nos, names = extract_potential_identifiers(user_message)
        specific_context = ""
        if reg_nos:
            for reg_no in reg_nos:
                matching_students = find_students_by_reg_no(student_records, reg_no)
                if matching_students:
                    student = matching_students[0]
                    specific_context += f"**Student Details:**\n- Name: {student['name']}\n- Registration Number: {student['reg_no']}\n- Branch: {student['branch']}\n- Batch: {student['batch']}\n\n"
                else:
                    specific_context += f"No student found with registration number {reg_no}.\n\n"
        elif names:
            for name in names:
                matching_students = find_students_by_name(student_records, name)
                if matching_students:
                    for student in matching_students:
                        specific_context += f"**Student Details:**\n- Name: {student['name']}\n- Registration Number: {student['reg_no']}\n- Branch: {student['branch']}\n- Batch: {student['batch']}\n\n"
                else:
                    specific_context += f"No student found with a similar name to '{name}'.\n\n"
        
        # --- DYNAMIC PROMPT BUILDING ---
        contextual_prompt = (
            f"College Data for {college_name}: {college_data}\n\n\n"
            "### Instructions:\n"
            f"- You are **{chatbot_persona}**, a helpful AI chatbot for {college_name}.\n"
            "- Provide **accurate**, **concise**, and **user-friendly** responses.\n"
            "- **Carefully analyze all information** in the provided college data. **Double-check for consistency and correctness!** 🔍\n"
            "- Base your answer strictly on the provided college data.\n"
            f"- **Crucial Rule:** Regardless of the user's language, you MUST generate your entire response exclusively in the **{language}** language. Do not use any other language.\n"
            "- **Important:** Always verify that registration numbers, student names, branch names, etc., exactly match the college data.\n"
            "- Interact with users in a human-like manner with relevant emojis.\n"
            "- Do not generate programming code in your response.\n"
            "- If images or documents are relevant, provide their links from the data to be displayed on the frontend.\n"
            f"**Specific Student Details Found:**\n{specific_context}\n\n"
            "- If specific details weren't found above, search the complete college data for the requested information.\n"
            "- First, understand the user's query correctly, then provide the best and most accurate answer by deeply analyzing the complete college data.\n"
            "- Ensure your answer is well-formatted with markdown (bold, lists, etc.).\n"
            f"**User's Prompt is :** {user_message}\n\n**Answer:**"
        )
        if prev_message:
            contextual_prompt = prev_message + "\n\n" + contextual_prompt

        try:
            # Pass the globally initialized client to the retry function
            # CHANGED: function now returns string, not an object with .text
            response_text = generate_with_retry(client, contextual_prompt)
        except Exception as gen_err:
            app.logger.error(f"Content generation failed after retries: {gen_err}")
            return jsonify({'response': "Network error: Unable to generate a response. Please try again later.", 'status': 'error'}), 500

        # CHANGED: Use response_text directly
        formatted_response = format_markdown_response(response_text.strip())
        return jsonify({'response': formatted_response, 'status': 'success'})

    except Exception as e:
        app.logger.error(f"Error in chat endpoint: {e}")
        return jsonify({'response': "An internal error occurred. Please try again.", 'status': 'error'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)