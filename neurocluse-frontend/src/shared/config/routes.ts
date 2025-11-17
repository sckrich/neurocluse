// @shared/config/routes.ts
export const ROUTE_CONSTANTS = {
  HOME: '/',
  SIGNIN: '/sign-in',
  SIGNUP: '/sign-up',
  PROFILE: '/profile',
  CHAT: '/chat', // базовый путь для чатов
  NOTFOUND: '/404',
  SERVERERROR: '/500',
} as const;
