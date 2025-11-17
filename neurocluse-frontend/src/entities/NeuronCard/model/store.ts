import { makeAutoObservable, runInAction } from "mobx";
import { fetchAIModels, getOrCreateChat, sendMessageToChat, createNewChat } from "./api";
import type { AIModel } from "./types";
import { api } from "@shared/api/axios";
import { config } from "@shared/config/config";

export interface ChatMessage {
  id: string;
  content: string;
  type: "user" | "assistant";
  timestamp: Date;
  isLoading?: boolean;
  imageUrl?: string;
  isTemporary?: boolean; 
}

class NeuronCardStore {
  models: AIModel[] = [];
  loading = false;
  loadingResponse = false;
  error: string | null = null;
  selectedModel: AIModel | null = null;
  currentChatId: string | null = null;
  chatMessages: ChatMessage[] = [];
  isChatOpen = false;
  loadingModels = false;
  navigate: ((path: string) => void) | null = null;
  private pollingIntervals = new Set<number>();
  private globalPollingInterval: number | null = null;
  private localPollingInterval: number | null = null;
  private currentPollingInterval: number | null = null;
  private activeChatsWithPendingResponses = new Set<string>();
  isOnHomePage = false;
  isSelectingModel = false;
  isChatComponentMounted: boolean | undefined;

  setHomePageState(isOnHome: boolean) {
    this.isOnHomePage = isOnHome;
  }
  
  constructor() {
    makeAutoObservable(this);
    this.loadFromStorage();
  }

  async loadModels() {
    this.loadingModels = true;
    this.error = null;
    try {
      const response = await fetchAIModels();
      runInAction(() => {
        this.models = response.results;
        this.loadingModels = false;
        this.loading = false; 
      });
    } catch (e: any) {
      runInAction(() => {
        this.error = e.message || "Ошибка загрузки моделей";
        this.loadingModels = false;
        this.loading = false;
      });
    }
  }

  clearUserData() {
    runInAction(() => {
      this.selectedModel = null;
      this.currentChatId = null;
      this.chatMessages = [];
      this.isChatOpen = false;
    });
    
    localStorage.removeItem("selectedModel");
    localStorage.removeItem("currentChatId");
    localStorage.removeItem("chatMessages");
  } 

  forceResetLoading() {
    runInAction(() => {
      this.loading = false;
      this.loadingModels = false;
    });
  }

  setNavigate(navigate: any) {
    this.navigate = navigate;
  }

  private startPolling(chatId: string) {
    this.stopPolling();

    console.log("🚀 Start polling for chat:", chatId);
    let attempts = 0;
    const maxAttempts = 60; // 2 минуты - максимум

    this.currentPollingInterval = setInterval(async () => {
      attempts++;
      console.log(`🔍 Polling attempt ${attempts} for chat ${chatId}`);

      try {
        console.log("🔍 Polling check...");
        const response = await api.get(`/chats/${chatId}/messages/`);
        const messages = response.data.results || response.data;

        // Проверка, есть ли ответ от ИИ
        const assistantMessages = messages.some((msg: any) => 
          msg.message_type === 'assistant' &&
          msg.content &&
          msg.content.trim().length > 0
        );

        const lastAssistantMessage = assistantMessages[assistantMessages.length - 1];

        if (lastAssistantMessage) {
          console.log("✅ Assistant response found:", lastAssistantMessage.content.substring(0, 50));

          // Обновление всех сообщений в UI
          await this.loadChatHistory(chatId);
          this.stopPolling();

          return;
        }

        // Если превышено кол-во попыток
        if (attempts >= maxAttempts) {
          console.error("❌ Polling timeout");
          this.updateThinkingMessage("Таймаут ожидания ответа");
          this.stopPolling();
        }

      } catch (error) {
        console.error('❌ Polling error:', error);
        this.updateThinkingMessage("Ошибка получения ответа");
        this.stopPolling();
      }
    }, 2000) as unknown as number;
  }

  private stopPolling() {
    if (this.currentPollingInterval) {
      console.log("🛑 Stopping polling");
      clearInterval(this.currentPollingInterval);
      this.currentPollingInterval = null;
    }
  }

