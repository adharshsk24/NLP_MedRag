import os
import sqlite3
import pdfplumber
import math
import re
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['DATABASE'] = 'medrag.db'

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# --- Advanced Pure Python NLP (BM25 + Overlapping Chunks) ---

STOP_WORDS = set(["a", "an", "the", "and", "or", "but", "if", "then", "else", "when", "at", "from", "by", "for", "with", "about", "against", "between", "into", "through", "during", "before", "after", "above", "below", "to", "up", "down", "in", "out", "on", "off", "over", "under", "again", "further", "then", "once", "is", "are", "was", "were", "be", "been", "being", "have", "has", "had", "having", "do", "does", "did", "doing"])

def clean_tokenize(text):
    return [w for w in re.findall(r'\w+', text.lower()) if w not in STOP_WORDS and len(w) > 2]

class BM25Retriever:
    def __init__(self, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.doc_count = 0
        self.avg_doc_len = 0
        self.doc_freqs = []
        self.doc_lens = []
        self.vocab = {} # word -> idf

    def fit(self, corpus):
        self.doc_count = len(corpus)
        self.doc_lens = [len(doc) for doc in corpus]
        self.avg_doc_len = sum(self.doc_lens) / self.doc_count if self.doc_count > 0 else 0
        
        # Calculate DF
        df = {}
        for doc in corpus:
            unique_words = set(doc)
            for word in unique_words:
                df[word] = df.get(word, 0) + 1
        
        # Calculate IDF
        for word, freq in df.items():
            self.vocab[word] = math.log((self.doc_count - freq + 0.5) / (freq + 0.5) + 1)

    def get_scores(self, query_tokens, corpus_tokens):
        scores = []
        for i, doc in enumerate(corpus_tokens):
            score = 0
            doc_len = self.doc_lens[i]
            # Word frequencies in doc
            freqs = {}
            for word in doc:
                freqs[word] = freqs.get(word, 0) + 1
            
            for word in query_tokens:
                if word in freqs:
                    f = freqs[word]
                    idf = self.vocab.get(word, 0)
                    # BM25 Formula
                    num = idf * f * (self.k1 + 1)
                    den = f + self.k1 * (1 - self.b + self.b * doc_len / self.avg_doc_len)
                    score += num / den
            scores.append(score)
        return scores

# --- Database Setup ---
def get_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with app.app_context():
        db = get_db()
        with open('schema.sql', 'r') as f:
            db.cursor().executescript(f.read())
        db.commit()

# --- NLP Processing ---
def process_document(file_path, filename):
    text = ""
    if filename.endswith('.pdf'):
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text += (page.extract_text() or "") + "\n"
        except:
            text = "Error extracting text from PDF."
    elif filename.endswith('.txt'):
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
    
    text = text.replace('\n', ' ').strip()
    
    # Overlapping Chunking (Sliding Window)
    sentences = re.split(r'(?<=[.!?]) +', text)
    chunks = []
    chunk_size = 5 # sentences per chunk
    overlap = 2    # overlapping sentences
    
    for i in range(0, len(sentences), chunk_size - overlap):
        chunk = " ".join(sentences[i:i + chunk_size])
        if len(chunk.strip()) > 50:
            chunks.append(chunk.strip())
        if i + chunk_size >= len(sentences):
            break
            
    return text, chunks

# --- Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chatbot')
def chatbot():
    return render_template('chatbot.html')

@app.route('/upload_page')
def upload_page():
    return render_template('upload.html')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)
    
    full_text, chunks = process_document(file_path, filename)
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute("INSERT INTO documents (filename, content) VALUES (?, ?)", (filename, full_text))
    doc_id = cursor.lastrowid
    
    for chunk in chunks:
        cursor.execute("INSERT INTO chunks (document_id, content) VALUES (?, ?)", (doc_id, chunk))
    
    db.commit()
    return jsonify({"message": "File uploaded and processed", "doc_id": doc_id, "chunks": len(chunks)})

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    query = (data.get('query') or "")
    doc_id = data.get('doc_id')
    
    if not query:
        return jsonify({"error": "No query provided"}), 400
    
    db = get_db()
    cursor = db.cursor()
    
    if doc_id:
        cursor.execute("SELECT content FROM chunks WHERE document_id = ?", (doc_id,))
    else:
        cursor.execute("SELECT content FROM chunks")
    
    rows = cursor.fetchall()
    if not rows:
        return jsonify({"answer": "No documents found. Please upload a paper first.", "citations": []})
    
    chunk_texts = [row['content'] for row in rows]
    
    # NLP Pipeline: Tokenize
    corpus_tokens = [clean_tokenize(c) for c in chunk_texts]
    query_tokens = clean_tokenize(query)
    
    # BM25 Ranking
    bm25 = BM25Retriever()
    bm25.fit(corpus_tokens)
    scores = bm25.get_scores(query_tokens, corpus_tokens)
    
    # Combine results
    results = []
    for i, score in enumerate(scores):
        if score > 0:
            results.append({"content": chunk_texts[i], "score": score})
    
    results.sort(key=lambda x: x['score'], reverse=True)
    results = results[:3]
    
    if not results:
        return jsonify({
            "answer": "I carefully analyzed the documents but couldn't find a relevant answer to your specific query. Try rephrasing your question with keywords like: " + ", ".join(query_tokens[:3]),
            "citations": [],
            "confidence": 0
        })
    
    # "Perfect" synthesis: combine the top 2 highly relevant chunks for completeness
    best_answer = results[0]['content']
    if len(results) > 1 and results[1]['score'] > results[0]['score'] * 0.7:
        # Check if they are already similar or distinct
        if results[1]['content'][:50] not in best_answer:
            best_answer += "\n\nFurthermore: " + results[1]['content']
            
    citations = [{"text": res['content'][:100] + "...", "score": res['score']} for res in results]
    
    return jsonify({
        "answer": best_answer,
        "citations": citations,
        "confidence": min(1.0, results[0]['score'] / 10.0) # Normalized approx
    })

@app.route('/api/documents', methods=['GET'])
def get_documents():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT id, filename, upload_date FROM documents ORDER BY upload_date DESC")
    docs = [dict(row) for row in cursor.fetchall()]
    return jsonify(docs)

@app.route('/api/document/<int:doc_id>', methods=['DELETE'])
def delete_document(doc_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM chunks WHERE document_id = ?", (doc_id,))
    cursor.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
    db.commit()
    return jsonify({"message": "Document deleted"})

if __name__ == '__main__':
    if not os.path.exists(app.config['DATABASE']):
        init_db()
    app.run(debug=True, port=5000)
