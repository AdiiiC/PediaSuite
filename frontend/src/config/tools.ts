import type { IconName } from "../components/Icon";

export interface NumberField {
  kind: "number";
  name: string;
  label: string;
  min?: number;
  max?: number;
  step?: number;
  default: number;
}

export interface SelectField {
  kind: "select";
  name: string;
  label: string;
  options: string[];
  default: string;
}

export type Field = NumberField | SelectField;

export interface ToolDef {
  id: string;
  title: string;
  icon: IconName;
  desc: string;
  category: "Calculator" | "Imaging" | "Signal" | "Risk";
  fields: NumberField[];
  selectFields?: SelectField[];
  fileUpload?: boolean;
}

export const TOOLS: ToolDef[] = [
  {
    id: "growth",
    title: "Growth percentile",
    icon: "growth",
    desc: "Weight-for-age z-score vs WHO reference",
    category: "Calculator",
    fields: [
      { kind: "number", name: "weight_kg", label: "Weight (kg)", min: 0, max: 120, step: 0.1, default: 6 },
    ],
  },
  {
    id: "vaccine",
    title: "Immunization schedule",
    icon: "vaccine",
    desc: "Due / overdue vaccines for age",
    category: "Calculator",
    fields: [],
  },
  {
    id: "dosing",
    title: "Weight-based dosing",
    icon: "dosing",
    desc: "Pediatric mg/kg dose with caps",
    category: "Calculator",
    fields: [
      { kind: "number", name: "weight_kg", label: "Weight (kg)", min: 0, max: 120, step: 0.1, default: 12 },
    ],
    selectFields: [
      {
        kind: "select",
        name: "drug",
        label: "Drug",
        options: ["amoxicillin", "paracetamol", "ibuprofen"],
        default: "amoxicillin",
      },
    ],
  },
  {
    id: "jaundice",
    title: "Neonatal jaundice",
    icon: "jaundice",
    desc: "Bilirubin risk zone by hour of life",
    category: "Calculator",
    fields: [
      { kind: "number", name: "age_hours", label: "Age (hours)", min: 0, max: 336, step: 1, default: 48 },
      { kind: "number", name: "tsb_mg_dl", label: "Bilirubin (mg/dL)", min: 0, max: 30, step: 0.1, default: 12 },
    ],
  },
  {
    id: "bone_age",
    title: "Bone age",
    icon: "bone",
    desc: "Skeletal age from hand X-ray",
    category: "Imaging",
    fields: [
      { kind: "number", name: "growth_index", label: "Growth index (0–1)", min: 0, max: 1, step: 0.01, default: 0.8 },
    ],
    fileUpload: true,
  },
  {
    id: "pneumonia",
    title: "Pneumonia",
    icon: "lung",
    desc: "Consolidation from chest X-ray",
    category: "Imaging",
    fields: [
      { kind: "number", name: "opacity_score", label: "Opacity score (0–1)", min: 0, max: 1, step: 0.01, default: 0.7 },
    ],
    fileUpload: true,
  },
  {
    id: "sepsis",
    title: "Sepsis early warning",
    icon: "sepsis",
    desc: "Risk from vitals and labs",
    category: "Risk",
    fields: [
      { kind: "number", name: "risk_score", label: "Risk score (0–1)", min: 0, max: 1, step: 0.01, default: 0.85 },
    ],
  },
  {
    id: "eeg_seizure",
    title: "Neonatal seizure (EEG)",
    icon: "brain",
    desc: "Seizure detection from EEG window",
    category: "Signal",
    fields: [
      { kind: "number", name: "seizure_prob", label: "Seizure prob (0–1)", min: 0, max: 1, step: 0.01, default: 0.6 },
    ],
    fileUpload: true,
  },
  {
    id: "cry",
    title: "Infant cry triage",
    icon: "cry",
    desc: "Distress vs hunger from cry audio",
    category: "Signal",
    fields: [
      { kind: "number", name: "distress", label: "Distress (0–1)", min: 0, max: 1, step: 0.01, default: 0.5 },
    ],
    fileUpload: true,
  },
  {
    id: "rop",
    title: "ROP screening",
    icon: "eye",
    desc: "Plus disease from retinal image",
    category: "Imaging",
    fields: [
      { kind: "number", name: "rop_score", label: "ROP score (0–1)", min: 0, max: 1, step: 0.01, default: 0.6 },
    ],
    fileUpload: true,
  },
];
