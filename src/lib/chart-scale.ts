// Axis scaling that follows the data instead of a fixed range.
//
// Recharts' default numeric domain starts at 0, which squashes series that
// live far from zero (rank tiers 50–60, GPM 450–700) into a flat line, and a
// fixed domain like [40, 60] gets stretched by outliers into odd ticks
// ("34.6667"). niceScale() pads the data's own min/max and snaps both ends
// and the ticks to round steps (1, 2, 2.5, 5 × 10^n).

export interface NiceScale {
  domain: [number, number];
  ticks: number[];
}

export function niceScale(
  values: Array<number | null | undefined>,
  opts: {
    /** Extra room above/below the data, as a share of its span. */
    pad?: number;
    /** Smallest span to show, so a flat series is not blown up. */
    minSpan?: number;
    /** Roughly how many gaps between ticks. */
    tickCount?: number;
    /** Hard limits, e.g. [0, 100] for percentages. */
    clamp?: [number, number];
    /** Values that must stay on screen, e.g. 0 for a reference line. */
    include?: number[];
    /** Ticks on whole numbers only (rank tiers). */
    integer?: boolean;
  } = {},
): NiceScale {
  const { pad = 0.1, minSpan = 1, tickCount = 4, clamp, include = [], integer = false } = opts;
  const nums = [...values, ...include].filter(
    (v): v is number => typeof v === "number" && Number.isFinite(v),
  );
  if (nums.length === 0) return { domain: [0, 1], ticks: [0, 1] };

  let lo = Math.min(...nums);
  let hi = Math.max(...nums);
  if (hi - lo < minSpan) {
    const mid = (lo + hi) / 2;
    lo = mid - minSpan / 2;
    hi = mid + minSpan / 2;
  }
  const span = hi - lo;
  lo -= span * pad;
  hi += span * pad;

  const raw = (hi - lo) / tickCount;
  const mag = 10 ** Math.floor(Math.log10(raw));
  let step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => s >= raw) ?? 10 * mag;
  if (integer) step = Math.max(1, Math.round(step));

  lo = Math.floor(lo / step) * step;
  hi = Math.ceil(hi / step) * step;
  if (clamp) {
    lo = Math.max(lo, clamp[0]);
    hi = Math.min(hi, clamp[1]);
  }

  const ticks: number[] = [];
  for (let t = lo; t <= hi + step / 1e6; t += step) ticks.push(Number(t.toFixed(6)));
  return { domain: [lo, hi], ticks };
}
