import React from "react";
import { Trash2, ArrowRight } from "lucide-react";
import type { HistoryItemProps } from "../model/types";

export const HistoryItem: React.FC<HistoryItemProps> = ({ item, onDelete, onNavigate }) => {
  const handleDelete = async (e: React.MouseEvent) => {
    e.stopPropagation();
    
    if (confirm("Вы уверены, что хотите удалить этот чат?")) {
      try {
        if (onDelete) {
          await onDelete(item.id);
        } else {
          console.log("Удалить", item.id);
        }
      } catch (error) {
        console.error("Ошибка при удалении чата:", error);
        alert("Не удалось удалить чат. Попробуйте еще раз.");
      }
    }
  };

  const handleNavigate = (e: React.MouseEvent) => {
    e.stopPropagation();
    if (onNavigate) {
      onNavigate(item.id);
    } else {
      console.log("Перейти к чату", item.id);
    }
  };

  const handleItemClick = () => {
    // При клике на весь элемент тоже переходим к чату
    if (onNavigate) {
      onNavigate(item.id);
    } else {
      console.log("Открыть чат", item.id);
    }
  };

  return (
    <div 
      className="group relative flex flex-col w-full max-w-[320px] sm:w-[320px] p-3 rounded-lg bg-neutral-100 dark:bg-[#1E293B] dark:hover:bg-[#334155] hover:bg-neutral-200 cursor-pointer transition-all"
      onClick={handleItemClick}
    >
      {/* Контент */}
      <div className="flex items-start gap-3 w-full transition-all duration-200 sm:group-hover:blur-sm sm:group-hover:opacity-50">
        {/* Иконка слева */}
        <div className="w-8 h-8 bg-gray-700 rounded-md shrink-0" />

        {/* Текстовый блок */}
        <div className="flex flex-col flex-1 min-w-0">
          <div className="flex justify-between items-center">
            <span className="dark:text-white text-neutral-600 font-medium text-sm truncate">
              {item.title}
            </span>
            <span className="text-primary flex gap-1 items-center text-xs shrink-0">
              <div className="w-1 h-1 rounded-full bg-primary" />
              {item.type}
            </span>
          </div>
          <span className="text-xs text-neutral-400 truncate whitespace-nowrap overflow-hidden block">
            {item.lastText}
          </span>
        </div>
      </div>

      {/* Кнопки снизу с отступами */}
      <div
        className="mt-3 flex justify-between items-center px-1
                   opacity-100 sm:opacity-0 sm:group-hover:opacity-100 
                   transition-opacity duration-200 z-10"
      >
        <button
          onClick={handleDelete}
          className="p-1 hover:bg-red-100 dark:hover:bg-red-900 rounded transition-colors"
          title="Удалить чат"
        >
          <Trash2 size={16} className="text-red-500" />
        </button>
        <button
          onClick={handleNavigate}
          className="p-1 hover:bg-blue-100 dark:hover:bg-blue-900 rounded transition-colors"
          title="Перейти к чату"
        >
          <ArrowRight size={16} className="text-blue-500" />
        </button>
      </div>
    </div>
  );
};