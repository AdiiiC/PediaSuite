export type Role = "nurse" | "doctor" | "admin";
export type Severity = "low" | "moderate" | "high";

export interface AuthToken {
  access_token: string;
  token_type: "bearer";
  role: Role;
  username: string;
}

export interface Patient {
  id: string;
  name: string;
  sex: "male" | "female" | "other";
  birth_date: string;
  mrn: string;
}

export interface ModuleResult {
  module: string;
  patient_id: string;
  label: string;
  confidence: number;
  explanation: string;
  severity: Severity;
  confidence_low: number;
  confidence_high: number;
}

export interface FindingRecord extends ModuleResult {
  recorded_at: string;
}

export interface OrchestratorSummary {
  patient_id: string;
  headline: string;
  findings: ModuleResult[];
  recommendation: string;
  disclaimer: string;
}
