import { useState, useEffect, useRef } from 'react';
import { fetchChatHistory, deleteChat } from './historyApi';
import type { HistoryItemData } from './historyApi';

const CACHE_DURATION = 30000; // 30 секунд

// Ключ для кеша с привязкой к пользователю
const getCacheKey = () => {
  const userId = localStorage.getItem('userId') || 'anonymous';
  return `chat_history_cache_${userId}`;
};

interface CacheData {
  data: HistoryItemData[];
  timestamp: number;
  userId: string;
}

export const useChatHistory = () => {
  const [history, setHistory] = useState<HistoryItemData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const isMounted = useRef(true);

  // Функция для получения кеша
  const getCachedHistory = (): CacheData | null => {
    try {
      const cacheKey = getCacheKey();
      const cached = localStorage.getItem(cacheKey);
      if (!cached) return null;
      
      const cacheData: CacheData = JSON.parse(cached);
      
      // Проверяем актуальность кеша
      if (Date.now() - cacheData.timestamp > CACHE_DURATION) {
        localStorage.removeItem(cacheKey);
        return null;
      }
      
      return cacheData;
    } catch {
      return null;
    }
  };

  // Функция для сохранения в кеш
  const setCachedHistory = (data: HistoryItemData[]) => {
    try {
      const cacheKey = getCacheKey();
      const userId = localStorage.getItem('userId') || 'anonymous';
      const cacheData: CacheData = {
        data,
        timestamp: Date.now(),
        userId
      };
      localStorage.setItem(cacheKey, JSON.stringify(cacheData));
    } catch (error) {
      console.warn('Failed to cache history:', error);
    }
  };

  const loadHistory = async (forceRefresh = false) => {
    try {
      // Если не принудительное обновление - проверяем кеш
      if (!forceRefresh) {
        const cached = getCachedHistory();
        if (cached) {
          if (isMounted.current) {
            setHistory(cached.data);
            setLoading(false);
          }
          return;
        }
      }

      if (isMounted.current) {
        setLoading(true);
        setError(null);
      }

      const data = await fetchChatHistory();
      
      // Сохраняем в кеш
      setCachedHistory(data);

      if (isMounted.current) {
        setHistory(data);
        setLoading(false);
      }
    } catch (err) {
      if (isMounted.current) {
        const errorMessage = err instanceof Error ? err.message : 'Не удалось загрузить историю чатов';
        setError(errorMessage);
        setLoading(false);
      }
      console.error('Error fetching chat history:', err);
    }
  };

  // Функция для удаления чата
  const removeChat = async (chatId: string): Promise<boolean> => {
    try {
      await deleteChat(chatId);
      
      // Обновляем локальное состояние
      if (isMounted.current) {
        setHistory(prev => prev.filter(item => item.id !== chatId));
      }
      
      // Обновляем кеш
      const cached = getCachedHistory();
      if (cached) {
        setCachedHistory(cached.data.filter(item => item.id !== chatId));
      }
      
      return true;
    } catch (err) {
      if (isMounted.current) {
        const errorMessage = err instanceof Error ? err.message : 'Не удалось удалить чат';
        setError(errorMessage);
      }
      console.error('Error deleting chat:', err);
      return false;
    }
  };

  // Функция для очистки кеша
  const clearCache = () => {
    const cacheKey = getCacheKey();
    localStorage.removeItem(cacheKey);
  };

  // Функция для принудительного обновления без кеша
  const forceRefresh = async () => {
    clearCache();
    await loadHistory(true);
  };

  useEffect(() => {
    isMounted.current = true;
    
    // Проверяем кеш при монтировании
    const cached = getCachedHistory();
    if (cached) {
      setHistory(cached.data);
      setLoading(false);
    } else {
      loadHistory();
    }

    return () => {
      isMounted.current = false;
    };
  }, []);

  return {
    history,
    loading,
    error,
    refetch: () => loadHistory(true),
    deleteChat: removeChat,
    clearCache,
    forceRefresh // Новая функция для полного обновления
  };
};