# LearnMate AI – SIC 2.0-24

A beginner-friendly prototype of an AI Learning Companion for Students.

## Included features
- Streamlit web interface
- Student profile and SQLite storage
- Starter quizzes for DBMS and Python
- Transparent rule-based learning status and revision suggestions
- PDF text extraction and TF-IDF retrieval (RAG retrieval stage)
- Optional LLM answer generation through the OpenAI API
- Optional Logistic Regression learning demo using synthetic CSV data

## Important notes
- `data/synthetic_training_data.csv` is randomly generated demonstration data. It is NOT real student data and must NOT be used to make real educational decisions or to claim real-world model accuracy.
- The main application prediction is rule-based. The ML practice lab is an optional learning demonstration.
- The RAG retrieval uses TF-IDF, which is lightweight keyword-based retrieval. Scanned PDFs need OCR and are not supported in this version.
- Without an LLM API key, the study assistant displays retrieved passages rather than generating a new AI answer.
- Do not upload private or sensitive student records to a third-party AI service.

## 1. Open the project
Extract the ZIP. In VS Code choose File > Open Folder and select `LearnMate_AI`.

## 2. Create and activate a virtual environment (recommended)
Windows PowerShell:
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```
If PowerShell blocks activation, use Command Prompt:
```bat
.venv\Scripts\activate.bat
```

## 3. Install packages
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Run
```bash
streamlit run app.py
```
Streamlit will show a local URL, usually http://localhost:8501.

## 5. Optional LLM setup
The app works without an API key. To enable generated answers, set an API key in the terminal before starting Streamlit.

PowerShell (current terminal only):
```powershell
$env:OPENAI_API_KEY="paste-your-key-here"
$env:OPENAI_MODEL="gpt-4.1-mini"
streamlit run app.py
```

Command Prompt:
```bat
set OPENAI_API_KEY=paste-your-key-here
set OPENAI_MODEL=gpt-4.1-mini
streamlit run app.py
```
Never put a real API key in source code or commit it to Git.

## 6. First test
1. Open Dashboard.
2. Take DBMS > Normalization quiz.
3. Submit answers and inspect the feedback.
4. Open My progress.
5. Open Study assistant (RAG) and ask: "What is normalization?"
6. Open ML practice lab and inspect the synthetic dataset. Optionally train the demo classifier.

## Project structure
```text
LearnMate_AI/
├── app.py
├── quiz_bank.json
├── requirements.txt
├── modules/
│   ├── database.py
│   ├── predictor.py
│   ├── rag.py
│   └── llm.py
├── data/
│   └── synthetic_training_data.csv
├── study_material/
│   └── sample_dbms_notes.txt
└── README.md
```

## Troubleshooting
- `streamlit is not recognized`: run `python -m streamlit run app.py`.
- `ModuleNotFoundError`: activate the environment and run `pip install -r requirements.txt`.
- PDF gives no text: it may be scanned; use a text-based PDF for this version.
- LLM errors: verify API key, account access, model name and internet connection. The app falls back to retrieved notes if the API call fails.
