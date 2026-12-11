"use client";

import Link from "next/link";
import {
  ComposedChart,
  Area,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
  ResponsiveContainer,
} from "recharts";
import { format } from "date-fns";
import { rankTierToName } from "@/lib/utils";
import { niceScale } from "@/lib/chart-scale";
import type { MmrSeriesRow } from "@/types/database";

interface MmrChartProps {
  data: MmrSeriesRow[];
}

export function MmrChart({ data }: MmrChartProps) {
  if (!data.length) {
    return (
      <div className="flex items-center justify-center h-32 text-text-muted text-sm">
        ยังไม่มีข้อมูล MMR
      </div>
    );
  }

  const chartData = data.map((d) => ({
    // Numeric time axis: one point per match, so a "dd/MM" category axis
    // printed the same day several times.
    ts: new Date(d.start_time).getTime(),
    date: format(new Date(d.start_time), "dd/MM"),
    rankTier: d.rank_tier,
    ma7: Number(d.ma7),
    isWin: d.is_win,
    rankName: rankTierToName(d.rank_tier),
  }));

  // Y axis follows the rank tiers actually reached (plus a little room).
  const yScale = niceScale(chartData.flatMap((d) => [d.rankTier, d.ma7]), {
    integer: true,
    minSpan: 2,
  });

  // Find rank-up moments (rank tier increased)
  const rankUpPoints = chartData
    .slice(1)
    .filter((d, i) => d.rankTier > chartData[i].rankTier)
    .map((d) => d.ts);

  return (
    <section aria-label="กราฟ MMR journey">
      <p className="section-title">MMR Journey</p>
      <div className="h-48">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={chartData} margin={{ top: 4, right: 8, left: 0, bottom: 0 }}>
            <defs>
              <linearGradient id="mmrArea" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#2563EB" stopOpacity={0.35} />
                <stop offset="100%" stopColor="#2563EB" stopOpacity={0.02} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#262626" vertical={false} />
            <XAxis
              dataKey="ts"
              type="number"
              scale="time"
              domain={["dataMin", "dataMax"]}
              tickFormatter={(v: number) => format(new Date(v), "dd/MM")}
              tick={{ fill: "#999999", fontSize: 11 }}
              axisLine={false}
              tickLine={false}
              minTickGap={32}
            />
            <YAxis
              domain={yScale.domain}
              ticks={yScale.ticks}
              // Wide enough for "Legend 4" / "Immortal" without clipping.
              width={76}
              tick={{ fill: "#999999", fontSize: 11 }}
              axisLine={false}
              tickLine={false}
              tickFormatter={(v) => rankTierToName(v)}
            />
            <Tooltip
              contentStyle={{
                background: "#141414",
                border: "1px solid #262626",
                borderRadius: "6px",
                fontSize: "12px",
                color: "#E6E6E6",
              }}
              labelFormatter={(v: number) => format(new Date(v), "dd/MM HH:mm")}
              formatter={(_: unknown, __: unknown, props: { payload?: { rankName?: string } }) => [
                props.payload?.rankName ?? "—",
                "Rank",
              ]}
            />

            {/* Rank-up vertical reference lines */}
            {rankUpPoints.map((date) => (
              <ReferenceLine
                key={date}
                x={date}
                ifOverflow="extendDomain"
                stroke="#2ACB4F"
                strokeDasharray="4 2"
                strokeOpacity={0.6}
              />
            ))}

            {/* MA7 trend as a filled area */}
            <Area
              type="monotone"
              dataKey="ma7"
              stroke="#60A5FA"
              strokeWidth={2}
              fill="url(#mmrArea)"
              dot={false}
              activeDot={false}
              name="MA(7)"
              aria-hidden
            />

            {/* Raw rank tier */}
            <Line
              type="stepAfter"
              dataKey="rankTier"
              stroke="#60A5FA"
              strokeOpacity={0.3}
              strokeWidth={1}
              dot={(props: { cx: number; cy: number; payload: { isWin: boolean } }) => {
                const { cx, cy, payload } = props;
                return (
                  <circle
                    key={`dot-${cx}-${cy}`}
                    cx={cx}
                    cy={cy}
                    r={3}
                    fill={payload.isWin ? "#2ACB4F" : "#EC041F"}
                    stroke="none"
                  />
                );
              }}
              name="Rank Tier"
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>

      {/* Accessible data table */}
      <table className="sr-only">
        <caption>MMR Journey — Rank tier per match</caption>
        <thead>
          <tr>
            <th scope="col">วันที่</th>
            <th scope="col">Rank</th>
            <th scope="col">ผล</th>
          </tr>
        </thead>
        <tbody>
          {chartData.map((d, i) => (
            <tr key={i}>
              <td>{d.date}</td>
              <td>{d.rankName}</td>
              <td>{d.isWin ? "ชนะ" : "แพ้"}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <Link
        href="/progress"
        className="mt-3 inline-flex items-center gap-1.5 text-xs text-accent-teal hover:underline"
      >
        ดูพัฒนาการเพิ่มเติม →
      </Link>
    </section>
  );
}
