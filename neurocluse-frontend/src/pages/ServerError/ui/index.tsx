import { Button } from "@shared/ui/button";

export const ServerError = () => {
  return (
    <div className="flex h-screen items-center justify-center">
      <div className="flex flex-col gap-6 items-center">
        <div className="flex flex-col gap-2 items-center">
          <h1 className="text-4xl text-[#167EE6] font-extrabold">
            Технические неполадки
          </h1>
          <span className="font-bold text-xl">
            Повторите попытку позже или попробуйте обновить страницу
          </span>
        </div>
        <Button
          onClick={() => {
            window.location.reload();
          }}
        >
          Обновить страницу
        </Button>
      </div>
    </div>
  );
};
