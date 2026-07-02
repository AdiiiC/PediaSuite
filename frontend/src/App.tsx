import { useAuth } from "./auth/AuthContext";
import { TopBar } from "./components/TopBar";
import { LoginPage } from "./pages/LoginPage";
import { DashboardPage } from "./pages/DashboardPage";

export function App() {
  const { token } = useAuth();
  if (!token) return <LoginPage />;
  return (
    <>
      <TopBar />
      <DashboardPage />
    </>
  );
}