  private async pollChatForUpdates(chatId: string, updateUI = false) {
    try {
      const response = await api.get(`/chats/${chatId}/messages/`);
      const messages = response.data.results || response.data;

      const uiMessages = messages.map((msg: any) => {
        let content = msg.content;
        if (msg.message_type === "user" && (content.includes('Контекст из файла') || content.includes('Проанализируй этот текст из файла'))) {
          const lines = content.split('\n');
          const userText = lines[0];
          if (userText && !userText.includes('Контекст из файла') && !userText.includes('Проанализируй этот текст')) {
            content = `${userText}`;
          } else {
            content = '📎 Файл';
          }
        }

        let imageUrl = undefined;
        if (msg.image) {
          const backendUrl = config.backendUrl;
          const imagePath = msg.image.startsWith('/') ? msg.image.slice(1) : msg.image;
          imageUrl = `${backendUrl}/${imagePath}`;
        }

        return {
          id: msg.id.toString(),
          content: content,
          type: msg.message_type === "user" ? "user" : msg.message_type === "system" ? "system" : "assistant",
          timestamp: new Date(msg.created_at),
          isLoading: false,
          imageUrl: imageUrl,
          processing_time: msg.processing_time,
          tokens_used: msg.tokens_used
        };
      });

      const hasAssistantResponse = uiMessages.some((msg: { type: string; content: string | any[]; }) => 
        msg.type === 'assistant' && msg.content && msg.content.length > 0
      );

      if (hasAssistantResponse) {
        this.stopLocalPolling();
        this.activeChatsWithPendingResponses.delete(chatId);

        if (updateUI || this.currentChatId === chatId) {
          runInAction(() => {
            this.chatMessages = uiMessages;
          });
        }
      }
    } catch (error) {
      console.error(`Ошибка polling для чата ${chatId}:`, error);
    }
  }

  private loadFromStorage() {
    try {
      const savedModel = localStorage.getItem("selectedModel");
      if (savedModel) {
        this.selectedModel = JSON.parse(savedModel);
        this.isChatOpen = true;
      }

      const savedChatId = localStorage.getItem("currentChatId");
      if (savedChatId) {
        this.currentChatId = savedChatId;
      }

      const savedMessages = localStorage.getItem("chatMessages");
      if (savedMessages) {
        this.chatMessages = JSON.parse(savedMessages).map((msg: any) => ({
          ...msg,
          timestamp: new Date(msg.timestamp),
        }));
      }
    } catch (error) {
      console.error("Ошибка загрузки из localStorage:", error);
    }
  }

  private saveToStorage() {
    try {
      if (this.selectedModel) {
        localStorage.setItem(
          "selectedModel",
          JSON.stringify(this.selectedModel)
        );
      } else {
        localStorage.removeItem("selectedModel");
      }

      if (this.currentChatId) {
        localStorage.setItem("currentChatId", this.currentChatId);
      } else {
        localStorage.removeItem("currentChatId");
      }

      if (this.chatMessages.length > 0) {
        localStorage.setItem("chatMessages", JSON.stringify(this.chatMessages));
      } else {
        localStorage.removeItem("chatMessages");
      }
    } catch (error) {
      console.error("Ошибка сохранения в localStorage:", error);
    }
  }

  async fetchModels() {
    this.loading = true;
    this.error = null;
    try {
      const response = await fetchAIModels();
      runInAction(() => {
        this.models = response.results;
        this.loading = false;
      });
    } catch (e: any) {
      runInAction(() => {
        this.error = e.message || "Ошибка загрузки моделей";
        this.loading = false;
      });
    }
  }

  resetGenerationState() {
    runInAction(() => {
      this.loadingResponse = false;
    });
  }
  
  cancelPollingOnly() {
      this.pollingIntervals.forEach(interval => clearInterval(interval));
      this.pollingIntervals.clear();
  }

