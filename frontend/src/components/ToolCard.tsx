import { useRef, useState } from "react";
import { Icon } from "./Icon";
import type { ToolDef } from "../config/tools";
import styles from "./ToolCard.module.css";

interface Props {
  tool: ToolDef;
  disabled: boolean;
  busy: boolean;
  onRun: (
    tool: ToolDef,
    features: Record<string, number>,
    options: Record<string, string>,
  ) => void;
  onRunFile: (tool: ToolDef, file: File) => void;
}

export function ToolCard({ tool, disabled, busy, onRun, onRunFile }: Props) {
  const [numbers, setNumbers] = useState<Record<string, number>>(() =>
    Object.fromEntries(tool.fields.map((f) => [f.name, f.default])),
  );
  const [selects, setSelects] = useState<Record<string, string>>(() =>
    Object.fromEntries((tool.selectFields ?? []).map((f) => [f.name, f.default])),
  );
  const fileRef = useRef<HTMLInputElement>(null);

  return (
    <div className={styles.card}>
      <div className={styles.head}>
        <span className={styles.icon}>
          <Icon name={tool.icon} />
        </span>
        <div>
          <div className={styles.title}>{tool.title}</div>
          <div className={styles.category}>{tool.category}</div>
        </div>
      </div>
      <p className={styles.desc}>{tool.desc}</p>

      {tool.selectFields?.map((f) => (
        <label key={f.name} className={styles.field}>
          <span className={styles.label}>{f.label}</span>
          <select
            className="input"
            value={selects[f.name]}
            onChange={(e) =>
              setSelects((s) => ({ ...s, [f.name]: e.target.value }))
            }
          >
            {f.options.map((o) => (
              <option key={o} value={o}>
                {o}
              </option>
            ))}
          </select>
        </label>
      ))}

      {tool.fields.map((f) => (
        <label key={f.name} className={styles.field}>
          <span className={styles.label}>{f.label}</span>
          <input
            className="input"
            type="number"
            min={f.min}
            max={f.max}
            step={f.step}
            value={numbers[f.name]}
            onChange={(e) =>
              setNumbers((n) => ({ ...n, [f.name]: Number(e.target.value) }))
            }
          />
        </label>
      ))}

      <div className={styles.actions}>
        <button
          className="btn"
          disabled={disabled || busy}
          onClick={() => onRun(tool, numbers, selects)}
        >
          {busy ? "Running…" : "Run"}
        </button>

        {tool.fileUpload && (
          <>
            <button
              className="btn btn--ghost"
              disabled={disabled || busy}
              onClick={() => fileRef.current?.click()}
              title="Run on an uploaded file"
            >
              <Icon name="upload" size={16} /> Upload
            </button>
            <input
              ref={fileRef}
              type="file"
              hidden
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) onRunFile(tool, file);
                e.target.value = "";
              }}
            />
          </>
        )}
      </div>
    </div>
  );
}
