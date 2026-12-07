const format = new Intl.NumberFormat("vi-VN");
const decimals = new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 2 });
const precision = new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 5 });

export function count(value: string | number | null | undefined) {
  return value === "" || value == null ? "NA" : format.format(Number(value));
}

export function amount(value: string | number | null | undefined) {
  return value === "" || value == null ? "NA" : decimals.format(Number(value));
}

export function coefficient(value: number | null | undefined) {
  return value == null ? "NA" : precision.format(value);
}

export function percent(value: string | number | null | undefined) {
  return value == null || value === "" ? "NA" : `${decimals.format(Number(value) * 100)}%`;
}

export function fileSize(bytes: number) {
  if (bytes < 1000) return `${count(bytes)} B`;
  return bytes < 1_000_000 ? `${amount(bytes / 1000)} KB` : `${amount(bytes / 1_000_000)} MB`;
}

export const category: Record<string, string> = {
  DAIRY: "Sữa", FRUIT: "Trái cây", MEAT: "Thịt", VEGETABLE: "Rau củ",
};
