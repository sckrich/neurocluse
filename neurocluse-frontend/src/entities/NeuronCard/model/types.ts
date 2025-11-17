export interface AIModel {
  id: number;
  name: string;
  model_id: string;
  model_type: 'text' | 'multimodal' | 'image_generation';
  description: string;
  supports_images: boolean;
  is_active: boolean;
  is_free: boolean;
  max_tokens: number;
  created_at: string;
  updated_at: string;
}

export interface AIModelResponse {
  count: number;
  next: string | null;
  previous: string | null;
  results: AIModel[];
}

export interface ChatMessage {
  id: string;
  content: string;
  type: 'user' | 'assistant';
  timestamp: Date;
  isLoading?: boolean;
  isTemporary: boolean;
}
