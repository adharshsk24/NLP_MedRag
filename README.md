# MedIntel NLP Assistant

MedIntel NLP Assistant is a premium medical research tool designed to help users interact with medical papers and documents using advanced NLP techniques. It features a robust RAG (Retrieval-Augmented Generation) pipeline using BM25 ranking and overlapping chunking for highly accurate information retrieval.

## Features

- **Paper Interaction**: Upload and chat with medical research papers.
- **Advanced NLP**: Implements BM25 retrieval and sliding window chunking for precise context matching.
- **Modern Dashboard**: A clean, responsive UI built with vanilla CSS and JavaScript.
- **Real-time Processing**: Fast document indexing and query response.
- **Secure Handling**: Local SQLite storage for document metadata and chunks.

## Tech Stack

- **Backend**: Python, Flask, SQLite
- **NLP Library**: `pdfplumber` for extraction, Custom BM25 implementation
- **Frontend**: HTML5, CSS3 (Glassmorphism), Vanilla JavaScript

## Installation

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd MED_NLp
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**:
   ```bash
   python app.py
   ```

5. **Access the tool**:
   Open `http://localhost:5000` in your browser.

## Project Structure

- `app.py`: Main Flask server and NLP logic.
- `schema.sql`: Database initialization script.
- `static/`: Frontend assets (CSS, JS, Images).
- `templates/`: HTML templates for the dashboard and chatbot.
- `uploads/`: Temporary storage for uploaded documents.

## License

This project is licensed under the MIT License.
