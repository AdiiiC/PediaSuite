import { useCallback, useEffect, useMemo, useState, type FormEvent } from "react";
import { useAuth } from "../auth/AuthContext";
import {
  fetchPatients,
  createPatient,
  runModule,
  runModuleFile,
  fetchHistory,
  summarize,
  ApiError,
} from "../api/client";
import type {
  FindingRecord,
  ModuleResult,
  OrchestratorSummary,
  Patient,
} from "../api/types";
import { SeverityBadge } from "../components/SeverityBadge";
import { Icon } from "../components/Icon";
import { ToolCard } from "../components/ToolCard";
import { Sparkline } from "../components/Sparkline";
import { TOOLS, type ToolDef } from "../config/tools";
import { downloadReport } from "../utils/report";
import styles from "./DashboardPage.module.css";

const SEVERITY_VALUE = { low: 0.25, moderate: 0.6, high: 0.9 } as const;

function pct(value: number | null | undefined): string {
  return typeof value === "number" && Number.isFinite(value)
    ? `${(value * 100).toFixed(0)}%`
    : "—";
}

export function DashboardPage() {
  const { token, user } = useAuth();
  const [patients, setPatients] = useState<Patient[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [results, setResults] = useState<Record<string, ModuleResult>>({});
  const [history, setHistory] = useState<FindingRecord[]>([]);
  const [summary, setSummary] = useState<OrchestratorSummary | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busyTool, setBusyTool] = useState<string | null>(null);
  const [showAdd, setShowAdd] = useState(false);

  const isDoctor = user?.role === "doctor" || user?.role === "admin";
  const selectedPatient = patients.find((p) => p.id === selected) ?? null;

  useEffect(() => {
    if (!token) return;
    fetchPatients(token)
      .then((list) => {
        setPatients(list);
        setSelected((cur) => cur ?? list[0]?.id ?? null);
      })
      .catch(() => setError("Failed to load patients."));
  }, [token]);

  const loadHistory = useCallback(
    (patientId: string) => {
      if (!token) return;
      fetchHistory(token, patientId)
        .then(setHistory)
        .catch(() => setHistory([]));
    },
    [token],
  );

  useEffect(() => {
    if (selected) loadHistory(selected);
  }, [selected, loadHistory]);

  const selectPatient = useCallback((id: string) => {
    setSelected(id);
    setResults({});
    setSummary(null);
    setError(null);
  }, []);

  function recordResult(result: ModuleResult) {
    setResults((prev) => ({ ...prev, [result.module]: result }));
    setSummary(null);
    if (selected) loadHistory(selected);
  }

  async function onRun(
    tool: ToolDef,
    features: Record<string, number>,
    options: Record<string, string>,
  ) {
    if (!token || !selected) return;
    setError(null);
    setBusyTool(tool.id);
    try {
      const result = await runModule(token, tool.id, selected, features, options);
      recordResult(result);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to run the tool.");
    } finally {
      setBusyTool(null);
    }
  }

  async function onRunFile(tool: ToolDef, file: File) {
    if (!token || !selected) return;
    setError(null);
    setBusyTool(tool.id);
    try {
      const result = await runModuleFile(token, tool.id, selected, file);
      recordResult(result);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to process the file.");
    } finally {
      setBusyTool(null);
    }
  }

  async function onAddPatient(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!token) return;
    const form = e.currentTarget;
    const data = new FormData(form);
    try {
      const patient = await createPatient(token, {
        name: String(data.get("name") || "").trim(),
        sex: data.get("sex") as "male" | "female" | "other",
        birth_date: String(data.get("birth_date") || ""),
        mrn: String(data.get("mrn") || "").trim(),
      });
      setPatients((prev) => [...prev, patient]);
      selectPatient(patient.id);
      setShowAdd(false);
      form.reset();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to add the patient.");
    }
  }

  async function onSummarize() {
    if (!token) return;
    const current = Object.values(results);
    if (current.length === 0) return;
    try {
      setSummary(await summarize(token, current));
    } catch {
      setError("Failed to generate the summary.");
    }
  }

  const findings = Object.values(results);
  const highCount = findings.filter((f) => f.severity === "high").length;

  const trend = useMemo(() => {
    const byModule: Record<string, number[]> = {};
    for (const h of history) {
      (byModule[h.module] ??= []).push(SEVERITY_VALUE[h.severity] ?? 0);
    }
    return Object.entries(byModule);
  }, [history]);

  return (
    <main className={styles.page}>
      <section className={`card ${styles.panel}`} aria-label="Patients">
        <h2 className={styles.panelTitle}>Patients</h2>
        {patients.map((p) => (
          <button
            key={p.id}
            className={`${styles.patient} ${selected === p.id ? styles.patientActive : ""}`}
            onClick={() => selectPatient(p.id)}
            aria-pressed={selected === p.id}
          >
            <span className={styles.patientName}>{p.name}</span>
            <span className={styles.patientMeta}>
              {p.sex} · MRN {p.mrn}
            </span>
          </button>
        ))}

        {patients.length === 0 && !error && (
          <p className={styles.empty}>No patients on file yet.</p>
        )}

        {isDoctor && (
          <>
            <button
              className="btn btn--ghost"
              style={{ width: "100%", marginTop: "0.6rem", justifyContent: "center", display: "inline-flex", alignItems: "center", gap: "0.3rem" }}
              onClick={() => setShowAdd((s) => !s)}
              aria-expanded={showAdd}
            >
              {showAdd ? "Cancel" : (<><Icon name="plus" size={16} /> Add patient</>)}
            </button>

            {showAdd && (
              <form className={styles.addForm} onSubmit={onAddPatient}>
                <label className={styles.addLabel} htmlFor="np-name">Name</label>
                <input id="np-name" name="name" className="input" required />
                <label className={styles.addLabel} htmlFor="np-sex">Sex</label>
                <select id="np-sex" name="sex" className="input" defaultValue="female">
                  <option value="female">Female</option>
                  <option value="male">Male</option>
                  <option value="other">Other</option>
                </select>
                <label className={styles.addLabel} htmlFor="np-dob">Date of birth</label>
                <input id="np-dob" name="birth_date" type="date" className="input" required />
                <label className={styles.addLabel} htmlFor="np-mrn">Record number (de-identified)</label>
                <input id="np-mrn" name="mrn" className="input" required />
                <button className="btn" type="submit" style={{ marginTop: "0.6rem" }}>
                  Save patient
                </button>
              </form>
            )}
          </>
        )}

        {trend.length > 0 && (
          <div className={styles.trends}>
            <h2 className={styles.panelTitle} style={{ marginTop: "1rem" }}>
              History
            </h2>
            {trend.map(([module, values]) => (
              <div key={module} className={styles.trendRow}>
                <span className={styles.trendName}>{module.replace("_", " ")}</span>
                <span className={styles.trendChart}>
                  <Sparkline values={values} />
                </span>
              </div>
            ))}
          </div>
        )}
      </section>

      <section aria-label="Workbench">
        {error && (
          <div className={styles.errorBanner} role="alert">
            {error}
          </div>
        )}

        {highCount > 0 && (
          <div className={styles.alert} role="alert">
            <Icon name="alert" size={18} />
            {highCount} high-severity finding{highCount > 1 ? "s" : ""} — review and
            consider escalation per local pediatric protocol.
          </div>
        )}

        <h2 className={styles.panelTitle}>Smart tools</h2>
        <div className={styles.tools}>
          {TOOLS.map((tool) => (
            <ToolCard
              key={tool.id}
              tool={tool}
              disabled={!selected}
              busy={busyTool === tool.id}
              onRun={onRun}
              onRunFile={onRunFile}
            />
          ))}
        </div>

        {findings.length > 0 && (
          <>
            <div className={styles.findingsHead}>
              <h2 className={styles.panelTitle} style={{ margin: 0 }}>
                Findings
              </h2>
              {selectedPatient && (
                <button
                  className="btn btn--ghost"
                  style={{ display: "inline-flex", alignItems: "center", gap: "0.3rem" }}
                  onClick={() => downloadReport(selectedPatient, findings, summary)}
                >
                  <Icon name="download" size={16} /> Download report
                </button>
              )}
            </div>

            {findings.map((f) => (
              <div key={f.module} className={styles.finding}>
                <div className={styles.findingHead}>
                  <span className={styles.findingLabel}>{f.label}</span>
                  <SeverityBadge severity={f.severity} />
                </div>
                <div className={styles.findingExpl}>{f.explanation}</div>
                <div className={styles.confidence}>
                  Confidence {pct(f.confidence)}
                  <span className={styles.band}>
                    {" "}
                    ({pct(f.confidence_low)}–{pct(f.confidence_high)})
                  </span>
                </div>
              </div>
            ))}

            <div className={styles.actions}>
              <button
                className="btn"
                style={{ display: "inline-flex", alignItems: "center", gap: "0.4rem" }}
                onClick={onSummarize}
              >
                <Icon name="ai" size={18} /> Generate AI summary
              </button>
            </div>
          </>
        )}

        {summary && (
          <div className={`card ${styles.panel} ${styles.summary}`}>
            <h2 className={styles.panelTitle}>AI summary</h2>
            <p className={styles.headline}>{summary.headline}</p>
            <p className={styles.recommend}>{summary.recommendation}</p>
            <p className={styles.disclaimer}>{summary.disclaimer}</p>
          </div>
        )}

        {findings.length === 0 && (
          <p className={styles.empty}>Select a patient and run a tool to begin.</p>
        )}
      </section>
    </main>
  );
}
