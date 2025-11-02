from flask import Flask, render_template, request, redirect, url_for, send_from_directory, flash
import os, re, json, datetime
try:
    from PyPDF2 import PdfReader
    pdf_available = True
except Exception:
    pdf_available = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_DIR = os.path.join(BASE_DIR, 'input_files', 'sample_inputs')
UPLOAD_DIR = os.path.join(BASE_DIR, 'input_files', 'uploads')
OUTPUT_DIR = os.path.join(BASE_DIR, 'extracted_files')
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

app = Flask(__name__, template_folder='ui/templates', static_folder='ui/static')
app.secret_key = 'darkfinalkey'

BANK_FILES = {
    'SBI Bank': 'SBI.pdf',
    'Bank of Baroda': 'BankOfBaroda.pdf',
    'Axis Bank': 'Axis.pdf',
    'Punjab National Bank': 'PNB.pdf',
    'HDFC Bank': 'HDFC.pdf'
}

patterns = {
    'card_last4': r'(?:Card|Account)[^0-9]{0,10}(\d{4})',
    'total_balance': r'(?:Total\s+Due|Amount\s+Due|Balance|Total\s+Balance)[^0-9₹]{0,10}₹?\s*([0-9,]+\.\d{1,2}|[0-9,]+)',
    'due_date': r'(?:Payment\s+Due\s+Date|Due\s+Date)[^A-Za-z0-9]{0,10}([A-Za-z0-9 ,./-]+)'
}

def extract_text_from_pdf(path):
    if not pdf_available:
        return ''
    try:
        reader = PdfReader(path)
        return "\n".join(p.extract_text() or '' for p in reader.pages)
    except Exception:
        return ''

def extract_from_text(text):
    data = {}
    for k, pat in patterns.items():
        m = re.search(pat, text, re.IGNORECASE)
        data[k] = m.group(1) if m else None
    return data

@app.route('/')
def index():
    return render_template('index.html', banks=list(BANK_FILES.keys()))

@app.route('/parse_sample', methods=['POST'])
def parse_sample():
    bank = request.form.get('bank_choice')
    if not bank or bank not in BANK_FILES:
        flash('Invalid bank selection', 'error')
        return redirect(url_for('index'))
    pdf_name = BANK_FILES[bank]
    pdf_path = os.path.join(SAMPLE_DIR, pdf_name)
    text = extract_text_from_pdf(pdf_path)
    data = extract_from_text(text)
    fname = f"{bank.replace(' ', '_').lower()}_{datetime.date.today()}.json"
    outpath = os.path.join(OUTPUT_DIR, fname)
    with open(outpath, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
    flash(f'{bank} statement parsed successfully!', 'success')
    return redirect(url_for('result', json_file=fname, bank=bank))

@app.route('/upload', methods=['POST'])
def upload():
    f = request.files.get('statement')
    if not f:
        flash('No file selected', 'error')
        return redirect(url_for('index'))
    filename = f.filename.replace(' ', '_')
    save_path = os.path.join(UPLOAD_DIR, filename)
    f.save(save_path)
    text = extract_text_from_pdf(save_path) if filename.lower().endswith('.pdf') else f.read().decode('utf-8', 'ignore')
    data = extract_from_text(text)
    fname = f"uploaded_{datetime.date.today()}.json"
    outpath = os.path.join(OUTPUT_DIR, fname)
    with open(outpath, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
    flash('File parsed and saved successfully!', 'success')
    return redirect(url_for('result', json_file=fname, bank='Uploaded File'))

@app.route('/result/<json_file>')
def result(json_file):
    bank = request.args.get('bank', 'Unknown')
    path = os.path.join(OUTPUT_DIR, json_file)
    if not os.path.exists(path):
        flash('Result file not found', 'error')
        return redirect(url_for('index'))
    with open(path, 'r', encoding='utf-8') as fh:
        data = json.load(fh)
    return render_template('result.html', data=data, json_file=json_file, bank=bank)

@app.route('/download/<name>')
def download(name):
    return send_from_directory(OUTPUT_DIR, name, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
