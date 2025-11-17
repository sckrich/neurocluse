import { HistorySidebar } from "@widgets/HistorySideBar";
import { NeuronList } from "@widgets/WidgetList/ui";
import { useChatHistory } from "@features/load-history/api/useLoadHistory";
import { useNavigate } from "react-router-dom";
import { ROUTE_CONSTANTS } from "@shared/config/routes";
import { useEffect } from 'react'
import { neuronCardStore } from "@entities/NeuronCard";

export const Home = () => {
  const { history, loading, error, deleteChat } = useChatHistory();
  const navigate = useNavigate();

  useEffect(() => {
    neuronCardStore.setHomePageState(true);
    return () => {
      neuronCardStore.setHomePageState(false);
    };
  }, []);

  const handleNavigateToChat = (chatId: string) => {
    if (neuronCardStore.loadingResponse) {
      console.log('Навигация заблокирована - идет генерация ответа');
      return;
    }

    console.log('Navigating to chat:', chatId);
    neuronCardStore.setHomePageState(false);
    
    setTimeout(() => {
      navigate(`${ROUTE_CONSTANTS.CHAT}/${chatId}`);
    }, 100);
  };

  const handleDeleteChat = async (chatId: string) => {
    if (neuronCardStore.loadingResponse) {
      console.log('Удаление заблокировано - идет генерация ответа');
      return;
    }

    const success = await deleteChat(chatId);
    if (success) {
      console.log('Чат успешно удален');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-lg">Загрузка истории...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-lg text-red-500">Ошибка загрузки истории: {error}</div>
      </div>
    );
  }

  return (
    <div className="flex flex-col sm:flex-row items-center sm:items-baseline h-full mt-4 sm:mt-26 max-w-[1440px] w-full overflow-hidden">
      <aside className="shrink-0 overflow-y-auto w-full sm:w-auto">
        <HistorySidebar 
          items={history} 
          onDeleteItem={handleDeleteChat}
          onNavigateToChat={handleNavigateToChat}
        />
      </aside>
      <main className="flex-1 p-4 overflow-y-auto w-full sm:w-auto">
        <div className="flex justify-between items-center mb-4">
          <h2>Все нейронки</h2>
        </div>
        <NeuronList />
      </main>
    </div>
  );
};