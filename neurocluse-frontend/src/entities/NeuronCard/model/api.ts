import { api } from "@shared/api/axios";
import type { AIModelResponse } from "./types";

export async function fetchAIModels(): Promise<AIModelResponse> {
  const response = await api.get<AIModelResponse>("/ai-models/");
  return response.data;
}

export async function sendMessageToChat(chatId: string, message: string): Promise<{ 
  message: string; 
  chat_id: string; 
  user_message_id: number; 
  assistant_message_id: number;
}> {
  const response = await api.post(`/chats/${chatId}/send/`, {
    content: message
  });
  return response.data;
}

export async function sendMessage(modelId: string, message: string): Promise<{ response: string }> {
  const response = await api.post("/chats/send/", {
    model_id: modelId,
    message: message
  });
  return response.data;
}

export const getOrCreateChat = async (data: { 
  ai_model_id: number;
  title?: string;
}): Promise<any> => {
  const response = await api.post('/chats/get-or-create/', data);
  return response.data;
};

export const createNewChat = async (data: {
  ai_model_id: number;
  title?: string;
}): Promise<any> => {
  const response = await api.post('chats/create-chat/', data);
  return response.data;
};

export async function getUserChatsByModel(aiModelId: number): Promise<any[]> {
  const response = await api.get(`/chats/by-model/?ai_model_id=${aiModelId}`);
  return response.data;
}