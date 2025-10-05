# Reasona Backend

AI-powered text simplification and language processing API using OpenAI.

## Quick Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   - Copy `.env.example` to `.env`
   - Add your OpenAI API key to `.env`:
     ```
     OPENAI_API_KEY=your_actual_openai_api_key_here
     ```

3. **Test API Connection**
   ```bash
   python test_openai.py
   ```

4. **Start Server**
   ```bash
   python start_server.py
   ```
   Or manually:
   ```bash
   uvicorn app:app --host 0.0.0.0 --port 8000 --reload
   ```

## API Endpoints

- **Health Check**: `GET /health`
- **Text Simplification**: `POST /simplify`
- **Text Summarization**: `POST /api/summarize`
- **Style Adjustment**: `POST /api/style`
- **Translation**: `POST /translate`
- **Text-to-Speech**: `POST /tts`
- **URL Content Extraction**: `POST /extract-url`
- **File Upload**: `POST /upload`

## API Documentation

Once the server is running, visit:
- Interactive docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Features

- ✅ Text simplification with multiple levels (very-simple, moderate, professional)
- ✅ Multiple output formats (simplified, summary, glossary, keywords)
- ✅ Translation support for multiple languages
- ✅ Text-to-speech conversion
- ✅ PDF and document processing
- ✅ URL content extraction
- ✅ Caching for improved performance
- ✅ Comprehensive error handling
- ✅ Security middleware

## Configuration

Environment variables in `.env`:
- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `DEBUG`: Enable debug mode (default: True)
- `CORS_ORIGINS`: Allowed CORS origins (default: http://localhost:3000)

## Testing

Test individual components:
```bash
python test_openai.py  # Test OpenAI API connection
```

## Migration from Gemini

This backend has been updated to use OpenAI instead of Google's Gemini API for better reliability and performance.