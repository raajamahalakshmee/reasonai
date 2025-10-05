# Reasona AI

**Reasona** is an AI-driven language simplifier and explainer that transforms complex documents into clear, easy-to-understand language. Built with modern web technologies and powered by Google's Gemini AI.

## ✨ Features

### 🧠 AI-Powered Text Simplification
- **Multiple Simplification Levels**: "Like I'm 5", "Like I'm 10", "Professional Summary"
- **Tone Options**: Friendly, Formal, Academic
- **Output Formats**: Simplified text, Quick summary, Glossary, Key terms
- **Readability Scoring**: Before/after grade level comparison

### 🌍 Multi-Language Support
- English, Spanish, French, Hindi, Tamil
- Automatic language detection
- Cross-language translation and simplification

### 📱 Multiple Input Methods
- **Direct Text Input**: Paste complex text directly
- **File Upload**: Support for .txt, .pdf, .doc, .docx files
- **URL Extraction**: Extract and simplify content from web articles
- **Example Texts**: Pre-loaded medical, legal, and technical examples

### 🔧 Advanced Features
- **Text-to-Speech**: Audio playback of simplified content
- **Export Options**: Copy to clipboard, download as text file
- **History Tracking**: Recent simplifications
- **Caching**: Intelligent caching for improved performance
- **Dark Mode**: Complete dark theme support
- **Error Handling**: Comprehensive error management and user feedback

## 🏗️ Tech Stack

### Backend
- **Framework**: FastAPI with Python 3.11
- **AI Service**: Google Gemini Pro API
- **Security**: Rate limiting, input validation, security headers
- **Caching**: In-memory caching with TTL
- **File Handling**: Multi-format file upload and processing

### Frontend
- **Framework**: Next.js 15.5.4 with React 19.1.0
- **Styling**: Tailwind CSS with custom design system
- **Icons**: React Icons
- **TypeScript**: Full TypeScript implementation
- **Responsive**: Mobile-first responsive design

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ 
- Python 3.11+
- Google Gemini API key

### Environment Setup
1. Copy the environment template:
```bash
cp env.example .env
```

2. Configure your environment variables:
```bash
# Required
GEMINI_API_KEY=your_gemini_api_key_here

# Optional
NEXT_PUBLIC_API_URL=http://localhost:8000
CORS_ORIGINS=http://localhost:3000
```

### Running the Application

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

**Backend:**
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app:app --reload --port 8000
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📚 API Documentation

### Core Endpoints

#### POST `/api/simplify`
Simplify complex text with AI
```json
{
  "text": "Complex text to simplify",
  "simplificationLevel": "moderate",
  "tone": "friendly",
  "outputFormat": "simplified",
  "language": "en"
}
```

#### POST `/api/upload`
Upload and extract text from files
- Supports: .txt, .pdf, .doc, .docx
- Max size: 10MB

#### POST `/api/extract-url`
Extract content from web URLs

#### POST `/api/tts`
Generate speech from text

### Utility Endpoints
- `GET /health` - Service health check
- `GET /cache/stats` - Cache statistics
- `POST /cache/clear` - Clear cache (admin)

## 🎨 Design System

### Color Palette
- **Primary**: Shamrock (#2BAE66) and Mint (#98FF98)
- **Background**: Linen (#FAF0E6) and Bone (#E3DAC9)
- **Accents**: Tangerine (#F28500) and Carrot (#ED9121)
- **Text**: Shadow (#2F2F2F) and Graphite (#383838)

### Features
- Responsive design with mobile support
- Dark mode with system preference detection
- Accessibility features (ARIA labels, semantic HTML)
- Modern gradient backgrounds and clean typography

## 🔒 Security Features

- **Rate Limiting**: 60 requests per minute per IP
- **Input Validation**: Comprehensive validation for all endpoints
- **Security Headers**: XSS protection, content type options, frame options
- **API Key Authentication**: Optional API key protection
- **Content Sanitization**: Input sanitization for security

## 📈 Performance Optimizations

- **Caching**: Intelligent caching with 1-hour TTL
- **Request Timeouts**: 30-second timeout for AI requests
- **Error Handling**: Graceful error handling and user feedback
- **Offline Detection**: Offline status detection and handling

## 🚀 Deployment

### Docker
```bash
docker build -f deployment/dockerfile -t reasona-backend .
docker run -p 8000:8000 reasona-backend
```

### Render
The project includes `render.yaml` configuration for easy deployment.

### Vercel
Frontend deployment configuration included in `vercel.json`.

## 🧪 Development

### Project Structure
```
Reasona/
├── backend/           # FastAPI backend
│   ├── routes/       # API route handlers
│   ├── services/     # Business logic
│   └── middleware/   # Security and utility middleware
├── frontend/         # Next.js frontend
│   └── app/         # App router pages and components
├── deployment/       # Deployment configurations
└── docs/            # Documentation
```

### Adding New Features
1. Backend: Add routes in `backend/routes/`
2. Frontend: Add components in `frontend/app/`
3. Services: Add business logic in `backend/services/`
4. Update API documentation and tests

## 📖 Documentation

- [Demo Guide](DEMO.md) - How to use the application
- [Pitch Deck](PITCH.md) - Project overview and business case
- [API Docs](http://localhost:8000/docs) - Interactive API documentation

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the demo guide

---

**Reasona AI** - Making complex text simple and accessible for everyone.