// API configuration
export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const API_ENDPOINTS = {
  SIMPLIFY: `${API_BASE_URL}/simplify`,
  SUMMARIZE: `${API_BASE_URL}/summarize`,
  STYLE: `${API_BASE_URL}/style`,
  TRANSLATE: `${API_BASE_URL}/translate`,
  TTS: `${API_BASE_URL}/tts`,
  EXTRACT_URL: `${API_BASE_URL}/extract`
};

export const DEFAULT_HEADERS = {
  'Content-Type': 'application/json',
};
