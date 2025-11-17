// features/load-history/api/historyApi.ts
import { api } from "@shared/api/axios";

export interface ChatHistoryItem {
  id: number;
  title: string;
  ai_model_name: string;
  ai_model_type: string;
  last_message: string;
  last_message_time: string;
  messages_count: number;
  preview_image: string | null;
  created_at: string;
  updated_at: string;
}

export interface ChatHistoryResponse {
  chats: ChatHistoryItem[];
  total_count: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface HistoryItemData {
  id: string;
  title: string;
  type: "изображение" | "текст";
  lastText: string;
}

// Функция для преобразования ChatHistoryItem в HistoryItemData
export const transformToHistoryItemData = (chatItem: ChatHistoryItem): HistoryItemData => {
  const mapAIModelTypeToHistoryType = (aiType: string): "изображение" | "текст" => {
    return aiType === "multimodal" ? "изображение" : "текст";
  };

  return {
    id: chatItem.id.toString(),
    title: chatItem.title,
    type: mapAIModelTypeToHistoryType(chatItem.ai_model_type),
    lastText: chatItem.last_message
  };
};

// Функция для получения истории чатов
export const fetchChatHistory = async (): Promise<HistoryItemData[]> => {
  const response = await api.get<ChatHistoryResponse>('/chats/history/');
  return response.data.chats.map(transformToHistoryItemData);
};

// Функция для удаления чата
export const deleteChat = async (chatId: string): Promise<void> => {
  await api.delete(`/chats/${chatId}/`);
};