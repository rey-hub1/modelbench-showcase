/** Uji kontrak tipe bersama: nilai default dan enum harus cocok dengan backend. */

import { describe, expect, it } from "vitest";

import { DEFAULT_MODEL, RETRYABLE_STATUSES, SCHEMA_VERSION } from "./types";

describe("shared API contract", () => {
  it("memakai schema_version 1", () => {
    expect(SCHEMA_VERSION).toBe(1);
  });

  it("memakai combo main1 sebagai default model", () => {
    expect(DEFAULT_MODEL).toBe("main1");
  });

  it("hanya menandai status yang layak retry", () => {
    expect(RETRYABLE_STATUSES).toContain("connect_error");
    expect(RETRYABLE_STATUSES).toContain("rate_limited");
    expect(RETRYABLE_STATUSES).toContain("http_5xx");
    expect(RETRYABLE_STATUSES).not.toContain("http_4xx");
    expect(RETRYABLE_STATUSES).not.toContain("cancelled");
  });
});
