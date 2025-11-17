import type { FC, ReactNode } from "react";
import { BrowserRouter, Routes, Route, Navigate, useLocation } from "react-router-dom";
import { observer } from "mobx-react-lite";

import { ROUTE_CONSTANTS } from "@shared/config/routes";
import { Home } from "@pages/Home";
import { SignIn } from "@pages/SignIn";
import { SignUp } from "@pages/SignUp";
import { Profile } from "@pages/Profile";
import { Chat } from "@pages/Chat";
import { NotFound } from "@pages/NotFound";
import { ServerError } from "@pages/ServerError";
import { Layout } from "@widgets/Layout";
import { authStore } from "@features/auth/store/authStore";
import { Loader } from "@shared/ui/Loader";

const ProtectedRoute: FC<{ children: ReactNode }> = observer(({ children }) => {
  const location = useLocation();
  
  if (!authStore.isAuthChecked) {
    return <Loader />;
  }

  if (!authStore.isAuthenticated) {
    // Сохраняем информацию о том, куда перенаправлять после авторизации
    return <Navigate to={ROUTE_CONSTANTS.SIGNIN} state={{ from: location }} replace />;
  }

  return <>{children}</>;
});

const PublicRoute: FC<{ children: ReactNode }> = observer(({ children }) => {
  const location = useLocation();
  
  if (!authStore.isAuthChecked) {
    return <Loader />;
  }

  if (authStore.isAuthenticated) {
    // Проверяем, есть ли в state информация о том, куда перенаправлять
    const from = location.state?.from?.pathname || ROUTE_CONSTANTS.HOME;
    return <Navigate to={from} replace />;
  }

  return <>{children}</>;
});

export const Router: FC = observer(() => {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          {/* Публичные маршруты */}
          <Route
            path={ROUTE_CONSTANTS.SIGNIN}
            element={
              <PublicRoute>
                <SignIn />
              </PublicRoute>
            }
          />
          <Route
            path={ROUTE_CONSTANTS.SIGNUP}
            element={
              <PublicRoute>
                <SignUp />
              </PublicRoute>
            }
          />

          {/* Защищенные маршруты */}
          <Route
            path={ROUTE_CONSTANTS.HOME}
            element={
              <ProtectedRoute>
                <Home />
              </ProtectedRoute>
            }
          />
          <Route
            path={ROUTE_CONSTANTS.PROFILE}
            element={
              <ProtectedRoute>
                <Profile />
              </ProtectedRoute>
            }
          />
          {/* Общий маршрут для чата */}
          <Route
            path={ROUTE_CONSTANTS.CHAT}
            element={
              <ProtectedRoute>
                <Chat />
              </ProtectedRoute>
            }
          />
          {/* Маршрут для конкретного чата по ID */}
          <Route
            path={`${ROUTE_CONSTANTS.CHAT}/:chatId`}
            element={
              <ProtectedRoute>
                <Chat />
              </ProtectedRoute>
            }
          />

          {/* Открытые маршруты */}
          <Route path={ROUTE_CONSTANTS.NOTFOUND} element={<NotFound />} />
          <Route path={ROUTE_CONSTANTS.SERVERERROR} element={<ServerError />} />

          {/* Редирект для несуществующих путей */}
          <Route
            path="*"
            element={<Navigate to={ROUTE_CONSTANTS.NOTFOUND} replace />}
          />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
});