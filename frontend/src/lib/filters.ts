/** Filter dan sort generik untuk tabel hasil. */

export type SortOrder = "asc" | "desc";

export interface SortState<T> {
  key: keyof T;
  order: SortOrder;
}

function compare(a: unknown, b: unknown): number {
  if (a === b) return 0;
  if (a === null || a === undefined) return -1;
  if (b === null || b === undefined) return 1;
  if (typeof a === "number" && typeof b === "number") return a - b;
  return String(a).localeCompare(String(b));
}

export function sortRows<T>(rows: T[], sort: SortState<T>): T[] {
  const factor = sort.order === "asc" ? 1 : -1;
  return [...rows].sort((a, b) => compare(a[sort.key], b[sort.key]) * factor);
}

export function filterByField<T>(rows: T[], key: keyof T, value: unknown): T[] {
  if (value === undefined || value === null || value === "") return rows;
  return rows.filter((row) => row[key] === value);
}

/** Pencarian teks bebas pada beberapa field. */
export function searchRows<T>(rows: T[], keys: (keyof T)[], term: string): T[] {
  const needle = term.trim().toLowerCase();
  if (!needle) return rows;
  return rows.filter((row) =>
    keys.some((key) => String(row[key] ?? "").toLowerCase().includes(needle)),
  );
}
