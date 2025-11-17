import { observer } from "mobx-react-lite";
import { useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { NeuronCard } from "@entities/NeuronCard";
import { neuronCardStore } from "@entities/NeuronCard/model/store";
import type { AIModel } from "@entities/NeuronCard/model/types";

export const NeuronList = observer(() => {
  const navigate = useNavigate();
  const isSelecting = useRef(false);

  useEffect(() => {
    neuronCardStore.fetchModels();
    neuronCardStore.setNavigate(navigate);
  }, [navigate]);

  const handleModelSelect = async (model: AIModel) => {
    // Защита от множественных кликов
    if (isSelecting.current) {
      console.log('Model selection in progress, skipping...');
      return;
    }

    try {
      isSelecting.current = true;
      console.log('Selecting model:', model.name);
      
      // Принудительно сбрасываем loading состояние
      if (neuronCardStore.cancelAllPolling) {
        neuronCardStore.cancelAllPolling();
      }
      
      // Добавляем задержку чтобы MobX успел обновиться
      await new Promise(resolve => setTimeout(resolve, 100));
      
      await neuronCardStore.selectModel(model);
    } catch (error) {
      console.error('Error selecting model:', error);
    } finally {
      // Разблокируем через небольшую задержку
      setTimeout(() => {
        isSelecting.current = false;
      }, 500);
    }
  };

  // ДЕБАГ - посмотрим что происходит
  console.log('NeuronList render:', {
    loading: neuronCardStore.loading,
    loadingModels: neuronCardStore.loadingModels,
    modelsCount: neuronCardStore.models.length,
    chatMessagesCount: neuronCardStore.chatMessages.length
  });

  if (neuronCardStore.loadingModels) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-lg">Загрузка моделей...</div>
      </div>
    );
  }

  if (neuronCardStore.error) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-lg text-red-500">Ошибка: {neuronCardStore.error}</div>
      </div>
    );
  }

  if (neuronCardStore.models.length === 0) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-lg">Модели не найдены</div>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-2 2xl:grid-cols-4 gap-6">
      {neuronCardStore.activeModels.map((model) => (
        <NeuronCard 
          key={model.id} 
          model={model} 
          onSelect={handleModelSelect}
        />
      ))}
    </div>
  );
});