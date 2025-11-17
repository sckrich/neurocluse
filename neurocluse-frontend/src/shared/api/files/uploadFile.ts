import { api } from "@shared/api/axios";

/**
 * Загружает файл на сервер через /files/upload/
 * Возвращает URL загруженного файла.
 */
export const uploadFile = async (file: File): Promise<string> => {
  const formData = new FormData();
  formData.append("file", file);

  const response = await api.post("/files/upload/", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });

  // сервер возвращает объект FileUpload { file: string($uri) }
  return response.data.file;
};
