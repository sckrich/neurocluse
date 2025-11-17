import { config } from "./config";

export const API_BASE_URL = `${config.backendUrl}/api/v1`;

export const ROUTES = {
  HOME: "/",
  CHAT: "/chat",
  PROFILE: "/profile",
  SIGN_IN: "/sign-in",
  SIGN_UP: "/sign-up",
  NOT_FOUND: "/404",
  SERVER_ERROR: "/500",
} as const;

export const API_ENDPOINTS = {
  AUTH: {
    SIGN_IN: "/auth/sign-in/",
    SIGN_UP: "/auth/sign-up/",
    SIGN_OUT: "/auth/sign-out/",
    REFRESH: "/auth/refresh/",
  },
  AI_MODELS: "/ai-models/",
  CHATS: "/chats/",
  FILES: "/files/",
  USERS: "/users/",
} as const;
