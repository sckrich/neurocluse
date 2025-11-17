import { Input } from "@shared/ui/input";
import { Button } from "@shared/ui/button";
import { SendHorizonal, File, Smile, X } from "lucide-react";
import { useState, useRef, useEffect } from "react";
import { observer } from "mobx-react-lite";
import { neuronCardStore } from "@entities/NeuronCard";
import { uploadFile } from "@shared/api/files/uploadFile";

const emojis = [
  "😀",
  "😂",
  "🤔",
  "😍",
  "🎉",
  "👍",
  "❤️",
  "🔥",
  "👋",
  "💡",
  "🚀",
  "✅",
];

export const ChatInput = observer(() => {
  const [message, setMessage] = useState("");
  const [showEmojis, setShowEmojis] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const emojiPickerRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (
        emojiPickerRef.current &&
        !emojiPickerRef.current.contains(e.target as Node)
      )
        setShowEmojis(false);
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleEmojiSelect = (emoji: string) =>
    setMessage((prev) => prev + emoji);

  const toggleEmojiPicker = () => setShowEmojis((prev) => !prev);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) setSelectedFile(file);
  };

  const handleSendMessage = async () => {
    if (isSending) return;
    if (!neuronCardStore.selectedModel) return;
    if (!message.trim() && !selectedFile) return;

    try {
      setIsSending(true);
      
      await neuronCardStore.sendMessageToAI(message, selectedFile);

      setMessage("");
      setSelectedFile(null);
      setShowEmojis(false);
    } catch (err) {
      console.error("Ошибка отправки:", err);
      neuronCardStore.updateLastMessage("Ошибка при отправке сообщения.");
    } finally {
      setIsSending(false);
    }
  };

  return (
    <div className="relative max-w-[654px] w-full mr-5">
      {showEmojis && (
        <div
          ref={emojiPickerRef}
          className="absolute bottom-full left-0 mb-2 bg-white dark:bg-[#2d3748] border border-gray-200 dark:border-gray-600 rounded-lg shadow-lg p-3 z-10 w-64"
        >
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
              Смайлики
            </span>
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setShowEmojis(false)}
            >
              <X className="size-4" />
            </Button>
          </div>
          <div className="grid grid-cols-6 gap-1">
            {emojis.map((emoji) => (
              <Button
                key={emoji}
                variant="ghost"
                size="icon"
                className="h-8 w-8"
                onClick={() => handleEmojiSelect(emoji)}
              >
                {emoji}
              </Button>
            ))}
          </div>
        </div>
      )}

      <div className="flex gap-2 m-4 px-4 py-2 dark:bg-[#202838] shadow-2xl dark:shadow-none rounded-sm">
        <Button
          variant="ghost"
          size="icon"
          onClick={toggleEmojiPicker}
          className={showEmojis ? "bg-gray-100 dark:bg-gray-700" : ""}
          disabled={isSending}
        >
          <Smile className="size-6" />
        </Button>

        <Input
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              handleSendMessage();
            }
          }}
          placeholder="Начните вводить..."
          className="flex-1 focus-visible:ring-0 placeholder:text-base text-base bg-none border-0"
          disabled={isSending}
        />

        <input
          type="file"
          ref={fileInputRef}
          onChange={handleFileChange}
          className="hidden"
          disabled={isSending}
        />

        {selectedFile ? (
          <div className="flex items-center gap-2 bg-gray-200 dark:bg-gray-700 px-3 py-1 rounded-lg text-sm">
            <File className="size-4" />
            <span className="truncate max-w-[120px]">{selectedFile.name}</span>
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setSelectedFile(null)}
              className="h-6 w-6"
              disabled={isSending}
            >
              <X className="size-4" />
            </Button>
          </div>
        ) : (
          <Button
            variant="ghost"
            size="icon"
            onClick={() => fileInputRef.current?.click()}
            disabled={isUploading || isSending}
          >
            <File className="size-6" />
          </Button>
        )}

        <Button
          onClick={handleSendMessage}
          disabled={(!message.trim() && !selectedFile) || isUploading || isSending}
          variant="ghost"
          size="icon"
        >
          {isSending ? (
            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white" />
          ) : (
            <SendHorizonal className="size-6" />
          )}
        </Button>
      </div>
    </div>
  );
});