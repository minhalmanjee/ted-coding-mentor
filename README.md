# Ted - AI Coding Mentor

A full-stack AI coding mentor application that provides real-time verbal hints as you code. Ted is a friendly senior developer who sits next to you and gives helpful, one-sentence hints without giving away the answer.

## Features

- **Real-time Code Analysis**: Debounced requests (3 seconds) analyze your code as you type
- **Streaming AI Responses**: Get hints streamed in real-time from OpenRouter (accessing multiple AI models)
- **Voice Synthesis**: Ted's hints are automatically read aloud using the browser's Web Speech API
- **Monaco Editor**: Full-featured code editor with dark theme
- **Split-Screen Layout**: Code editor on the left, Ted's hints on the right

## Tech Stack

- **Backend**: FastAPI (Python) with OpenRouter API streaming
- **Frontend**: React + Vite + Monaco Editor
- **AI**: OpenRouter (using Google Gemini Pro by default)

## Setup Instructions

### Prerequisites

- Python 3.8+ installed
- Node.js 18+ and npm installed
- OpenRouter API key

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Create a `.env` file (copy from `.env.example`):
   ```bash
   copy .env.example .env  # Windows
   # or
   cp .env.example .env    # macOS/Linux
   ```

6. Edit `.env` and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

7. Run the backend server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```

The backend will be running at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

The frontend will be running at `http://localhost:5173`

## Usage

1. Make sure both backend and frontend servers are running
2. Open `http://localhost:5173` in your browser
3. Start typing code in the Monaco Editor on the left
4. After 3 seconds of inactivity, Ted will analyze your code and provide a hint
5. The hint will appear in the sidebar on the right and be read aloud automatically

## Project Structure

```
tutor/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── requirements.txt        # Python dependencies
│   └── .env.example           # Environment variables template
├── frontend/
│   ├── package.json           # Node dependencies
│   ├── vite.config.js         # Vite configuration
│   ├── index.html             # HTML entry point
│   └── src/
│       ├── main.jsx           # React entry point
│       ├── App.jsx            # Main app component
│       ├── App.css            # App styles
│       ├── index.css          # Global styles
│       ├── components/
│       │   ├── CodeEditor.jsx # Monaco Editor wrapper
│       │   └── TedSidebar.jsx # Hint display sidebar
│       ├── hooks/
│       │   └── useDebounce.js # Debounce hook
│       └── services/
│           └── api.js         # Backend API client
├── README.md                  # This file
└── .gitignore                # Git ignore rules
```

## API Endpoints

### POST `/hint`

Get a streaming hint from Ted based on your code.

**Request Body:**
```json
{
  "code": "your code here"
}
```

**Response:**
Server-Sent Events (SSE) stream with hint chunks.

### GET `/health`

Health check endpoint.

**Response:**
```json
{
  "status": "ok"
}
```

## Notes

- The debounce delay is set to 3 seconds - you can adjust this in `frontend/src/App.jsx`
- Voice synthesis uses the browser's built-in Web Speech API
- CORS is configured to allow requests from `http://localhost:5173`
- Make sure your OpenRouter API key is valid and has sufficient credits

## Troubleshooting

- **Backend won't start**: Make sure port 8000 is not in use and your `.env` file has a valid `OPENROUTER_API_KEY`
- **Frontend won't connect**: Ensure the backend is running on `http://localhost:8000`
- **No voice**: Check that your browser supports Web Speech API (most modern browsers do)
- **CORS errors**: Verify the backend CORS configuration allows `http://localhost:5173`
