import type {
  ModuleResult,
  OrchestratorSummary,
  Patient,
} from "../api/types";

/** Build a clinician-friendly plain-text report and trigger a download. */
export function downloadReport(
  patient: Patient,
  findings: ModuleResult[],
  summary: OrchestratorSummary | null,
): void {
  const lines: string[] = [];
  lines.push("PediaSuite — Clinical Decision-Support Report");
  lines.push("=".repeat(48));
  lines.push(`Generated: ${new Date().toISOString()}`);
  lines.push("");
  lines.push(`Patient: ${patient.name}`);
  lines.push(`Sex: ${patient.sex}   DOB: ${patient.birth_date}   MRN: ${patient.mrn}`);
  lines.push("");
  lines.push("Findings");
  lines.push("-".repeat(48));
  if (findings.length === 0) {
    lines.push("  (none)");
  } else {
    for (const f of findings) {
      lines.push(`  [${f.severity.toUpperCase()}] ${f.label}`);
      lines.push(
        `     confidence ${(f.confidence * 100).toFixed(0)}% ` +
          `(${(f.confidence_low * 100).toFixed(0)}–${(f.confidence_high * 100).toFixed(0)}%)`,
      );
      lines.push(`     ${f.explanation}`);
    }
  }
  lines.push("");
  if (summary) {
    lines.push("AI Summary");
    lines.push("-".repeat(48));
    lines.push(`  ${summary.headline}`);
    lines.push(`  Recommendation: ${summary.recommendation}`);
    lines.push("");
    lines.push(`  ${summary.disclaimer}`);
  }
  lines.push("");

  const blob = new Blob([lines.join("\n")], { type: "text/plain" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `pediasuite-report-${patient.mrn}.txt`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}