  async selectModel(model: AIModel) {
    if (this.isSelectingModel) {
      console.log('Model selection already in progress');
      return;
    }

    try {
      this.isSelectingModel = true;
      
      this.forceResetLoading();
      if (this.cancelAllPolling) {
        this.cancelAllPolling();
      }
      
      console.log("Поиск существующих чатов с моделью:", model.name);

      const historyResponse = await this.fetchChatsHistory({
        ai_model_id: model.id,
      });

      let chatId: string;

      if (historyResponse.chats.length > 0) {
        const sortedChats = historyResponse.chats.sort(
          (a: any, b: any) =>
            new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
        );

        const lastChat = sortedChats[0];
        chatId = lastChat.id.toString();
        await this.loadChatHistory(chatId);
      } else {
        console.log("Создание нового чата...");
        const chatResponse = await getOrCreateChat({
          ai_model_id: model.id,
          title: `Чат с ${model.name}`,
        });
        chatId = chatResponse.id.toString();
        console.log("Создан новый чат:", chatId);
      }

      runInAction(() => {
        this.selectedModel = model;
        this.currentChatId = chatId;
        this.isChatOpen = true;
      });

      this.saveToStorage();

      if (this.navigate) {
        this.navigate(`/chat/${chatId}`);
      }
    } catch (error: any) {
      console.error("Ошибка выбора модели:", error);
      runInAction(() => {
        this.error = error.message || "Ошибка при выборе модели";
      });
    } finally {
      this.isSelectingModel = false;
    }
  }

  async createNewChat(): Promise<string | null> {
    if (!this.selectedModel) {
      console.warn("createNewChat: модель не выбрана");
      return null;
    }

    try {
      console.log("Создание нового чата для модели:", this.selectedModel.name);

      const response = await createNewChat({
        ai_model_id: this.selectedModel.id,
        title: `Новый чат с ${this.selectedModel.name}`,
      });

      const newChatId = response.id.toString();

      runInAction(() => {
        this.currentChatId = newChatId;
        this.chatMessages = [];
        this.isChatOpen = true;
      });

      this.saveToStorage();

      console.log("Новый чат создан:", newChatId);
      return newChatId;
    } catch (error: any) {
      console.error("Ошибка создания нового чата:", error);
      return null;
    }
  }

  async fetchChatsHistory(filters: any = {}) {
    try {
      console.log("Загрузка истории чатов с фильтрами:", filters);

      this.setHomePageState(true);

      const response = await api.get("/chats/history/", { params: filters });
      console.log(
        "История чатов загружена:",
        response.data.chats.length,
        "чатов"
      );

      return response.data;
    } catch (error: any) {
      console.error("Ошибка загрузки истории чатов:", error);
      throw error;
    } finally {
      this.setHomePageState(false);
    }
  }

  cancelAllPolling() {
    this.pollingIntervals.forEach(interval => clearInterval(interval));
    this.pollingIntervals.clear();
    console.log("Все polling остановлены");
  }

  async loadChatHistory(chatId: string) {
    try {
      this.stopLocalPolling();
      console.log("loadChatHistory called, loadingModels:", this.loadingModels);
      console.log("Загрузка истории чата:", chatId);

      const response = await api.get(`/chats/${chatId}/messages/`);
      const messages = response.data.results || response.data;
      
      const uiMessages = messages.map((msg: any) => {
        let imageUrl = undefined;
        if (msg.image) {
          imageUrl = this.getImageUrl(msg.image);
        }

        return {
          id: msg.id.toString(),
          content: this.processMessageContent(msg),
          type: msg.message_type === "user" ? "user" :
                msg.message_type === "system" ? "system" : "assistant",
          timestamp: new Date(msg.created_at),
          isLoading: false,
          imageUrl: imageUrl,
          processing_time: msg.processing_time,
          tokens_user: msg.tokens_used
        };
      });

      runInAction(() => {
        this.chatMessages = uiMessages;
        this.loadingResponse = false;
      });

      const lastMessage = uiMessages[uiMessages.length - 1];
      if (lastMessage &&
          lastMessage.type === "user" &&
          this.currentChatId === chatId &&
          !this.isOnHomePage) {
            console.log("Обнаружено незавершённое сообщение в активном чате, запуск polling");
            const hasAssistantResponse = uiMessages.some((msg: { type: string; content: string | any[]; }) =>
              msg.type === "assistant" &&
              msg.content &&
              msg.content.length > 0
            );

            if (!hasAssistantResponse) {
              this.activeChatsWithPendingResponses.delete(chatId);
              this.startLocalPolling(chatId);
            }
          }

      this.saveToStorage();

      console.log("Загружено сообщений:", uiMessages.length);
    } catch (error: any) {
      console.error("Ошибка загрузки истории чата:", error);
    }
  }

