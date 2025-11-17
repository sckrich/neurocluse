import { makeAutoObservable, runInAction } from "mobx";
import { fetchProfile, saveProfile } from "./api";
import type { UserProfile } from "./types";
import { authStore } from "@features/auth/store/authStore";

class ProfileStore {
  profile: UserProfile | null = null;
  form: Partial<UserProfile> = {};
  loading = false;
  error: string | null = null;
  updating = false;
  updateSuccess = false; // Добавляем флаг успешного сохранения

  constructor() {
    makeAutoObservable(this);
  }

  async fetchProfile() {
    this.loading = true;
    this.error = null;
    this.updateSuccess = false;
    try {
      const data = await fetchProfile();
      runInAction(() => {
        this.profile = data;
        this.form = { 
          username: data.username || '',
          first_name: data.first_name || '',
          last_name: data.last_name || '',
          phone: data.phone || '',
          email: data.email || '',
        };
        this.loading = false;
      });
    } catch (e: any) {
      runInAction(() => {
        this.error = e.message || "Ошибка загрузки профиля";
        this.loading = false;
      });
    }
  }

  setFormField(field: keyof UserProfile, value: string) {
    this.form[field] = value;
    // Сбрасываем ошибку при изменении поля
    if (this.error) {
      this.error = null;
    }
    // Сбрасываем сообщение об успехе при изменении данных
    if (this.updateSuccess) {
      this.updateSuccess = false;
    }
  }

  // Валидация username
  validateUsername(username: string): boolean {
    const regex = /^[a-zA-Z0-9_]+$/;
    return regex.test(username);
  }

  // Валидация телефона
  validatePhone(phone: string): boolean {
    if (!phone) return true; // телефон может быть пустым
    
    const regex = /^\+7-\d{3}-\d{3}-\d{2}-\d{2}$/;
    return regex.test(phone);
  }

  async saveProfileWithValidation() {
    if (!this.form) return;
    
    // Сбрасываем предыдущие сообщения
    this.error = null;
    this.updateSuccess = false;

    // Валидация username
    if (this.form.username && !this.validateUsername(this.form.username)) {
      this.error = "Имя пользователя может содержать только буквы, цифры и символ подчеркивания";
      return;
    }

    // Валидация телефона
    if (this.form.phone && !this.validatePhone(this.form.phone)) {
      this.error = "Телефон должен быть в формате: +7-906-599-09-94";
      return;
    }

    await this.saveProfile();
  }

  async saveProfile() {
    if (!this.form) return;
    this.updating = true;
    this.error = null;
    this.updateSuccess = false;
    
    try {
      // Очищаем username от недопустимых символов
      const cleanedData = {
        ...this.form,
        username: this.form.username?.replace(/[@+.]/g, '') || ''
      };

      console.log("Отправляемые данные:", cleanedData);
      
      const saved = await saveProfile(cleanedData);
      
      runInAction(() => {
        this.profile = saved;
        this.form = { ...saved };
        this.updating = false;
        this.updateSuccess = true; // Показываем успешное сообщение
      });
      
      console.log("Профиль успешно обновлен:", saved);
      
      // Автоматически скрываем сообщение об успехе через 5 секунд
      setTimeout(() => {
        runInAction(() => {
          this.updateSuccess = false;
        });
      }, 5000);
      
    } catch (e: any) {
      console.error("Ошибка при сохранении профиля:", e);
      runInAction(() => {
        if (e.response?.data) {
          const errorData = e.response.data;
          
          if (errorData.username) {
            this.error = `Ошибка в имени пользователя: ${errorData.username.join(', ')}`;
          } else if (errorData.phone) {
            this.error = `Ошибка в телефоне: ${errorData.phone.join(', ')}`;
          } else if (errorData.email) {
            this.error = `Ошибка в email: ${errorData.email.join(', ')}`;
          } else {
            this.error = "Ошибка сохранения профиля. Проверьте введенные данные.";
          }
        } else {
          this.error = e.message || "Ошибка сохранения профиля";
        }
        this.updating = false;
      });
    }
  }

  cancelChanges() {
    if (this.profile) {
      this.form = { ...this.profile };
    }
    this.error = null;
    this.updateSuccess = false;
  }

  clearMessages() {
    this.error = null;
    this.updateSuccess = false;
  }

  logout() {
    authStore.logout();
  }
}

export const profileStore = new ProfileStore();