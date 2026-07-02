import "@testing-library/jest-dom/vitest";

// jsdom doesn't implement sessionStorage robustly across versions; ensure it exists.
if (!("sessionStorage" in globalThis)) {
  const store = new Map<string, string>();
  Object.defineProperty(globalThis, "sessionStorage", {
    value: {
      getItem: (k: string) => store.get(k) ?? null,
      setItem: (k: string, v: string) => void store.set(k, v),
      removeItem: (k: string) => void store.delete(k),
      clear: () => store.clear(),
    },
  });
}