  private startLocalPolling(chatId: string) {
    this.stopLocalPolling();

    this.localPollingInterval = setInterval(async () => {
      await this.pollChatForUpdates(chatId, true);
    }, 2000) as unknown as number;
  }

  private stopLocalPolling() {
    if (this.localPollingInterval) {
      clearInterval(this.localPollingInterval);
      this.localPollingInterval = null;
    }
  }

  async switchToChat(chatId: string) {
    this.resetGenerationState();
    
    runInAction(() => {
      this.currentChatId = chatId;
      this.chatMessages = [];
    });
    
    await this.loadChatHistory(chatId);
  }

  cleanup() {
    this.stopPolling();
    this.stopLocalPolling();
    if (this.globalPollingInterval) {
      clearInterval(this.globalPollingInterval);
      this.globalPollingInterval = null;
    }
    this.cancelPollingOnly();
  }

  setCurrentChatId(chatId: string) {
    this.currentChatId = chatId;
    this.saveToStorage();
  }

  addMessage(content: string, type: "user" | "assistant", isLoading = false, temporaryId?: string) {
    const message: ChatMessage = {
      id: temporaryId || Date.now().toString(),
      content,
      type,
      timestamp: new Date(),
      isLoading,
      isTemporary: !!temporaryId
    };
    this.chatMessages.push(message);
    console.log(
      `Добавлено сообщение: ${type} - "${content}" (загрузка: ${isLoading})`
    );
    console.log("Всего сообщений:", this.chatMessages.length);
    this.saveToStorage();
  }

  clearMessages() {
    runInAction(() => {
      this.chatMessages = [];
    });
    this.saveToStorage();
  }

  private processMessageContent(msg: any): string {
    let content = msg.content || '';

    // Обработка файлов
    if (msg.message_type === "user" && (content.includes('Контекст из файла') || content.includes('Проанализируй этот текст из файла'))) {
      const lines = content.split('\n');
      const userText = lines[0];
      if (userText && !userText.includes('Контекст из файла') && !userText.includes('Проанализируй этот текст')) {
        content = `${userText}`;
      } else {
        content = '📎 Файл';
      }
    }

    return content;
  }

  private getImageUrl(imagePath: string): string {
    const backendUrl = config.backendUrl;
    console.log("🖼️ Building image URL:", {
      backendUrl,
      originalPath: imagePath,
      processedPath: imagePath.startsWith('/') ? imagePath.slice(1) : imagePath
    });
    
    const path = imagePath.startsWith('/') ? imagePath.slice(1) : imagePath;
    const fullUrl = `${backendUrl}/${path}`;
    
    console.log("🖼️ Final image URL:", fullUrl);
    return fullUrl;
  }

