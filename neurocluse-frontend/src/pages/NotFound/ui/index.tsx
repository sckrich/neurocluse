import { Button } from "@shared/ui/button";
import NotFoundImage from "./assets/404.svg";
import { useNavigate } from "react-router-dom";

export const NotFound = () => {
  const navigate = useNavigate();
  return (
    <div className="flex h-screen items-center justify-center">
      <div className="flex flex-col gap-6 items-center">
        <img src={NotFoundImage} alt="NotFound" className="w-fit" />
        <div className="flex flex-col gap-2">
          <h1 className="text-4xl text-[#167EE6] font-extrabold">
            Что-то пошло не так!
          </h1>
          <span className="font-bold text-xl">
            Страница, которую вы ищете, не найдена
          </span>
        </div>
        <Button
          onClick={() => {
            navigate(-1);
          }}
        >
          Вернуться назад
        </Button>
      </div>
    </div>
  );
};
