interface Props {
  values: number[];
  width?: number;
  height?: number;
}

/** Minimal inline sparkline for a series of 0–1 values. */
export function Sparkline({ values, width = 120, height = 28 }: Props) {
  if (values.length === 0) return null;
  if (values.length === 1) {
    const y = height - values[0] * height;
    return (
      <svg width={width} height={height} aria-hidden>
        <circle cx={width / 2} cy={y} r={2.5} fill="currentColor" />
      </svg>
    );
  }
  const step = width / (values.length - 1);
  const points = values
    .map((v, i) => `${i * step},${height - Math.max(0, Math.min(1, v)) * height}`)
    .join(" ");
  return (
    <svg width={width} height={height} aria-hidden>
      <polyline
        points={points}
        fill="none"
        stroke="currentColor"
        strokeWidth={1.6}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}
