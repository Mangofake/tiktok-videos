// Cinematic overlay effects for cartoon episodes (drawn above the 3D canvas, below the stickers/captions):
//   bars   : letterbox bars that slide in for "movie" moments (intro, dato title cards, the big reveal)
//   impacts: radial speed-line burst + 2-frame flash on impact words (pair them with story KICKS)
//   leak   : warm light leak drifting in a corner (golden shots)
//   motes  : floating dust/pollen motes catching the light (always, subtle)
//   whip   : horizontal streaks during whip pans (pair with cine.ts whipBlur)
//   vignette: soft, always on
import React from "react";
import { AbsoluteFill } from "remotion";

export type CineSpec = { bars?: [number, number][]; impacts?: number[]; leak?: (f: number) => number; whip?: (f: number) => number; motes?: number };
const W = 1080, H = 1920;
const rnd = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

export const CineFX: React.FC<{ f: number; spec: CineSpec }> = ({ f, spec }) => {
  // letterbox
  let bar = 0;
  for (const [a, b] of spec.bars ?? []) {
    if (f >= a - 8 && f < b + 8) bar = Math.max(bar, Math.min(1, (f - (a - 8)) / 8, (b + 8 - f) / 8));
  }
  const bh = 190 * (bar * bar * (3 - 2 * bar));
  // impacts
  const burst: React.ReactNode[] = [];
  let flash = 0;
  for (const f0 of spec.impacts ?? []) {
    const n = f - f0;
    if (n >= 0 && n < 12) {
      const k = n / 12;
      if (n < 2) flash = Math.max(flash, n === 0 ? 0.55 : 0.25);
      for (let i = 0; i < 36; i++) {
        const a = (i / 36) * Math.PI * 2 + rnd(i + f0) * 0.15, r0 = 380 + 420 * k + rnd(i * 3) * 120, r1 = r0 + 260 + rnd(i * 7) * 220;
        const w = (10 + rnd(i * 5) * 14) * (1 - k);
        burst.push(<line key={`${f0}-${i}`} x1={W / 2 + r0 * Math.cos(a)} y1={H / 2 + r0 * Math.sin(a)} x2={W / 2 + r1 * Math.cos(a)} y2={H / 2 + r1 * Math.sin(a)}
          stroke="white" strokeOpacity={0.85 * (1 - k)} strokeWidth={w} strokeLinecap="round" />);
      }
    }
  }
  // motes
  const motes: React.ReactNode[] = [];
  for (let i = 0; i < (spec.motes ?? 26); i++) {
    const sp = 0.4 + rnd(i) * 0.8, x = (rnd(i * 2) * W + Math.sin(f / 40 + i) * 30 + f * sp * 0.6) % W, y = (rnd(i * 3) * H - f * sp * 0.9 + H * 10) % H;
    const r = 2 + rnd(i * 4) * 4, o = 0.25 + 0.35 * (0.5 + 0.5 * Math.sin(f / 15 + i));
    motes.push(<circle key={i} cx={x} cy={y} r={r} fill="#fff8e0" opacity={o} />);
  }
  const leak = spec.leak ? spec.leak(f) : 0;
  const whip = spec.whip ? spec.whip(f) : 0;
  const streaks: React.ReactNode[] = [];
  if (whip > 0.05) for (let i = 0; i < 22; i++) {
    const y = rnd(i * 9 + Math.floor(f / 2)) * H, len = 300 + rnd(i * 11) * 700, x = rnd(i * 13 + f) * W - len / 2;
    streaks.push(<rect key={i} x={x} y={y} width={len} height={3 + rnd(i) * 6} fill="white" opacity={0.35 * whip} rx={3} />);
  }
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <radialGradient id="vig" cx="50%" cy="50%" r="75%"><stop offset="55%" stopColor="#000" stopOpacity="0" /><stop offset="100%" stopColor="#0b0610" stopOpacity="0.42" /></radialGradient>
          <radialGradient id="leak" cx="90%" cy="8%" r="70%"><stop offset="0%" stopColor="#ffb45a" stopOpacity="0.55" /><stop offset="60%" stopColor="#ff7a3a" stopOpacity="0.12" /><stop offset="100%" stopColor="#ff7a3a" stopOpacity="0" /></radialGradient>
        </defs>
        {motes}
        {leak > 0 && <rect x={0} y={0} width={W} height={H} fill="url(#leak)" opacity={leak * (0.75 + 0.25 * Math.sin(f / 23))} style={{ mixBlendMode: "screen" }} />}
        <rect x={0} y={0} width={W} height={H} fill="url(#vig)" />
        {streaks}
        {burst}
        {bh > 0.5 && <><rect x={0} y={0} width={W} height={bh} fill="#07050a" /><rect x={0} y={H - bh} width={W} height={bh} fill="#07050a" /></>}
      </svg>
      {flash > 0 && <AbsoluteFill style={{ background: "white", opacity: flash }} />}
    </AbsoluteFill>
  );
};
