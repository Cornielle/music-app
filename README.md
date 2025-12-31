# Music AI Search Project

A React + Python application that uses local AI (Ollama) to search for music-related content, displaying tablature and music sheet notation dynamically.

## Features

- 🎵 **Music Search**: Search for songs, chord progressions, scales, and musical patterns
- 🎸 **Tablature Display**: View guitar tablature in a clean, readable format
- 🎼 **Music Sheet Display**: View music notation using ABC notation format
- ⏱️ **Metronome**: Built-in metronome with adjustable BPM
- 🤖 **Local AI**: Uses Ollama for local AI processing (no cloud API needed)
- 📚 **RAG System**: Retrieval Augmented Generation with music knowledge base for accurate, context-aware responses

## Prerequisites

- Node.js (v18 or higher)
- **Python 3.12+** (3.12, 3.13, or 3.14 all work)
- Ollama installed and running locally

## Setup

### 1. Install Ollama

First, install Ollama on your system:

**macOS:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**Windows:**
Download from [ollama.ai](https://ollama.ai)

### 2. Start Ollama and Pull a Model

```bash
# Start Ollama service
ollama serve

# In another terminal, pull a model (llama2 is recommended for this use case)
ollama pull llama2

# Or use a smaller/faster model:
ollama pull mistral
```

### 3. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Upgrade pip
pip install --upgrade pip setuptools wheel

# Install dependencies
pip install -r requirements.txt
```

**Note:** The project uses **ChromaDB** for vector storage with compatible versions.

### 4. Frontend Setup

```bash
cd frontend
npm install
```

## Running the Application

**Important:** Always start Ollama first!

1. **Terminal 1 - Start Ollama:**
   ```bash
   ollama serve
   ```
   Keep this terminal open.

2. **Terminal 2 - Start Backend:**
   ```bash
   cd backend
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   python -m app.main
   ```
   Backend runs on `http://localhost:8000` with hot reload enabled by default.
   
   **To disable hot reload (production):**
   ```bash
   RELOAD=false python -m app.main
   ```

3. **Terminal 3 - Start Frontend:**
   ```bash
   cd frontend
   npm run dev
   ```
   Frontend runs on `http://localhost:3000`

## Usage

1. **Start Ollama** (in a separate terminal):
   ```bash
   ollama serve
   ```

2. **Start the backend**:
   ```bash
   cd backend
   source venv/bin/activate
   python -m app.main
   ```

3. **Start the frontend** (in another terminal):
   ```bash
   cd frontend
   npm run dev
   ```

4. Open your browser to `http://localhost:3000`
5. Enter a music-related query, such as:
   - "C major scale"
   - "I-V-vi-IV progression"
   - "jazz progression"
   - "G major scale"
   - "A minor scale"
6. View the results in the tablature and music sheet tabs
7. Use the metronome to practice along with the music

## Project Structure

```
music-project/
├── frontend/          # React application
│   ├── src/
│   │   ├── components/
│   │   │   ├── SearchBar.jsx
│   │   │   ├── MusicDisplay.jsx
│   │   │   ├── TablatureDisplay.jsx
│   │   │   ├── MusicSheetDisplay.jsx
│   │   │   └── Metronome.jsx
│   │   ├── App.jsx
│   │   └── main.jsx
│   └── package.json
├── backend/           # Python FastAPI application
│   ├── main.py
│   └── requirements.txt
└── README.md
```

## Technology Stack

### Frontend
- **React** - UI framework
- **TypeScript** - Type-safe JavaScript
- **Material-UI (MUI)** - Component library with extensive icon support
- **Vite** - Build tool and dev server
- **ABC.js** - Music notation rendering
- **VexFlow** - Music notation library (available for future enhancements)

### Backend
- **FastAPI** - Modern Python web framework
- **Ollama** - Local LLM inference
- **httpx** - Async HTTP client
- **ChromaDB** - Vector database for semantic search
- **Sentence Transformers** - Embeddings for semantic search
- **RAG System** - Retrieval Augmented Generation for music knowledge

## Customization

### Changing the AI Model

Edit `backend/main.py` and change the `OLLAMA_MODEL` variable:

```python
OLLAMA_MODEL = "mistral"  # or any other model you have
```

### Adding Music Knowledge

The project uses a **RAG (Retrieval Augmented Generation)** system to feed music knowledge to the AI. This is the best practice for domain-specific knowledge.

**Quick Start:**
1. Add knowledge to JSON files in `backend/music_knowledge/`
2. Manually edit the JSON files or use: `python backend/add_music_knowledge.py`
3. Knowledge is automatically loaded when the backend starts

**Example searches that work:**
- "C major scale"
- "I-V-vi-IV progression"
- "jazz progression"
- "G major scale"
- "A minor scale"

**Best Models for Music:**
- `mistral` (recommended - fast and good quality)
- `llama2` (good baseline)
- `llama3` (if available - best quality)

Change the model in `backend/main.py`: `OLLAMA_MODEL = "mistral"`

### Adjusting the AI Prompt

Modify the prompt in the `search_music` function in `backend/main.py` to change how the AI responds to queries.

## Troubleshooting

### Python Dependencies Build Issues

**Error: Package installation fails**

If you encounter any build errors, try:

```bash
cd backend
source venv/bin/activate

# Upgrade pip and build tools
pip install --upgrade pip setuptools wheel

# Install dependencies
pip install -r requirements.txt
```

**Note:** The project uses **ChromaDB 0.4.22+** which is compatible with Pydantic v2. If you encounter issues, ensure you're using Python 3.12+ and have upgraded pip.

### Ollama Connection Issues

**Error: "404 Not Found" or "No module named 'httpx'"**

1. **Install dependencies:**
   ```bash
   cd backend
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Make sure Ollama is running:**
   ```bash
   ollama serve  # In a separate terminal
   ```

3. **Check if the model is installed:**
   ```bash
   ollama list
   # If mistral is not listed:
   ollama pull mistral
   ```

4. **Test the API:**
   ```bash
   curl http://localhost:11434/api/tags
   ```

5. **Run diagnostic (optional):**
   ```bash
   python backend/check_ollama.py
   ```

### Frontend Not Connecting to Backend

1. Make sure the backend is running on port 8000
2. Check the proxy configuration in `frontend/vite.config.ts`
3. Check browser console for CORS errors

## Future Enhancements

- [ ] Better tablature rendering with VexTab
- [ ] Audio playback of generated music
- [ ] Export functionality (PDF, MIDI)
- [ ] Multiple instrument support
- [ ] Chord diagram visualization
- [ ] Music theory explanations

## License

MIT

