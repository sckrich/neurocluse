import { observer } from "mobx-react-lite";
import { neuronCardStore } from "@entities/NeuronCard";
import { MessageBubble } from "@shared/ui/MessageBubble";
import { useEffect, useRef, useState } from "react";

export const ChatMessages = observer(() => {
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const messagesContainerRef = useRef<HTMLDivElement>(null);
  const [isUserScrolling, setIsUserScrolling] = useState(false);
  const lastMessageCountRef = useRef(0);

  const isAtBottom = () => {
    if (!messagesContainerRef.current) return true;
    
    const container = messagesContainerRef.current;
    const tolerance = 100; 
    
    return container.scrollHeight - container.scrollTop - container.clientHeight <= tolerance;
  };

  const scrollToBottomIfNeeded = () => {
    if (!messagesEndRef.current || !messagesContainerRef.current) return;
    
    const wasAtBottom = isAtBottom();
    const hasNewMessages = neuronCardStore.chatMessages.length > lastMessageCountRef.current;
    
    if ((wasAtBottom && !isUserScrolling) || hasNewMessages) {
      messagesEndRef.current.scrollIntoView({ 
        behavior: "smooth",
        block: "end"
      });
    }
    
    lastMessageCountRef.current = neuronCardStore.chatMessages.length;
  };

  const handleScroll = () => {
    if (!messagesContainerRef.current) return;
    
    const atBottom = isAtBottom();
    
    if (atBottom && isUserScrolling) {
      setIsUserScrolling(false);
    }
  };

  const handleWheel = () => {
    if (!isUserScrolling) {
      setIsUserScrolling(true);
    }
  };

  useEffect(() => {
    const timer = setTimeout(() => {
      scrollToBottomIfNeeded();
    }, 100);
    
    return () => clearTimeout(timer);
  }, [neuronCardStore.chatMessages]);

  // Инициализация
  useEffect(() => {
    const timer = setTimeout(() => {
      scrollToBottomIfNeeded();
    }, 100);
    
    return () => clearTimeout(timer);
  }, [neuronCardStore.chatMessages, neuronCardStore.currentChatId]);

  console.log("Все сообщения в store:", neuronCardStore.chatMessages);

  if (neuronCardStore.loading && neuronCardStore.chatMessages.length === 0) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary" />
      </div>
    );
  }

  return (
    <div 
      ref={messagesContainerRef}
      className="flex-1 overflow-y-auto p-4 space-y-4"
      onScroll={handleScroll}
      onWheel={handleWheel}
      onTouchMove={handleWheel}
    >
      {neuronCardStore.chatMessages.length === 0 ? (
        <div className="h-full mt-20 flex items-center justify-center text-muted-foreground">
          Начните диалог с нейросетью
        </div>
      ) : (
        neuronCardStore.chatMessages.map((message) => (
          <MessageBubble
            key={message.id}
            text={message.content}
            isUser={message.type === "user"}
            isLoading={message.isLoading}
            timestamp={message.timestamp}
            imageUrl={message.imageUrl}
          />
        ))
      )}
      <div ref={messagesEndRef} />
    </div>
  );
});