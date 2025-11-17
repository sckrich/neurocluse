import React, { useState } from "react";
import { Button } from "@shared/ui/button";
import { Dialog, DialogContent, DialogTrigger } from "@/shared/ui/dialog";
import { HistoryItem } from "@entities/History";
import type { HistoryItemData } from "@entities/History/model/types";
import { useMediaQuery } from "@shared/lib/hooks/useMediaQuery"; // кастомный хук для медиа-запросов

// widgets/HistorySideBar/HistorySidebar.tsx
export interface HistorySidebarProps {
  items: HistoryItemData[];
  onDeleteItem?: (id: string) => void | Promise<void>;
  onNavigateToChat?: (id: string) => void;
}

export const HistorySidebar: React.FC<HistorySidebarProps> = ({ 
  items, 
  onDeleteItem, 
  onNavigateToChat 
}) => {
  const isMobile = useMediaQuery("(max-width: 640px)");
  const [open, setOpen] = useState(false);
  
  const content = (
    <div className="p-4">
      <h2 className="mb-6 text-lg font-semibold">История запросов</h2>
      <div className="space-y-2 max-h-[70vh] overflow-y-auto overflow-x-hidden">
        {items.map((item) => (
          <HistoryItem 
            key={item.id} 
            item={item} 
            onDelete={onDeleteItem}
            onNavigate={onNavigateToChat}
          />
        ))}
      </div>
    </div>
  );

  if (isMobile) {
    return (
      <div className="p-4">
        <h2 className="mb-6 text-lg font-semibold">История запросов</h2>
        <div className="space-y-2 max-h-[70vh] overflow-y-auto">
          <Dialog open={open} onOpenChange={setOpen}>
            <DialogTrigger asChild>
              <Button variant="outline" className="mb-4">
                Открыть историю
              </Button>
            </DialogTrigger>
            <DialogContent className="sm:max-w-md">{content}</DialogContent>
          </Dialog>
        </div>
      </div>
    );
  }

  return (
    <aside className="shrink-0 overflow-y-auto w-full sm:w-auto">
      {content}
    </aside>
  );
};