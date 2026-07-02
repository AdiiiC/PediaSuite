import { useState, type FormEvent } from "react";
import { useAuth } from "../auth/AuthContext";
import { ApiError } from "../api/client";
import { Icon } from "../components/Icon";
import styles from "./LoginPage.module.css";

type Mode = "signin" | "register";

export function LoginPage() {
  const { signIn, signUp } = useAuth();
  const [mode, setMode] = useState<Mode>("signin");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<"doctor" | "nurse">("doctor");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const isRegister = mode === "register";

  function switchMode(next: Mode) {
    setMode(next);
    setError(null);
  }

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      if (mode === "signin") {
        await signIn(username, password);
      } else {
        await signUp(username, password, role);
      }
    } catch (err) {
      if (err instanceof ApiError) {
        if (err.status === 429) {
          setError("Too many attempts. Please wait a moment and try again.");
        } else if (err.status === 422) {
          setError(
            "Username must be 3–32 characters; password needs 10+ chars with upper, lower, digit and a symbol.",
          );
        } else if (err.status === 409) {
          setError("That username is not available.");
        } else if (mode === "signin") {
          setError("Incorrect username or password.");
        } else {
          setError("Could not create the account.");
        }
      } else {
        setError("Something went wrong. Please try again.");
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className={styles.wrap}>
      <form className={`card ${styles.card}`} onSubmit={onSubmit}>
        <div className={styles.logo} aria-hidden>
          <Icon name="logo" size={34} />
        </div>
        <h1 className={styles.title}>PediaSuite</h1>
        <p className={styles.subtitle}>
          {isRegister
            ? "Create your clinician account"
            : "Pediatric clinical workbench"}
        </p>

        <div className={styles.tabs} role="tablist">
          <button
            type="button"
            role="tab"
            aria-selected={!isRegister}
            className={`${styles.tab} ${!isRegister ? styles.tabActive : ""}`}
            onClick={() => switchMode("signin")}
          >
            Sign in
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={isRegister}
            className={`${styles.tab} ${isRegister ? styles.tabActive : ""}`}
            onClick={() => switchMode("register")}
          >
            Create account
          </button>
        </div>

        {error && (
          <div className={styles.error} role="alert">
            {error}
          </div>
        )}

        <div className={styles.field}>
          <label className={styles.label} htmlFor="username">
            Username
          </label>
          <input
            id="username"
            className="input"
            autoComplete="username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
          />
        </div>

        <div className={styles.field}>
          <label className={styles.label} htmlFor="password">
            Password
          </label>
          <input
            id="password"
            className="input"
            type="password"
            autoComplete={isRegister ? "new-password" : "current-password"}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </div>

        {isRegister && (
          <div className={styles.field}>
            <label className={styles.label} htmlFor="role">
              Role
            </label>
            <select
              id="role"
              className="input"
              value={role}
              onChange={(e) => setRole(e.target.value as "doctor" | "nurse")}
            >
              <option value="doctor">Doctor</option>
              <option value="nurse">Nurse</option>
            </select>
          </div>
        )}

        <button className={`btn ${styles.submit}`} type="submit" disabled={busy}>
          {busy
            ? isRegister
              ? "Creating account…"
              : "Signing in…"
            : isRegister
              ? "Create account"
              : "Sign in"}
        </button>

        <p className={styles.hint}>
          Demo only — synthetic data. Decision support, not a medical device.
        </p>
      </form>
    </div>
  );
}
