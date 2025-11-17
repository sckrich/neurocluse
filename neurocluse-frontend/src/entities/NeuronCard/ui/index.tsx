import { Button } from "@shared/ui/button";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@shared/ui/dialog";
import { useState } from "react";
import type { AIModel } from "../model/types";

interface NeuronCardProps {
  model: AIModel;
  onSelect?: (model: AIModel) => void;
}

export const NeuronCard = ({ model, onSelect }: NeuronCardProps) => {
  const [isOpen, setIsOpen] = useState(false);

  const getModelTypeLabel = (type: string) => {
    switch (type) {
      case 'text': return 'Текстовая';
      case 'multimodal': return 'Мультимодальная';
      case 'image_generation': return 'Генерация изображений';
      default: return type;
    }
  };

  const getModelIcon = (type: string) => {
    switch (type) {
      case 'multimodal': return '🖼️';
      case 'image_generation': return '🎨';
      default: return '💬';
    }
  };

  const handleSelect = () => {
    onSelect?.(model);
  };

  const neuronDescription = [
    { title: "Название", value: model.name },
    { title: "Тип", value: getModelTypeLabel(model.model_type) },
    { title: "Описание", value: model.description },
    { title: "Максимум токенов", value: `${model.max_tokens.toLocaleString()}` },
    { title: "Поддержка изображений", value: model.supports_images ? "Да" : "Нет" },
    { title: "Бесплатная", value: model.is_free ? "Да" : "Нет" },
  ];

  return (
    <div className="dark:bg-[#1E293B] bg-neutral-100 w-full rounded-xl p-4 flex flex-col gap-4">
      <div className="flex gap-4 items-center justify-start">
        <div className="w-10 h-10 bg-gray-700 rounded-md flex items-center justify-center text-white text-lg">
          {getModelIcon(model.model_type)}
        </div>
        <div className="font-bold">{model.name}</div>
      </div>
      <div className="flex flex-col gap-2 w-full">
        <Button className="w-full" onClick={handleSelect}>Выбрать</Button>
        <Button
          className="w-full"
          variant={"ghost"}
          onClick={() => setIsOpen(true)}
        >
          Подробнее
        </Button>
      </div>

      <Dialog open={isOpen} onOpenChange={setIsOpen}>
        <DialogContent className="sm:max-w-[600px]">
          <DialogHeader>
            <DialogTitle>Описание модели</DialogTitle>
          </DialogHeader>

          <div className="grid gap-4 py-4">
            <div className="space-y-2">
              {neuronDescription.map((item, index) => (
                <div key={index} className="grid grid-cols-3 items-center">
                  <span className="text-muted-foreground">{item.title}:</span>
                  <span className="col-span-2 font-medium">{item.value}</span>
                </div>
              ))}
            </div>
          </div>

          <DialogFooter>
            <Button variant="outline" onClick={() => setIsOpen(false)}>
              Закрыть
            </Button>
            <Button
              onClick={() => {
                handleSelect();
                setIsOpen(false);
              }}
            >
              Выбрать
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
};
