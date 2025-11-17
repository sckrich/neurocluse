OPENROUTER_API_KEY = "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"
TELEGRAM_TOKEN = "8004427068:AAGhTekuDAcBnOpoORMy2k0Af3xB0naXwGA"
KANDINSKY_API_KEY = "5398E1F8D152320CD4A2CAD5F7E766C9"
KANDINSKY_SECRET_KEY = "46D87BB049F1CD33BC99F2093EBF1BDC"
KANDINSKY_API_URL = "https://api-key.fusionbrain.ai/"

MODELS = {
    "openai/gpt-3.5-turbo": ("OpenAI: GPT-3.5 Turbo", "text", True),
    "mistralai/mistral-7b-instruct:free": ("Mistral 7B Instruct", "text", False),
    "deepseek/deepseek-r1-0528:free": ("DeepSeek R1", "text", False),
    "openai/gpt-4.1": ("OpenAI: GPT-4.1", "multimodal", True),
    "google/gemini-2.5-flash-lite-preview-06-17": ("Google: Gemini 2.5 Flash Lite Preview 06-17", "multimodal", True),
    "fusionbrain/kandinsky-3": ("Kandinsky 3.0 (Image Gen)", "image_generation", False),
}

MAX_DOCUMENT_SIZE = 20 * 1024 * 1024
MAX_TEXT_LENGTH = 100000
MIN_TEXT_LENGTH = 20
MAX_RETRIES = 3
DEFAULT_MODEL = "openai/gpt-3.5-turbo"