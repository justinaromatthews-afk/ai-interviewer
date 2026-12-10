import os

import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader

# Load secret values once when this module is imported.
load_dotenv()


# Find a secret key in the environment or in Streamlit deployment secrets.
def get_key(name):
    value = os.getenv(name)
    if value:
        return value
    try:
        # Deployment secrets are the second place allowed for API keys.
        value = st.secrets[name]
    except Exception:
        value = ""
    if not value:
        raise Exception(
            f"A required API key is missing. Open your .env file, add {name}, and restart the app."
        )
    return value


# Read uploaded PDF text in memory and enforce the resume text limits.
def read_resume(uploaded_file):
    try:
        # A file name is checked again even though the uploader also filters it.
        name = getattr(uploaded_file, "name", "")
        if not name.lower().endswith(".pdf"):
            raise Exception("That file is not a PDF. Please upload your resume as a .pdf file.")

        reader = PdfReader(uploaded_file)
        if reader.is_encrypted:
            raise Exception(
                "I couldn't open this PDF. It may be damaged or password-protected. Please try another file."
            )
        text_parts = []
        for page in reader.pages:
            text_parts.append(page.extract_text() or "")
        text = "\n".join(text_parts).strip()
    except Exception as error:
        # Keep the public PDF errors while hiding damaged-file technical details.
        message = str(error)
        if message.startswith("That file is not a PDF.") or message.startswith("I couldn't open"):
            raise
        raise Exception(
            "I couldn't open this PDF. It may be damaged or password-protected. Please try another file."
        ) from error

    if len(text) < 100:
        raise Exception(
            "I couldn't find any text in this PDF. It may be a scanned picture. "
            "Please upload a PDF where you can select and copy the text."
        )
    return text[:6000]


# Turn text into a safe single line and enforce a maximum length.
def clean_one_line(text, max_length):
    if text is None:
        return ""
    words = str(text).replace("\r", " ").replace("\n", " ").split()
    clean_text = " ".join(words)
    return clean_text[:max_length]
