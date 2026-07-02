import type {
  AuthToken,
  FindingRecord,
  ModuleResult,
  OrchestratorSummary,
  Patient,
} from "./types";

const BASE = "";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function parseError(res: Response): Promise<never> {
  let detail = res.statusText;
  try {
    const body = await res.json();
    if (typeof body?.detail === "string") detail = body.detail;
  } catch {
    /* ignore non-JSON bodies */
  }
  throw new ApiError(res.status, detail);
}

function authHeader(token: string | null): Record<string, string> {
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export async function login(
  username: string,
  password: string,
): Promise<AuthToken> {
  const body = new URLSearchParams({ username, password });
  const res = await fetch(`${BASE}/api/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body,
  });
  if (!res.ok) return parseError(res);
  return res.json();
}

export async function register(
  username: string,
  password: string,
  role: "doctor" | "nurse" = "doctor",
): Promise<AuthToken> {
  const res = await fetch(`${BASE}/api/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password, role }),
  });
  if (!res.ok) return parseError(res);
  return res.json();
}

export async function fetchPatients(token: string): Promise<Patient[]> {
  const res = await fetch(`${BASE}/api/patients`, {
    headers: authHeader(token),
  });
  if (!res.ok) return parseError(res);
  return res.json();
}

export async function createPatient(
  token: string,
  patient: {
    name: string;
    sex: "male" | "female" | "other";
    birth_date: string;
    mrn: string;
  },
): Promise<Patient> {
  const res = await fetch(`${BASE}/api/patients`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...authHeader(token) },
    body: JSON.stringify(patient),
  });
  if (!res.ok) return parseError(res);
  return res.json();
}

export async function fetchModules(token: string): Promise<string[]> {
  const res = await fetch(`${BASE}/api/modules`, {
    headers: authHeader(token),
  });
  if (!res.ok) return parseError(res);
  return res.json();
}

export async function runModule(
  token: string,
  module: string,
  patientId: string,
  features: Record<string, number>,
  options: Record<string, string> = {},
): Promise<ModuleResult> {
  const res = await fetch(`${BASE}/api/modules/${module}/infer`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...authHeader(token) },
    body: JSON.stringify({ patient_id: patientId, features, options }),
  });
  if (!res.ok) return parseError(res);
  return res.json();
}

export async function runModuleFile(
  token: string,
  module: string,
  patientId: string,
  file: File,
): Promise<ModuleResult> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(
    `${BASE}/api/modules/${module}/infer-file?patient_id=${encodeURIComponent(patientId)}`,
    { method: "POST", headers: authHeader(token), body: form },
  );
  if (!res.ok) return parseError(res);
  return res.json();
}

export async function fetchHistory(
  token: string,
  patientId: string,
): Promise<FindingRecord[]> {
  const res = await fetch(`${BASE}/api/modules/history/${patientId}`, {
    headers: authHeader(token),
  });
  if (!res.ok) return parseError(res);
  return res.json();
}

export async function summarize(
  token: string,
  findings: ModuleResult[],
): Promise<OrchestratorSummary> {
  const res = await fetch(`${BASE}/api/modules/summary`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...authHeader(token) },
    body: JSON.stringify(findings),
  });
  if (!res.ok) return parseError(res);
  return res.json();
}
