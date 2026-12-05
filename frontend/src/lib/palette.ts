/**
 * Palet kategorikal untuk chart.
 *
 * TODO(tahap 7): validasi palet light/dark dengan validator `dataviz` sebelum
 * dipakai. Nilai di bawah referensi ke token CSS agar tema tetap konsisten;
 * warna model harus stabil walaupun filter berubah (index by sorted model id).
 */

/** Warna kategorikal — placeholder sampai validasi dataviz selesai. */
export const CATEGORICAL: readonly string[] = [
  "var(--mb-accent)",
  "var(--mb-ok)",
  "var(--mb-warn)",
  "var(--mb-error)",
] as const;

/** Peta warna stabil per nama model (urut agar tidak berubah saat filter). */
export function modelColorMap(models: string[]): Map<string, string> {
  const unique = Array.from(new Set(models)).sort();
  const map = new Map<string, string>();
  unique.forEach((model, index) => {
    map.set(model, CATEGORICAL[index % CATEGORICAL.length] as string);
  });
  return map;
}
