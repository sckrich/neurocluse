// components/HistoryItem/model/types.ts
export interface HistoryItemData {
  id: string;
  title: string;
  type: "изображение" | "текст";
  lastText: string;
}

export interface HistoryItemProps {
  item: HistoryItemData;
  onDelete?: (id: string) => void | Promise<void>;
  onNavigate?: (id: string) => void;
}