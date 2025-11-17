import { observer } from "mobx-react-lite";
import { useEffect } from "react";
import { profileStore } from "@features/profile-form/model/store";
import { Avatar, AvatarFallback, AvatarImage } from "@shared/ui/avatar";
import { Button } from "@shared/ui/button";
import { InputWithLabel } from "@shared/ui/inputWithLabel";

export const Profile = observer(() => {
  useEffect(() => {
    profileStore.fetchProfile();
  }, []);

  const handleSave = async () => {
    await profileStore.saveProfileWithValidation();
  };

  // Функция для форматирования телефона
  const formatPhone = (value: string) => {
    // Удаляем все нецифровые символы
    const numbers = value.replace(/\D/g, '');
    
    if (numbers.startsWith('7') || numbers.startsWith('8')) {
      // Формат: +7-906-599-09-94
      const match = numbers.match(/^7?8?(\d{0,3})(\d{0,3})(\d{0,2})(\d{0,2})$/);
      if (match) {
        const [, part1, part2, part3, part4] = match;
        return `+7${part1 ? `-${part1}` : ''}${part2 ? `-${part2}` : ''}${part3 ? `-${part3}` : ''}${part4 ? `-${part4}` : ''}`;
      }
    }
    
    return value;
  };

  // Обработчик изменения телефона
  const handlePhoneChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const formattedPhone = formatPhone(e.target.value);
    profileStore.setFormField("phone", formattedPhone);
  };

  if (profileStore.loading) return <div>Загрузка...</div>;

  const { profile, form } = profileStore;

  return (
    <div className="flex justify-center w-full mt-4 sm:mt-28 px-4 md:px-0">
      <div className="w-full max-w-[948px] flex flex-col gap-8">
        <h2 className="text-lg md:text-xl font-semibold">
          Профиль пользователя
        </h2>

        {/* Блок ошибок */}
        {profileStore.error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
            <div className="flex items-center">
              <svg className="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
              </svg>
              <span className="font-medium">Ошибка:</span>
            </div>
            <p className="mt-1 ml-7">{profileStore.error}</p>
          </div>
        )}

        {/* Блок успешного сохранения */}
        {profileStore.updateSuccess && (
          <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-lg">
            <div className="flex items-center">
              <svg className="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
              </svg>
              <span className="font-medium">Успешно!</span>
            </div>
            <p className="mt-1 ml-7">Профиль успешно сохранен</p>
          </div>
        )}

        {/* Аватар */}
        <div className="flex gap-6 md:gap-8 items-center">
          <Avatar className="size-20 md:size-25">
            <AvatarImage
              src={profile?.avatar || "https://via.placeholder.com/150"}
            />
            <AvatarFallback>
              {profile?.first_name?.[0]}
              {profile?.last_name?.[0]}
            </AvatarFallback>
          </Avatar>
          <div className="flex flex-col gap-1">
            <span className="text-lg md:text-xl font-bold">
              {profile?.first_name} {profile?.last_name}
            </span>
            <span className="text-sm md:text-base">{profile?.email}</span>
          </div>
        </div>

        {/* Первая группа */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <InputWithLabel
            label="Имя"
            type="text"
            id="first_name"
            value={form.first_name}
            onChange={(e) =>
              profileStore.setFormField("first_name", e.target.value)
            }
            className="max-w-full"
          />
          <InputWithLabel
            label="Фамилия"
            type="text"
            id="last_name"
            value={form.last_name}
            onChange={(e) =>
              profileStore.setFormField("last_name", e.target.value)
            }
            className="max-w-full"
          />
        </div>
        
        <hr className="separator" />
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <InputWithLabel
            label="Короткое имя"
            type="text"
            id="username"
            value={form.username || ""}
            onChange={(e) =>
              profileStore.setFormField("username", e.target.value)
            }
            placeholder="Введите ваш username"
            className="max-w-full"
          />
          <InputWithLabel
            label="Email"
            type="email"
            id="email"
            value={form.email || ""}
            onChange={(e) => profileStore.setFormField("email", e.target.value)}
            className="max-w-full"
          />
        </div>

        {/* Группа с телефоном */}
        <hr className="separator" />
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <InputWithLabel
            label="Номер телефона"
            type="tel"
            id="phone"
            value={form.phone || ""}
            onChange={handlePhoneChange}
            placeholder="+7-906-599-09-94"
            className="max-w-full"
          />
          <div></div>
        </div>

        {/* Кнопки действий */}
        <div className="flex flex-col md:flex-row gap-4 justify-end">
          <Button
            variant="outline"
            className="w-full md:w-auto"
            onClick={() => profileStore.logout()}
          >
            Выйти
          </Button>
          <Button
            className="w-full md:w-auto"
            onClick={handleSave}
            disabled={profileStore.updating}
          >
            {profileStore.updating ? "Сохранение..." : "Сохранить изменения"}
          </Button>
        </div>
      </div>
    </div>
  );
});