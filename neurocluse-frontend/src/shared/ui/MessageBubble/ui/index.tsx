import { Loader2, User, Bot } from "lucide-react";

interface MessageBubbleProps {
  text: string;
  isUser?: boolean;
  isLoading?: boolean;
  timestamp?: Date;
  imageUrl?: string; 
}

export const MessageBubble = ({ 
  text, 
  isUser = false, 
  isLoading = false, 
  timestamp,
  imageUrl 
}: MessageBubbleProps) => {
  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-4 gap-3`}>
      
      {!isUser && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gray-600 flex items-center justify-center">
          <Bot className="w-5 h-5 text-white" />
        </div>
      )}
      
      <div className="flex flex-col max-w-[70%]">
        
        {imageUrl && (
          <div className="mb-2">
            <img 
              src={imageUrl} 
              alt="Сгенерированное изображение"
              className="max-w-full h-auto rounded-2xl max-h-96 object-contain"
            />
          </div>
        )}
        
        <div
          className={`rounded-2xl px-4 py-3 break-words
          ${isUser 
            ? "bg-blue-600 text-white" 
            : "bg-gray-700 text-white"
          }`}
        >
          {isLoading ? (
            <div className="flex items-center gap-2">
              <Loader2 className="w-4 h-4 animate-spin" />
              <span className="text-sm">AI думает...</span>
            </div>
          ) : (
            <p className="text-sm leading-relaxed whitespace-pre-wrap">{text}</p>
          )}
        </div>
        
        {timestamp && (
          <span className={`text-xs text-gray-400 mt-1 ${isUser ? 'text-right' : 'text-left'}`}>
            {timestamp.toLocaleTimeString('ru-RU', { 
              hour: '2-digit', 
              minute: '2-digit' 
            })}
          </span>
        )}
      </div>
      
      {isUser && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center">
          <User className="w-5 h-5 text-white" />
        </div>
      )}
    </div>
  );
};