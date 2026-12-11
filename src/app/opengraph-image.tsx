import { ImageResponse } from "next/og";

// Link-preview image for chat apps and social sites. Latin text only: the
// default font bundled with next/og has no Thai glyphs.
export const runtime = "edge";
export const alt = "Dota 2 Dashboard";
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

export default function OpengraphImage() {
  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          padding: 80,
          background: "#000000",
          color: "#FFFFFF",
        }}
      >
        <div
          style={{
            display: "flex",
            width: 96,
            height: 96,
            borderRadius: 16,
            background: "#10A4C1",
            color: "#000000",
            fontSize: 44,
            fontWeight: 700,
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          D2
        </div>
        <div style={{ marginTop: 40, fontSize: 72, fontWeight: 700 }}>Dota 2 Dashboard</div>
        <div style={{ marginTop: 16, fontSize: 32, color: "#A3A3A3" }}>
          Your match stats, hero pool and coaching. Sign in with Steam.
        </div>
      </div>
    ),
    size,
  );
}
