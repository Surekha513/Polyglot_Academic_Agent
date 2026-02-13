# Vignan AI Chatbot (Dual College)

## 1. Project Overview

This is a sophisticated, AI-powered chatbot designed to serve as an intelligent assistant for two Vignan colleges: Vignan Nirula and Vignan Lara. It leverages Google's powerful Gemini model to provide accurate information based on real-time scraped college data. The frontend is a clean, responsive web interface built with Flask, HTML, and vanilla JavaScript.

---

## 2. Key Features

-   **Dual College Support:** Seamlessly switch between Vignan Nirula and Vignan Lara for college-specific information.
-   **Natural Language Understanding:** Powered by Google's Gemini API to understand and respond to complex user queries.
-   **Student Record Search:** Instantly find student details by Registration Number or by (fuzzy) Name search.
-   **Multi-language Support:** Interact with the chatbot in English, Telugu, or Hindi.
-   **Voice-to-Text Input:** Use the microphone for hands-free queries.
-   **Rich Content Responses:** Displays formatted text, images, and PDF documents directly in the chat.
-   **Data Scraper:** Includes a Python script (`scrape.py`) to automatically fetch and update college data.

---

## 3. Technology Stack

-   **Backend:** Python, Flask
-   **AI Model:** Google Gemini 2.0 Flash (via `google-generativeai`)
-   **Frontend:** HTML5, CSS3, JavaScript
-   **Web Server:** Gunicorn (for production)
-   **Deployment:** Vercel / Gunicorn-compatible platforms

---

## 4. Local Setup & Installation Guide

Follow these steps to run the project on your local machine.

**Prerequisites:**
*   Python 3.8+
*   pip (Python package installer)

**Steps:**

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-link>
    cd vignan_ai_chatbot
    ```

2.  **Create a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up Environment Variables:**
    -   Create a file named `.env` in the root directory.
    -   Copy the contents from `.env.example` into `.env`.
    -   **Get your Google API Key:** Go to [Google AI Studio](https://aistudio.google.com/app/apikey) and create a new API key.
    -   Paste your key into the `.env` file.

5.  **Generate College Data:**
    The chatbot relies on data files. Run the scraper to generate them:
    ```bash
    python scrape.py
    ```
    This will create `vignannirula.txt` and `vignanlara.txt`.

6.  **Run the Application:**
    ```bash
    flask run
    ```
    Open your browser and navigate to `http://127.0.0.1:5000`.

---

## 5. Deployment Instructions (Vercel)

This project is configured for easy deployment on Vercel.

1.  **Push to GitHub/GitLab:** Upload your project to a private Git repository. Ensure your `.gitignore` is correctly configured.
2.  **Create a Vercel Account:** Sign up at [vercel.com](https://vercel.com).
3.  **Import Project:** Import your Git repository into Vercel. Vercel will automatically detect it as a Python project using the `vercel.json` file.
4.  **Configure Environment Variables:** In the Vercel project settings, go to "Environment Variables" and add your `GOOGLE_API_KEY`.
5.  **Deploy:** Click the "Deploy" button. Vercel will handle the build and deployment process.