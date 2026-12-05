import { describe, expect, it } from "vitest";

import { formatMs, formatPercent, formatTps } from "./format";

describe("format helpers", () => {
  it("menampilkan placeholder untuk nilai kosong", () => {
    expect(formatMs(null)).toBe("—");
    expect(formatTps(undefined)).toBe("—");
    expect(formatPercent(null)).toBe("—");
  });

  it("memformat milidetik dan detik", () => {
    expect(formatMs(250)).toBe("250.0 ms");
    expect(formatMs(1500)).toBe("1.50 s");
  });

  it("memformat throughput dan persentase", () => {
    expect(formatTps(42.5)).toBe("42.5 tok/s");
    expect(formatPercent(0.987)).toBe("98.7%");
  });
});
