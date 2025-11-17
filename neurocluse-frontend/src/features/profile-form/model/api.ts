import type { UserProfile } from "./types";
import { api } from "@shared/api/axios";

export async function fetchProfile(): Promise<UserProfile> {
  const response = await api.get<UserProfile>("/auth/profile/");
  return response.data;
}

export async function saveProfile(data: Partial<UserProfile>): Promise<UserProfile> {
  console.log("API: Отправка данных на сервер:", data);
  
  const response = await api.put<UserProfile>("/auth/profile/", data);
  
  console.log("API: Ответ от сервера:", response.data);
  return response.data;
}