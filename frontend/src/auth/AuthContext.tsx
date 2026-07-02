import {
  createContext,
  useCallback,
  useContext,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import type { AuthToken } from "../api/types";
import { login as apiLogin, register as apiRegister } from "../api/client";

interface AuthState {
  token: string | null;
  user: Pick<AuthToken, "username" | "role"> | null;
  signIn: (username: string, password: string) => Promise<void>;
  signUp: (
    username: string,
    password: string,
    role?: "doctor" | "nurse",
  ) => Promise<void>;
  signOut: () => void;
}

const AuthContext = createContext<AuthState | undefined>(undefined);

const STORAGE_KEY = "pediasuite.auth";

function loadStored(): AuthToken | null {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    return raw ? (JSON.parse(raw) as AuthToken) : null;
  } catch {
    return null;
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [auth, setAuth] = useState<AuthToken | null>(() => loadStored());

  const signIn = useCallback(async (username: string, password: string) => {
    const result = await apiLogin(username, password);
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(result));
    setAuth(result);
  }, []);

  const signUp = useCallback(
    async (
      username: string,
      password: string,
      role: "doctor" | "nurse" = "doctor",
    ) => {
      const result = await apiRegister(username, password, role);
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(result));
      setAuth(result);
    },
    [],
  );

  const signOut = useCallback(() => {
    sessionStorage.removeItem(STORAGE_KEY);
    setAuth(null);
  }, []);

  const value = useMemo<AuthState>(
    () => ({
      token: auth?.access_token ?? null,
      user: auth ? { username: auth.username, role: auth.role } : null,
      signIn,
      signUp,
      signOut,
    }),
    [auth, signIn, signUp, signOut],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
