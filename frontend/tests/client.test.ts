import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { login, register, createPatient, runModule, ApiError } from "../src/api/client";

describe("api client", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("login posts form-encoded credentials and returns token", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        access_token: "abc",
        token_type: "bearer",
        role: "doctor",
        username: "dr.house",
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const result = await login("dr.house", "pw");
    expect(result.access_token).toBe("abc");

    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toContain("/api/auth/login");
    expect(init.headers["Content-Type"]).toBe(
      "application/x-www-form-urlencoded",
    );
    expect(String(init.body)).toContain("username=dr.house");
  });

  it("register posts JSON with role and returns token", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        access_token: "new",
        token_type: "bearer",
        role: "doctor",
        username: "dr.newman",
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const result = await register("dr.newman", "StrongPass!23", "doctor");
    expect(result.username).toBe("dr.newman");

    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toContain("/api/auth/register");
    const body = JSON.parse(init.body);
    expect(body).toMatchObject({ username: "dr.newman", role: "doctor" });
  });

  it("createPatient sends bearer token and patient body", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        id: "p-100",
        name: "Mia",
        sex: "female",
        birth_date: "2022-01-10",
        mrn: "SYN-9001",
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const res = await createPatient("tok", {
      name: "Mia",
      sex: "female",
      birth_date: "2022-01-10",
      mrn: "SYN-9001",
    });
    expect(res.id).toBe("p-100");

    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toContain("/api/patients");
    expect(init.headers.Authorization).toBe("Bearer tok");
    expect(JSON.parse(init.body).name).toBe("Mia");
  });

  it("throws ApiError with detail on non-ok response", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        status: 401,
        statusText: "Unauthorized",
        json: async () => ({ detail: "Incorrect username or password" }),
      }),
    );

    await expect(login("x", "y")).rejects.toMatchObject({
      status: 401,
      message: "Incorrect username or password",
    });
    await expect(login("x", "y")).rejects.toBeInstanceOf(ApiError);
  });

  it("runModule sends bearer token and JSON body", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        module: "bone_age",
        patient_id: "p-001",
        label: "x",
        confidence: 0.8,
        explanation: "e",
        severity: "high",
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const res = await runModule("tok", "bone_age", "p-001", { growth_index: 0.8 });
    expect(res.severity).toBe("high");

    const [, init] = fetchMock.mock.calls[0];
    expect(init.headers.Authorization).toBe("Bearer tok");
    expect(JSON.parse(init.body).patient_id).toBe("p-001");
  });
});
