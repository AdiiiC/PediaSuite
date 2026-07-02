import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { AuthProvider } from "../src/auth/AuthContext";
import { App } from "../src/App";

function mockFetchSequence() {
  return vi.fn((url: string, init?: RequestInit) => {
    if (url.includes("/api/auth/register")) {
      return Promise.resolve({
        ok: true,
        json: async () => ({
          access_token: "tok",
          token_type: "bearer",
          role: "doctor",
          username: "dr.newman",
        }),
      } as Response);
    }
    if (url.includes("/api/auth/login")) {
      return Promise.resolve({
        ok: true,
        json: async () => ({
          access_token: "tok",
          token_type: "bearer",
          role: "doctor",
          username: "dr.house",
        }),
      } as Response);
    }
    if (url.includes("/api/patients")) {
      return Promise.resolve({
        ok: true,
        json: async () => [
          {
            id: "p-001",
            name: "Ava Thompson",
            sex: "female",
            birth_date: "2024-03-14",
            mrn: "SYN-0001",
          },
        ],
      } as Response);
    }
    if (url.includes("/infer")) {
      return Promise.resolve({
        ok: true,
        json: async () => ({
          module: "bone_age",
          patient_id: "p-001",
          label: "Estimated skeletal age ≈ 10 years",
          confidence: 0.9,
          confidence_low: 0.82,
          confidence_high: 0.96,
          explanation: "carpal bones",
          severity: "high",
        }),
      } as Response);
    }
    void init;
    return Promise.resolve({ ok: false, status: 404, json: async () => ({}) } as Response);
  });
}

describe("App integration", () => {
  beforeEach(() => {
    sessionStorage.clear();
    vi.restoreAllMocks();
  });

  it("shows the login screen when unauthenticated", () => {
    vi.stubGlobal("fetch", mockFetchSequence());
    render(
      <AuthProvider>
        <App />
      </AuthProvider>,
    );
    expect(
      screen.getByRole("heading", { name: /pediasuite/i }),
    ).toBeInTheDocument();
    expect(screen.getByLabelText(/username/i)).toBeInTheDocument();
  });

  it("logs in, loads patients, runs a tool and shows a finding", async () => {
    vi.stubGlobal("fetch", mockFetchSequence());
    const user = userEvent.setup();
    render(
      <AuthProvider>
        <App />
      </AuthProvider>,
    );

    await user.type(screen.getByLabelText(/username/i), "dr.house");
    await user.type(screen.getByLabelText(/password/i), "Diagnosis!2026");
    await user.click(screen.getByRole("button", { name: /sign in/i }));

    // Patient loads
    await waitFor(() =>
      expect(screen.getByText("Ava Thompson")).toBeInTheDocument(),
    );

    // Run the first tool
    const runButtons = await screen.findAllByRole("button", { name: /^run$/i });
    await user.click(runButtons[0]);

    await waitFor(() =>
      expect(screen.getByText(/estimated skeletal age/i)).toBeInTheDocument(),
    );
    expect(screen.getAllByText(/high/i).length).toBeGreaterThan(0);
  });

  it("lets a new doctor create an account and reach the workbench", async () => {
    vi.stubGlobal("fetch", mockFetchSequence());
    const user = userEvent.setup();
    render(
      <AuthProvider>
        <App />
      </AuthProvider>,
    );

    // Switch to the Create account tab
    await user.click(screen.getByRole("tab", { name: /create account/i }));
    await user.type(screen.getByLabelText(/username/i), "dr.newman");
    await user.type(screen.getByLabelText(/password/i), "StrongPass!23");
    await user.click(screen.getByRole("button", { name: /create account/i }));

    // Lands on the workbench with patients loaded
    await waitFor(() =>
      expect(screen.getByText("Ava Thompson")).toBeInTheDocument(),
    );
    // Doctor sees the "Add patient" affordance
    expect(
      screen.getByRole("button", { name: /add patient/i }),
    ).toBeInTheDocument();
  });
});
