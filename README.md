# AI Interviewer

AI Interviewer helps job seekers practise for interviews using questions based on their target role and resume. Users can practise by text or with a video interviewer, then receive a scorecard with answer feedback and resume-fit suggestions.

## Features

- Create an account with a full name, email, and password, or try the guest demo.
- Upload a text-readable PDF resume (up to 5 MB).
- Generate three role- and resume-based interview questions.
- Choose a text interview or a video interview.
- Review an interview score, answer summaries, missing skills, and a suggested project.

## Technology

- Python 3.12 (configured local runtime; the project retains its Python 3.10+ compatibility target)
- Streamlit
- Groq for question generation and scoring
- Beyond Presence for the video interviewer
- SQLite for local account records
- pypdf for reading resume PDFs

## Set up locally

### Windows (PowerShell)

From the project folder:

```powershell
py -3.12 -m venv ai-interviewer\.venv312
.\ai-interviewer\.venv312\Scripts\Activate.ps1
python -m pip install -r ai-interviewer\requirements.txt
if (-not (Test-Path .env)) { Copy-Item ai-interviewer\.env.example .env }
```

### macOS or Linux

From the project folder:

```bash
python3.12 -m venv ai-interviewer/.venv312
source ai-interviewer/.venv312/bin/activate
python -m pip install -r ai-interviewer/requirements.txt
[ -f .env ] || cp ai-interviewer/.env.example .env
```

If `.env` already exists, keep it and do not overwrite it with the example.

## Configure API keys

Open the local `.env` file and replace the example values with your own keys:

```text
GROQ_API_KEY=your_groq_api_key
BEY_API_KEY=your_beyond_presence_api_key
```

Never put real API keys in this README, `.env.example`, or any file you upload to GitHub. The root `.gitignore` excludes `.env` files and Streamlit secrets.

## Start the app

With the virtual environment activated, run from the project folder:

**Windows:**

```powershell
python -m streamlit run ai-interviewer\app.py
```

**macOS or Linux:**

```bash
python -m streamlit run ai-interviewer/app.py
```

Then open `http://localhost:8501` in your browser.

## Deploying

Set the main application file to `ai-interviewer/app.py` and configure the deployment environment with the required packages from `ai-interviewer/requirements.txt`. Add `GROQ_API_KEY` and `BEY_API_KEY` through the host's private secrets/settings interface; do not upload `.env`.

The app sends resume text and interview answers to Groq for question generation and scoring. Video interview audio and transcript processing use Beyond Presence. Review those providers' privacy and data-retention policies before using personal information.

## Data and privacy

- The local `ai-interviewer/.auth_users.sqlite3` file stores account names, email addresses, password hashes, and account creation dates. It is excluded from Git.
- Interview details and results are kept in the active Streamlit session, not in the account database.
- Uploaded resumes are read in memory and are not saved as local resume files by the app.
- Account passwords are stored as salted hashes, not plain text.

## Project structure

```text
.
|-- .env                         # Local only; ignored by Git
|-- .gitignore
|-- PRD.md
|-- README.md
`-- ai-interviewer/
    |-- .env.example             # Safe template; no real keys
    |-- .streamlit/
    |   `-- config.toml
    |-- ai_helpers.py
    |-- app.py
    |-- auth_store.py
    |-- avatar.py
    |-- requirements.txt
    `-- utils.py
```
