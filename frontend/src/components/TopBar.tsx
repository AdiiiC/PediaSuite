import { useAuth } from "../auth/AuthContext";
import { Icon } from "./Icon";
import styles from "./TopBar.module.css";

export function TopBar() {
  const { user, signOut } = useAuth();
  return (
    <header className={styles.bar}>
      <div className={styles.brand}>
        <span className={styles.logo}>
          <Icon name="logo" size={24} />
        </span>
        PediaSuite
      </div>
      {user && (
        <div className={styles.right}>
          <div className={styles.who}>
            <div className={styles.name}>{user.username}</div>
            <div className={styles.role}>{user.role}</div>
          </div>
          <button
            className="btn btn--ghost"
            onClick={signOut}
            style={{ display: "inline-flex", alignItems: "center", gap: "0.3rem" }}
          >
            <Icon name="logout" size={16} /> Sign out
          </button>
        </div>
      )}
    </header>
  );
}
