import { ChatMessages } from "@widgets/ChatMessages";
import { ChatInput } from "@widgets/ChatInput/ui";
import { Button } from "@shared/ui/button";
import { observer } from "mobx-react-lite";
import { neuronCardStore } from "@entities/NeuronCard";
import { useEffect, useRef } from "react";
import { ChevronLeft, MessageSquarePlus } from "lucide-react";
import { useParams, useNavigate } from "react-router-dom";

export const Chat = observer(() => {
  const { chatId } = useParams<{ chatId: string }>();
  const navigate = useNavigate();
  const isComponentMounted = useRef(true);
  const pollingRef = useRef<number | null>(null);

  const startPolling = () => {
    if (pollingRef.current) {
      clearTimeout(pollingRef.current);
    }

    const poll = async () => {
      if (!neuronCardStore.loadingResponse) {
        return; 
      }

      try {
        await neuronCardStore.loadChatHistory(chatId!);
        
        const hasCompletedResponse = neuronCardStore.chatMessages.some(
          msg => msg.type === "assistant" && !msg.isLoading && msg.content && msg.content !== "Думаю..."
        );

        const hasError = neuronCardStore.chatMessages.some(
          msg => msg.type === "assistant" && !msg.isLoading && 
                 (msg.content.includes("Ошибка") || msg.content.includes("ошибка") || msg.content.includes("Error"))
        );

        if (hasCompletedResponse || hasError) {
          console.log("Генерация завершена или ошибка, сбрасываем loadingResponse");
          neuronCardStore.loadingResponse = false;
          return;
        }

        pollingRef.current = window.setTimeout(poll, 2000);
      } catch (error) {
        console.error("Ошибка polling:", error);
        neuronCardStore.loadingResponse = false;
      }
    };

    pollingRef.current = window.setTimeout(poll, 2000);
  };

  useEffect(() => {
    neuronCardStore.setChatComponentMounted(true);
    
    if (!neuronCardStore.selectedModel) {
      window.location.href = "/";
      return;
    }

    if (chatId && chatId !== neuronCardStore.currentChatId) {
      neuronCardStore.setCurrentChatId(chatId);
      neuronCardStore.loadChatHistory(chatId);
    }

    if (neuronCardStore.loadingResponse) {
      startPolling();
    }

    return () => {
      neuronCardStore.setChatComponentMounted(false);
      if (pollingRef.current) {
        clearTimeout(pollingRef.current);
      }
    };
  }, [chatId]);

  useEffect(() => {
    if (neuronCardStore.loadingResponse) {
      console.log("Началась генерация, запускаем polling");
      startPolling();
    }
  }, [neuronCardStore.loadingResponse]);

  const handleNewChat = async () => {
    if (neuronCardStore.loadingResponse && !neuronCardStore.error) {
      return;
    }
    
    neuronCardStore.clearMessages();
    neuronCardStore.closeChat(true); 
    const newChatId = await neuronCardStore.createNewChat();
    if (newChatId) {
      navigate(`/chat/${newChatId}`);
    } else {
      console.error("Не удалось создать новый чат");
    }
  };

  const handleBackToHome = () => {
    if (neuronCardStore.loadingResponse && !neuronCardStore.error) {
      return;
    }
    navigate("/");
  };

  const canNavigate = !neuronCardStore.loadingResponse || neuronCardStore.error;

  if (!neuronCardStore.selectedModel) {
    return (
      <div className="h-screen mt-4 sm:pt-26 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p>Загрузка...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="h-screen mt-4 sm:pt-26 flex flex-col items-center w-full">
      <div className="max-w-[1440px] w-full">
        <div className="flex md:border-b-0 border-b md:flex-row flex-col-reverse md:items-normal items-center">
          <div className="flex gap-2">
            <Button 
              variant={"ghost"} 
              className="flex items-center gap-1"
              onClick={handleBackToHome}
              disabled={!canNavigate}
            >
              <ChevronLeft />
              Вернуться назад
            </Button>
            <Button
              variant={"ghost"}
              className="flex items-center gap-1"
              onClick={handleNewChat}
              disabled={!canNavigate}
            >
              <MessageSquarePlus />
              Новый чат
            </Button>
          </div>
          <span className="md:absolute md:left-1/3 text-xl md:text-[40px] font-bold">
            {neuronCardStore.selectedModel.name}
          </span>
        </div>
      </div>
      <div className="flex-1 max-w-[800px] px-12 w-full overflow-y-auto">
        <ChatMessages />
      </div>

      <div className="px-4 w-full flex justify-center py-3">
        <ChatInput />
      </div>
    </div>
  );
});