  async sendMessageToAI(content: string, file: File | null = null) {
    if (!this.selectedModel || !this.currentChatId) return;

    try {
      runInAction(() => {
        this.loadingResponse = true;
      });
      console.log("Отправка сообщения к AI в чат:", this.currentChatId);

      let finalContent = content;

      if (file) {
        console.log("Обработка файла:", file.name);

        const formData = new FormData();
        formData.append('file', file);

        try {
          // Загрузка файла и получение ID из ответа
          const uploadResponse = await api.post('/file/upload/', formData, {
            headers: {
              'Content-Type': 'multipart/form-data',
            },
          });

          const fileId = uploadResponse.data.id;

          // Ожидание готовности текста
          let attempts = 0;
          let fileText = '';

          // Максимум - 10 попыток
          while (attempts < 10) {
            await new Promise(resolve => setTimeout(resolve, 1000));

            try {
              const textResponse = await api.get(`/files/${fileId}/text/`);
              fileText = textResponse.data.extracted_text;

              if (fileText) {
                console.log("Текст из файла получен");
                break;
              }
            } catch (textError) {
              // Файл ещё не готов, продолжение ожидания
              console.log("Файл ещё обрабатывается...");
            }

            attempts++;
          }

          // Формирование финального контента
          if (fileText) {
            if (content.trim()) {
              finalContent = `${content}\n\nКонтекст из файла "${file.name}":\n${fileText}`;
            } else {
              finalContent = `Проанализируй этот текст из файла "${file.name}":\n${fileText}`;
            }
          } else {
            console.warn("Не удалось получить текст из файла");
          }
          
        } catch (fileError: any) {
          console.error("Ошибка загрузки файла:", fileError);

          if (fileError.response?.status === 401) {
            const token = localStorage.getItem('token');
            console.log("Текущий токен:", token);
            throw new Error("Ошибка авторизации при загрузке файла");
          }

          throw fileError;
        } finally {
          runInAction(() => {
            this.loadingResponse = false;
          });
        }
      }

      runInAction(() => {
        this.chatMessages.push({
          id: `user-${Date.now()}`,
          content: file ? (content.trim() ? `${content} 📎${file.name}` : `📎 ${file.name}`) : content,
          type: "user" as const,
          timestamp: new Date(),
          isLoading: false
        });
      });

      runInAction(() => {
        this.chatMessages.push({
          id: `assistant-loading-${Date.now()}`,
          content: "Обрабатываю запрос...",
          type: "assistant" as const,
          timestamp: new Date(),
          isLoading: true
        });
      });

      this.saveToStorage();
      this.activeChatsWithPendingResponses.add(this.currentChatId);

      const response = await sendMessageToChat(this.currentChatId, finalContent);

      console.log("Отправлено сообщение, ответ:", response);

      this.startPolling(this.currentChatId);

    } catch (error: any) {
      console.error("Ошибка отправки сообщения:", error);

      let errorMessage = "Ошибка отправки сообщения";
      if (error.response?.status === 401) {
        errorMessage = "Ошибка авторизации. Проверьте токен доступа.";
      } else if (error.message) {
        errorMessage = error.message;
      }

      this.updateLastMessage(errorMessage);
    }
  }

  private updateThinkingMessage(content: string) {
    runInAction(() => {
      this.chatMessages.forEach(msg => {
        if (msg.isLoading && msg.type === 'assistant') {
          msg.content = content;
          msg.isLoading = false;
        }
      });

      this.loadingResponse = false;
      this.saveToStorage();
    })
  }

  setChatComponentMounted(mounted: boolean) {
    this.isChatComponentMounted = mounted;
  }

  updateLastMessage(content: string) {
    if (this.chatMessages.length > 0) {
      const lastMessage = this.chatMessages[this.chatMessages.length - 1];
      if (lastMessage.type === "assistant") {
        lastMessage.content = content;
        lastMessage.isLoading = false;
        this.saveToStorage();
      }
    }
  }

  closeChat(keepModel = false) {
    this.stopLocalPolling();

    const lastMessage = this.chatMessages[this.chatMessages.length - 1];
    if (lastMessage && lastMessage.type === "user" && this.currentChatId) {
      const hasAssistantResponse = this.chatMessages.some(msg =>
        msg.type === "assistant" && msg.content && msg.content.length > 0
      );

      if (!hasAssistantResponse) {
        this.activeChatsWithPendingResponses.add(this.currentChatId);
      }
    }

    this.isChatOpen = false;
    if (!keepModel) {
      this.selectedModel = null;
    }
    this.currentChatId = null;
    this.chatMessages = [];
    this.saveToStorage();
  }

  get activeModels() {
    return this.models.filter((model) => model.is_active);
  }

  get textModels() {
    return this.activeModels.filter((model) => model.model_type === "text");
  }

  get multimodalModels() {
    return this.activeModels.filter(
      (model) => model.model_type === "multimodal"
    );
  }

  get imageGenerationModels() {
    return this.activeModels.filter(
      (model) => model.model_type === "image_generation"
    );
  }
}

export const neuronCardStore = new NeuronCardStore();
