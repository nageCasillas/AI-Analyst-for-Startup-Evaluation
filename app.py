from flask import Flask, request, render_template, redirect, url_for
import os
import tempfile
from utils.parsers import extract_text_from_file
from utils.analyst import run_analysis, DealNote

# ---- CONFIG ----
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = tempfile.gettempdir()

# ---- GLOBAL STORE ----
DEAL_NOTES: list[DealNote] = []

# ---- FLASK ROUTES ----
@app.route('/')
def index():
    return render_template('index.html', notes=DEAL_NOTES)

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return redirect(url_for('index'))
    file = request.files['file']
    if file.filename == '':
        return redirect(url_for('index'))

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)

    # Parse file into text
    content = extract_text_from_file(filepath)

    # Run Gemini + LangGraph analysis
    dealnote: DealNote = run_analysis(content)

    DEAL_NOTES.append(dealnote)

    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
