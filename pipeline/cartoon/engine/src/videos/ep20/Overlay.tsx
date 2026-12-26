// On-screen graphics timed to the narration: "DATO n" cards, flags, ruler, weight, stopwatch, counters, checks.
// Flat cartoon stickers (plum ink #241726, white sticker rim) that pop in on their word and pop out.
import React from "react";
import { AbsoluteFill, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { W } from "./story";

const INK = "#241726";
const FONT = "AnimalarioDisplay";

let fontHandle: number | null = null;
const useFont = () => {
  const [ok, setOk] = React.useState(false);
  React.useEffect(() => {
    const h = delayRender("font");
    fontHandle = h;
    const ff = new FontFace(FONT, `url(${staticFile("animalario/fonts/LuckiestGuy-Regular.ttf")})`);
    ff.load().then((f) => { (document.fonts as unknown as { add: (x: FontFace) => void }).add(f); setOk(true); continueRender(h); })
      .catch(() => { setOk(true); continueRender(h); });
  }, []);
  return ok;
};

// ---------------------------------------------------------------- pieces
const Txt: React.FC<{ x: number; y: number; size: number; children: React.ReactNode; fill?: string; anchor?: "middle" | "start" | "end"; sw?: number }> =
  ({ x, y, size, children, fill = "#fff", anchor = "middle", sw }) => (
    <text x={x} y={y} fontFamily={FONT} fontSize={size} textAnchor={anchor} fill={fill} stroke={INK} strokeWidth={sw ?? size * 0.14}
      strokeLinejoin="round" paintOrder="stroke" style={{ letterSpacing: size * 0.02 }}>{children}</text>
  );

const Star: React.FC<{ cx: number; cy: number; r: number; fill?: string }> = ({ cx, cy, r, fill = "#fff" }) => {
  const pts = Array.from({ length: 10 }, (_, i) => {
    const a = -Math.PI / 2 + (i * Math.PI) / 5, rr = i % 2 ? r * 0.45 : r;
    return `${cx + rr * Math.cos(a)},${cy + rr * Math.sin(a)}`;
  }).join(" ");
  return <polygon points={pts} fill={fill} />;
};

const FlagFrame: React.FC<{ w: number; h: number; wave: number; children: React.ReactNode; id: string }> = ({ w, h, wave, children, id }) => {
  // a gently waving cloth: the flag art is clipped to a wavy outline
  const n = 24, top: string[] = [], bot: string[] = [];
  for (let i = 0; i <= n; i++) {
    const x = (w * i) / n, dy = Math.sin(i / n * Math.PI * 2 + wave) * 9 * (i / n);
    top.push(`${x},${dy}`); bot.unshift(`${x},${h + dy}`);
  }
  const d = `M${top.join(" L")} L${bot.join(" L")} Z`;
  return (
    <g>
      <rect x={-34} y={-10} width={14} height={h + 230} rx={7} fill="#8b5a2b" stroke={INK} strokeWidth={8} />
      <circle cx={-27} cy={-16} r={14} fill="#ffcf3a" stroke={INK} strokeWidth={7} />
      <clipPath id={id}><path d={d} /></clipPath>
      <path d={d} fill="#fff" stroke="#fff" strokeWidth={26} strokeLinejoin="round" />
      <g clipPath={`url(#${id})`}>{children}</g>
      <path d={d} fill="none" stroke={INK} strokeWidth={9} strokeLinejoin="round" />
      {Array.from({ length: 6 }, (_, i) => (
        <path key={i} d={`M${(w / 6) * i + 20},0 l0,${h}`} stroke="#000" strokeOpacity={0.07 * (1 + Math.sin(wave + i * 1.3))} strokeWidth={w / 6} clipPath={`url(#${id})`} />
      ))}
    </g>
  );
};

const FLAG_W = 420, FLAG_H = 280;
const Venezuela: React.FC<{ wave: number }> = ({ wave }) => (
  <FlagFrame w={FLAG_W} h={FLAG_H} wave={wave} id="ve">
    <rect x={0} y={-20} width={FLAG_W} height={FLAG_H / 3 + 20} fill="#FCD116" />
    <rect x={0} y={FLAG_H / 3} width={FLAG_W} height={FLAG_H / 3} fill="#00247D" />
    <rect x={0} y={(2 * FLAG_H) / 3} width={FLAG_W} height={FLAG_H / 3 + 20} fill="#CF142B" />
    {Array.from({ length: 8 }, (_, i) => {
      const a = Math.PI * (0.82 - (i / 7) * 0.64);
      return <Star key={i} cx={FLAG_W / 2 + 92 * Math.cos(a)} cy={FLAG_H * 0.64 - 74 * Math.sin(a)} r={12} />;
    })}
  </FlagFrame>
);
const Japan: React.FC<{ wave: number }> = ({ wave }) => (
  <FlagFrame w={FLAG_W} h={FLAG_H} wave={wave} id="jp">
    <rect x={0} y={-20} width={FLAG_W} height={FLAG_H + 40} fill="#fff" />
    <circle cx={FLAG_W / 2} cy={FLAG_H / 2} r={FLAG_H * 0.3} fill="#BC002D" />
  </FlagFrame>
);
const Key: React.FC<{ fill: string; rot: number }> = ({ fill, rot }) => (
  <g transform={`translate(${FLAG_W * 0.75},${FLAG_H * 0.5}) rotate(${rot})`}>
    <rect x={-6} y={-70} width={12} height={110} fill={fill} stroke={INK} strokeWidth={4} />
    <circle cx={0} cy={50} r={20} fill="none" stroke={fill} strokeWidth={10} />
    <rect x={6} y={-70} width={22} height={12} fill={fill} stroke={INK} strokeWidth={3} />
    <rect x={6} y={-50} width={16} height={10} fill={fill} stroke={INK} strokeWidth={3} />
  </g>
);
const Vatican: React.FC<{ wave: number }> = ({ wave }) => (
  <FlagFrame w={FLAG_W} h={FLAG_H} wave={wave} id="va">
    <rect x={-10} y={-20} width={FLAG_W / 2 + 10} height={FLAG_H + 40} fill="#FFE000" />
    <rect x={FLAG_W / 2} y={-20} width={FLAG_W / 2 + 10} height={FLAG_H + 40} fill="#fff" />
    <Key fill="#d9a400" rot={35} />
    <Key fill="#c9c9c9" rot={-35} />
    <path d={`M${FLAG_W * 0.75 - 26},${FLAG_H * 0.18} q26,-34 52,0 l-6,22 h-40 Z`} fill="#d9a400" stroke={INK} strokeWidth={4} />
  </FlagFrame>
);

const Ruler: React.FC<{ grow: number }> = ({ grow }) => {
  const L = 760;
  return (
    <g>
      <g transform={`scale(${grow},1)`}>
        <rect x={0} y={0} width={L} height={96} rx={14} fill="#ffd84a" stroke={INK} strokeWidth={9} />
        {Array.from({ length: 27 }, (_, i) => (
          <rect key={i} x={18 + i * ((L - 36) / 26)} y={0} width={6} height={i % 2 ? 26 : 46} fill={INK} />
        ))}
        <path d="M0,150 L0,120 M0,135 H760 M760,120 L760,150" stroke={INK} strokeWidth={8} fill="none" />
      </g>
      <Txt x={L / 2} y={-30} size={110} fill="#ffd84a">1,30 m</Txt>
    </g>
  );
};

const Weight: React.FC<{ label: string }> = ({ label }) => (
  <g>
    <path d="M90,40 q60,-90 120,0" fill="none" stroke={INK} strokeWidth={34} strokeLinecap="round" />
    <path d="M90,40 q60,-90 120,0" fill="none" stroke="#6c6f7a" strokeWidth={20} strokeLinecap="round" />
    <path d="M40,40 H260 L300,250 H0 Z" fill="#6c6f7a" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
    <path d="M60,60 H120 L100,230 H30 Z" fill="#fff" opacity={0.16} />
    <Txt x={150} y={190} size={100}>{label}</Txt>
  </g>
);

const Stopwatch: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <rect x={130} y={-40} width={40} height={40} fill="#e9e9ee" stroke={INK} strokeWidth={8} />
    <rect x={110} y={-62} width={80} height={30} rx={10} fill="#ff6b3d" stroke={INK} strokeWidth={8} />
    <circle cx={150} cy={140} r={140} fill="#fff" stroke={INK} strokeWidth={12} />
    <circle cx={150} cy={140} r={112} fill="#e6f7ff" />
    <path d={`M150,140 L${150 + 96 * Math.sin(t)},${140 - 96 * Math.cos(t)}`} stroke="#ff3b3b" strokeWidth={10} strokeLinecap="round" />
    <circle cx={150} cy={140} r={14} fill={INK} />
    <Txt x={150} y={380} size={110} fill="#7fe3ff">5 MIN</Txt>
  </g>
);

const Check: React.FC = () => (
  <g>
    <circle cx={150} cy={150} r={150} fill="#3fd26b" stroke={INK} strokeWidth={12} />
    <path d="M70,155 L130,215 L235,95" fill="none" stroke="#fff" strokeWidth={34} strokeLinecap="round" strokeLinejoin="round" />
    <path d="M70,155 L130,215 L235,95" fill="none" stroke={INK} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" opacity={0.0} />
  </g>
);

const Drumstick: React.FC = () => (
  <g>
    <path d="M60,170 C10,120 40,30 130,30 C220,30 250,120 190,170 C160,195 140,200 120,215 L95,250 L70,232 L82,200 C80,190 72,182 60,170 Z" fill="#c8743a" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
    <circle cx={92} cy={262} r={20} fill="#fff6e6" stroke={INK} strokeWidth={8} />
    <circle cx={60} cy={248} r={20} fill="#fff6e6" stroke={INK} strokeWidth={8} />
  </g>
);
const Ban: React.FC = () => (
  <g>
    <g transform="translate(40,20)"><Drumstick /></g>
    <circle cx={180} cy={160} r={165} fill="none" stroke={INK} strokeWidth={50} />
    <circle cx={180} cy={160} r={165} fill="none" stroke="#e8262b" strokeWidth={34} />
    <path d="M63,43 L297,277" stroke={INK} strokeWidth={50} />
    <path d="M63,43 L297,277" stroke="#e8262b" strokeWidth={34} />
  </g>
);

const Fish: React.FC<{ w?: number }> = () => (
  <g>
    <path d="M250,110 L330,50 L330,170 Z" fill="#5fb7ff" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
    <ellipse cx={150} cy={110} rx={130} ry={80} fill="#7fd0ff" stroke={INK} strokeWidth={10} />
    <path d="M60,130 q80,40 170,0" fill="#fff" opacity={0.5} />
    <circle cx={80} cy={95} r={14} fill={INK} />
  </g>
);


// ---------------------------------------------------------------- extra icons
const Pill: React.FC<{ x: number; y: number; w: number; text: string; fill: string; size?: number }> = ({ x, y, w, text, fill, size = 70 }) => (
  <g transform={`translate(${x},${y})`}>
    <rect x={-w / 2} y={-55} width={w} height={110} rx={55} fill={fill} stroke={INK} strokeWidth={10} />
    <Txt x={0} y={size * 0.36} size={size}>{text}</Txt>
  </g>
);
const Trophy: React.FC = () => (
  <g>
    <path d="M70,40 H230 V110 C230,190 190,215 150,215 C110,215 70,190 70,110 Z" fill="#ffcf3a" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
    <path d="M70,70 C20,70 20,140 80,150 M230,70 C280,70 280,140 220,150" fill="none" stroke={INK} strokeWidth={14} />
    <path d="M70,70 C20,70 20,140 80,150 M230,70 C280,70 280,140 220,150" fill="none" stroke="#ffcf3a" strokeWidth={6} />
    <rect x={125} y={212} width={50} height={40} fill="#ffcf3a" stroke={INK} strokeWidth={8} />
    <rect x={85} y={250} width={130} height={36} rx={8} fill="#8b5a2b" stroke={INK} strokeWidth={8} />
    <Txt x={150} y={150} size={90} fill="#ff6b3d">#1</Txt>
  </g>
);
const Drop: React.FC = () => (
  <g>
    <path d="M150,10 C150,10 50,140 50,200 A100,100 0 0 0 250,200 C250,140 150,10 150,10 Z" fill="#3fb5ff" stroke={INK} strokeWidth={10} />
    <path d="M95,200 a55,55 0 0 0 40,55" fill="none" stroke="#fff" strokeWidth={14} strokeLinecap="round" opacity={0.7} />
  </g>
);
const Zzz: React.FC<{ t: number }> = ({ t }) => (
  <g>{[0, 1, 2].map((i) => {
    const u = (t * 0.9 + i / 3) % 1;
    return <g key={i} opacity={Math.sin(u * Math.PI)} transform={`translate(${60 + i * 80 + u * 40},${260 - u * 220})`}><Txt x={0} y={0} size={70 + i * 25} fill="#bfe6ff">Z</Txt></g>;
  })}</g>
);
const Poop: React.FC = () => (
  <g>
    <path d="M40,230 C10,230 10,180 50,175 C30,140 70,115 95,120 C85,85 120,60 150,70 C160,40 200,50 190,85 C225,90 230,125 205,140 C245,145 245,195 215,200 C250,210 245,240 210,240 Z" fill="#8a5a3a" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
    <circle cx={110} cy={185} r={13} fill="#fff" stroke={INK} strokeWidth={5} /><circle cx={160} cy={185} r={13} fill="#fff" stroke={INK} strokeWidth={5} />
    <circle cx={112} cy={188} r={5} fill={INK} /><circle cx={162} cy={188} r={5} fill={INK} />
    <path d="M115,212 q22,16 44,0" fill="none" stroke={INK} strokeWidth={6} strokeLinecap="round" />
  </g>
);
const Sun: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${t * 40} 150 130)`}>
    {Array.from({ length: 10 }, (_, i) => <rect key={i} x={142} y={-5} width={16} height={50} rx={8} fill="#ffb43a" stroke={INK} strokeWidth={5} transform={`rotate(${i * 36} 150 130)`} />)}
    <circle cx={150} cy={130} r={78} fill="#ffd84a" stroke={INK} strokeWidth={10} />
  </g>
);
const Chair: React.FC = () => (
  <g fill="#c8743a" stroke={INK} strokeWidth={10} strokeLinejoin="round">
    <rect x={70} y={20} width={30} height={250} rx={6} /><rect x={200} y={140} width={30} height={130} rx={6} />
    <rect x={70} y={30} width={130} height={30} rx={6} /><rect x={70} y={85} width={130} height={22} rx={6} />
    <rect x={60} y={130} width={190} height={34} rx={8} /><rect x={100} y={164} width={26} height={106} rx={6} />
  </g>
);
const Bug: React.FC = () => (
  <g>
    {[-1, 1].map((s) => [0, 1, 2].map((i) => <path key={`${s}${i}`} d={`M150,${130 + i * 30} l${s * 90},${-20 + i * 25}`} stroke={INK} strokeWidth={10} strokeLinecap="round" />))}
    <ellipse cx={150} cy={160} rx={70} ry={85} fill="#7a3b2e" stroke={INK} strokeWidth={10} />
    <circle cx={150} cy={75} r={34} fill="#5a2a22" stroke={INK} strokeWidth={10} />
    <path d="M40,40 L260,280 M260,40 L40,280" stroke={INK} strokeWidth={40} strokeLinecap="round" />
    <path d="M40,40 L260,280 M260,40 L40,280" stroke="#e8262b" strokeWidth={24} strokeLinecap="round" />
  </g>
);
const Heart: React.FC<{ x: number; y: number; s: number; fill?: string }> = ({ x, y, s, fill = "#ff5a7a" }) => (
  <path transform={`translate(${x},${y}) scale(${s})`} d="M0,30 C-50,-10 -25,-55 0,-28 C25,-55 50,-10 0,30 Z" fill={fill} stroke={INK} strokeWidth={8 / s} strokeLinejoin="round" />
);
const Hearts: React.FC<{ t: number }> = ({ t }) => (
  <g>{[0, 1, 2, 3].map((i) => <Heart key={i} x={60 + i * 75} y={180 - ((t * 120 + i * 40) % 140)} s={1.2 + 0.4 * (i % 2)} />)}</g>
);
const Onsen: React.FC<{ t: number }> = ({ t }) => (
  <g>
    {[0, 1, 2].map((i) => <path key={i} d={`M${100 + i * 50},150 c-25,-30 25,-50 0,-80 c-25,-30 25,-50 0,-80`} fill="none" stroke={INK} strokeWidth={22} strokeLinecap="round" transform={`translate(0,${Math.sin(t * 6 + i) * 6})`} />)}
    {[0, 1, 2].map((i) => <path key={i} d={`M${100 + i * 50},150 c-25,-30 25,-50 0,-80 c-25,-30 25,-50 0,-80`} fill="none" stroke="#ff5a5a" strokeWidth={10} strokeLinecap="round" transform={`translate(0,${Math.sin(t * 6 + i) * 6})`} />)}
    <path d="M40,170 a110,70 0 0 0 220,0" fill="#3fb5ff" stroke={INK} strokeWidth={10} />
    <path d="M40,170 H260" stroke={INK} strokeWidth={10} />
  </g>
);
const Yuzu: React.FC = () => (
  <g>
    <circle cx={150} cy={150} r={110} fill="#ffd21f" stroke={INK} strokeWidth={10} />
    {Array.from({ length: 14 }, (_, i) => <circle key={i} cx={150 + 70 * Math.cos(i * 2.3)} cy={150 + 70 * Math.sin(i * 1.7)} r={5} fill="#e0a800" />)}
    <path d="M150,42 q10,-30 50,-30 q-10,35 -50,30" fill="#4fc04f" stroke={INK} strokeWidth={8} />
    <path d="M95,110 a70,70 0 0 1 40,-35" fill="none" stroke="#fff" strokeWidth={14} strokeLinecap="round" opacity={0.7} />
  </g>
);
const Snow: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${t * 30} 150 150)`}>
    {[0, 60, 120].map((a) => <g key={a} transform={`rotate(${a} 150 150)`}>
      <path d="M150,30 V270 M150,70 l-30,-25 M150,70 l30,-25 M150,230 l-30,25 M150,230 l30,25" stroke={INK} strokeWidth={26} strokeLinecap="round" fill="none" />
      <path d="M150,30 V270 M150,70 l-30,-25 M150,70 l30,-25 M150,230 l-30,25 M150,230 l30,25" stroke="#bfe6ff" strokeWidth={12} strokeLinecap="round" fill="none" />
    </g>)}
  </g>
);
const Hourglass: React.FC<{ t: number }> = ({ t }) => {
  const k = Math.min(1, t / 1.2);
  return (
    <g transform={`rotate(${Math.sin(t * 3) * 6} 150 150)`}>
      <rect x={60} y={10} width={180} height={28} rx={8} fill="#8b5a2b" stroke={INK} strokeWidth={8} />
      <rect x={60} y={262} width={180} height={28} rx={8} fill="#8b5a2b" stroke={INK} strokeWidth={8} />
      <path d="M85,38 H215 C215,110 165,130 165,150 C165,170 215,190 215,262 H85 C85,190 135,170 135,150 C135,130 85,110 85,38 Z" fill="#e6f7ff" stroke={INK} strokeWidth={9} />
      <path d={`M${100 + 30 * k},${60 + 60 * k} H${200 - 30 * k} C175,120 152,140 150,150 C148,140 125,120 ${100 + 30 * k},${60 + 60 * k} Z`} fill="#ffcf3a" />
      <path d={`M100,252 H200 C200,${252 - 70 * k} 160,${252 - 80 * k} 150,${252 - 85 * k} C140,${252 - 80 * k} 100,${252 - 70 * k} 100,252 Z`} fill="#ffcf3a" />
    </g>
  );
};
const Checklist: React.FC<{ lf: number; marks: number[] }> = ({ lf, marks }) => (
  <g>
    <rect x={0} y={0} width={760} height={420} rx={30} fill="#fff6e0" stroke={INK} strokeWidth={12} />
    {["VIVE EN EL AGUA", "PATAS PALMEADAS", "SABE A PESCADO"].map((s, i) => {
      const on = lf >= marks[i], k = Math.min(1, Math.max(0, (lf - marks[i]) / 6));
      return <g key={i} transform={`translate(40,${70 + i * 125})`} opacity={on ? 1 : 0.25}>
        <rect x={0} y={-10} width={80} height={80} rx={14} fill="#fff" stroke={INK} strokeWidth={8} />
        {on ? <path d="M12,30 L35,55 L72,8" fill="none" stroke="#3fd26b" strokeWidth={16} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={120} strokeDashoffset={120 * (1 - k)} /> : null}
        <Txt x={110} y={58} size={68} anchor="start" fill={on ? "#fff" : "#ddd"}>{s}</Txt>
      </g>;
    })}
  </g>
);
const Calendar: React.FC = () => (
  <g>
    <rect x={20} y={40} width={280} height={250} rx={20} fill="#fff" stroke={INK} strokeWidth={10} />
    <path d="M20,60 a20,20 0 0 1 20,-20 H280 a20,20 0 0 1 20,20 V110 H20 Z" fill="#8a4fd6" stroke={INK} strokeWidth={10} />
    <rect x={80} y={15} width={22} height={55} rx={10} fill="#ddd" stroke={INK} strokeWidth={7} /><rect x={218} y={15} width={22} height={55} rx={10} fill="#ddd" stroke={INK} strokeWidth={7} />
  </g>
);
const DownArrow: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`translate(0,${Math.sin(t * 8) * 10})`}>
    <path d="M110,10 H190 V150 H250 L150,270 L50,150 H110 Z" fill="#e8262b" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
  </g>
);
const Shield: React.FC = () => (
  <g>
    <path d="M150,10 L270,50 C270,180 220,250 150,290 C80,250 30,180 30,50 Z" fill="#3fb5ff" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
    <path d="M90,150 L135,195 L215,105" fill="none" stroke="#fff" strokeWidth={28} strokeLinecap="round" strokeLinejoin="round" />
  </g>
);
const Bubble: React.FC = () => (
  <g>
    <path d="M30,30 H330 a25,25 0 0 1 25,25 V175 a25,25 0 0 1 -25,25 H120 L70,250 L80,200 H30 a25,25 0 0 1 -25,-25 V55 a25,25 0 0 1 25,-25 Z" fill="#fff" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
    {[0, 1, 2].map((i) => <circle key={i} cx={120 + i * 60} cy={115} r={18} fill={INK} />)}
  </g>
);


const EyeIcon: React.FC<{ t: number }> = ({ t }) => {
  const blink = (t % 2.2) > 2.05 ? 0.15 : 1;
  return (
    <g>
      <path d="M10,110 Q110,10 210,110 Q110,210 10,110 Z" fill="#fff" stroke={INK} strokeWidth={10} strokeLinejoin="round" transform={`translate(0,${110 * (1 - blink)}) scale(1,${blink})`} />
      {blink > 0.5 ? <g><circle cx={110} cy={110} r={46} fill="#7a4a24" stroke={INK} strokeWidth={8} /><circle cx={110} cy={110} r={22} fill={INK} /><circle cx={124} cy={96} r={9} fill="#fff" /></g> : null}
    </g>
  );
};
const EarIcon: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${Math.sin(t * 9) * 8} 110 190)`}>
    <path d="M110,200 C40,200 20,130 35,80 C50,30 90,15 110,15 C130,15 170,30 185,80 C200,130 180,200 110,200 Z" fill="#c8843f" stroke={INK} strokeWidth={10} />
    <path d="M110,170 C70,170 60,125 68,95 C76,62 95,50 110,50 C125,50 144,62 152,95 C160,125 150,170 110,170 Z" fill="#8a5326" />
  </g>
);
const NoseIcon: React.FC<{ t: number }> = ({ t }) => {
  const sn = 1 + 0.06 * Math.max(0, Math.sin(t * 14));
  return (
    <g transform={`translate(110,110) scale(${sn}) translate(-110,-110)`}>
      <rect x={15} y={40} width={190} height={140} rx={60} fill="#c8843f" stroke={INK} strokeWidth={10} />
      <path d="M55,110 q20,-30 40,0 q-20,25 -40,0 Z" fill={INK} />
      <path d="M125,110 q20,-30 40,0 q-20,25 -40,0 Z" fill={INK} />
      <path d="M45,70 q40,-20 80,-10" fill="none" stroke="#fff" strokeWidth={10} strokeLinecap="round" opacity={0.4} />
    </g>
  );
};

// ---------------------------------------------------------------- timeline
type Item = { at: number; dur: number; x: number; y: number; draw: (u: number, t: number) => React.ReactNode; vw: number; vh: number; scale?: number; tilt?: number };
const DATO = (n: number, at: number): Item => ({
  at, dur: 62, x: 540, y: 560, vw: 640, vh: 520, tilt: -4,
  draw: () => (
    <g>
      <Txt x={320} y={140} size={130} fill="#ffd84a">DATO</Txt>
      <circle cx={320} cy={330} r={150} fill="#ff6b3d" stroke={INK} strokeWidth={14} />
      <circle cx={320} cy={330} r={150} fill="none" stroke="#fff" strokeWidth={6} opacity={0.5} transform="scale(0.92) translate(28,29)" />
      <Txt x={320} y={410} size={230}>{String(n)}</Txt>
    </g>
  ),
});
const LABEL = (at: number, dur: number, text: string, fill = "#fff", size = 150, y = 600): Item => ({
  at, dur, x: 540, y, vw: 900, vh: 260, tilt: 3,
  draw: () => <Txt x={450} y={180} size={size} fill={fill}>{text}</Txt>,
});


// ---------------- ep20 icons ----------------
const UnionJack: React.FC<{ w: number; h: number }> = ({ w, h }) => (
  <g>
    <rect x={0} y={0} width={w} height={h} fill="#012169" />
    <path d={`M0,0 L${w},${h} M${w},0 L0,${h}`} stroke="#fff" strokeWidth={h * 0.2} />
    <path d={`M0,0 L${w},${h} M${w},0 L0,${h}`} stroke="#C8102E" strokeWidth={h * 0.07} />
    <path d={`M${w / 2},0 V${h} M0,${h / 2} H${w}`} stroke="#fff" strokeWidth={h * 0.33} />
    <path d={`M${w / 2},0 V${h} M0,${h / 2} H${w}`} stroke="#C8102E" strokeWidth={h * 0.2} />
  </g>
);
const NewZealand: React.FC<{ wave: number }> = ({ wave }) => (
  <FlagFrame w={FLAG_W} h={FLAG_H} wave={wave} id="nz">
    <rect x={0} y={-20} width={FLAG_W} height={FLAG_H + 40} fill="#012169" />
    <UnionJack w={FLAG_W / 2} h={FLAG_H / 2} />
    {[[315, 215, 20], [265, 120, 17], [355, 105, 15], [315, 50, 18]].map(([x, y, r], i) => <g key={i}><Star cx={x} cy={y} r={r + 5} fill="#fff" /><Star cx={x} cy={y} r={r} fill="#C8102E" /></g>)}
  </FlagFrame>
);
const Bermuda: React.FC<{ wave: number }> = ({ wave }) => (
  <FlagFrame w={FLAG_W} h={FLAG_H} wave={wave} id="bm">
    <rect x={0} y={-20} width={FLAG_W} height={FLAG_H + 40} fill="#CF142B" />
    <UnionJack w={FLAG_W / 2} h={FLAG_H / 2} />
    <path d="M270,70 H370 V160 Q370,215 320,235 Q270,215 270,160 Z" fill="#fff" stroke={INK} strokeWidth={4} />
    <path d="M270,175 H370 V185 Q362,218 320,235 Q278,218 270,185 Z" fill="#3a8a3a" />
    <path d="M292,150 q10,-40 34,-46 q22,6 20,30 q-8,6 -6,18 q-20,6 -48,-2 Z" fill="#CF142B" />
  </FlagFrame>
);
const Bone: React.FC = () => (
  <g>
    <g transform="rotate(-30 150 150)">
      <rect x={70} y={130} width={160} height={40} fill="#fff6e0" stroke={INK} strokeWidth={10} />
      {[[70, 125], [70, 175], [230, 125], [230, 175]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={30} fill="#fff6e0" stroke={INK} strokeWidth={10} />)}
      <rect x={72} y={136} width={156} height={28} fill="#fff6e0" />
    </g>
    <circle cx={150} cy={150} r={140} fill="none" stroke={INK} strokeWidth={44} />
    <circle cx={150} cy={150} r={140} fill="none" stroke="#e8262b" strokeWidth={28} />
    <path d="M51,51 L249,249" stroke={INK} strokeWidth={44} /><path d="M51,51 L249,249" stroke="#e8262b" strokeWidth={28} />
  </g>
);
const Beak: React.FC = () => (
  <g>
    <path d="M60,90 Q150,20 250,110 Q190,140 150,130 Q110,125 60,90 Z" fill="#3b2a2e" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
    <path d="M70,150 Q150,250 240,150 Q190,170 150,170 Q110,168 70,150 Z" fill="#4a3638" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
    <path d="M110,70 Q150,50 190,80" fill="none" stroke="#fff" strokeWidth={8} strokeLinecap="round" opacity={0.6} />
  </g>
);
const Face: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <circle cx={150} cy={150} r={120} fill="#ffe2c2" stroke={INK} strokeWidth={10} />
    <circle cx={110} cy={135} r={14} fill={INK} /><circle cx={190} cy={135} r={14} fill={INK} />
    <path d="M100,195 Q150,230 200,195" fill="none" stroke={INK} strokeWidth={10} strokeLinecap="round" />
    <path d="M60,70 Q150,0 240,70" fill="#6a4a30" stroke={INK} strokeWidth={10} />
    {[0, 1, 2, 3].map((i) => <path key={i} d={`M${20 + i * 3},${20 + i * 3} h40 M${20 + i * 3},${20 + i * 3} v40`} stroke="#3fd26b" strokeWidth={12} strokeLinecap="round" opacity={i === 0 ? 1 : 0} />)}
    <path d="M10,60 V10 H60 M240,10 H290 V60 M290,240 V290 H240 M60,290 H10 V240" fill="none" stroke="#3fd26b" strokeWidth={14} strokeLinecap="round" opacity={0.6 + 0.4 * Math.sin(t * 8)} />
  </g>
);
const Globe: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <circle cx={150} cy={150} r={130} fill="#3fb5ff" stroke={INK} strokeWidth={10} />
    <g transform={`translate(${((t * 60) % 120) - 60},0)`}>
      <path d="M60,90 q30,-30 70,-10 q10,30 -20,50 q-30,10 -50,-40 Z M150,160 q40,-20 70,10 q0,40 -40,60 q-30,-20 -30,-70 Z M200,70 q30,0 40,20 q-20,10 -40,-20 Z" fill="#3fd26b" stroke={INK} strokeWidth={6} />
    </g>
    <ellipse cx={150} cy={150} rx={60} ry={130} fill="none" stroke={INK} strokeWidth={5} opacity={0.4} />
    <path d="M20,150 H280" stroke={INK} strokeWidth={5} opacity={0.4} />
  </g>
);
const Door: React.FC<{ t: number }> = ({ t }) => {
  const k = Math.min(1, t * 2.5);
  return (
    <g>
      <rect x={70} y={20} width={160} height={260} rx={10} fill="#ffe7a0" stroke={INK} strokeWidth={10} />
      <path d={`M70,20 L${70 + 160 * (1 - 0.7 * k)},${20 + 20 * k} L${70 + 160 * (1 - 0.7 * k)},${280 - 20 * k} L70,280 Z`} fill="#b06a3a" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
      <circle cx={70 + 160 * (1 - 0.7 * k) - 22} cy={155} r={9} fill="#ffd84a" stroke={INK} strokeWidth={5} />
    </g>
  );
};
const Bandage: React.FC = () => (
  <g>
    <Heart x={150} y={160} s={3.4} fill="#ff5a7a" />
    <g transform="rotate(-35 150 150)"><rect x={60} y={125} width={180} height={56} rx={26} fill="#f7d7a8" stroke={INK} strokeWidth={9} /><rect x={120} y={125} width={60} height={56} fill="#fbe8c8" stroke={INK} strokeWidth={6} />
      {[0, 1, 2, 3].map((i) => <circle key={i} cx={134 + (i % 2) * 32} cy={142 + Math.floor(i / 2) * 22} r={4} fill="#c8a070" />)}</g>
  </g>
);
const Magnifier: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${Math.sin(t * 5) * 8} 150 150)`}>
    <path d="M190,190 L270,270" stroke={INK} strokeWidth={46} strokeLinecap="round" /><path d="M190,190 L270,270" stroke="#8a5a3a" strokeWidth={28} strokeLinecap="round" />
    <circle cx={125} cy={125} r={95} fill="#cfeeff" stroke={INK} strokeWidth={14} />
    <path d="M80,95 Q100,65 135,62" fill="none" stroke="#fff" strokeWidth={14} strokeLinecap="round" />
  </g>
);
const Question: React.FC = () => (
  <g><circle cx={150} cy={150} r={130} fill="#ffd84a" stroke={INK} strokeWidth={12} /><Txt x={150} y={225} size={220}>?</Txt></g>
);
const Waves: React.FC<{ t: number }> = ({ t }) => (
  <g>{[0, 1, 2].map((i) => <path key={i} d={`M10,${90 + i * 70} q35,-35 70,0 t70,0 t70,0 t70,0`} transform={`translate(${-((t * 60 + i * 20) % 70)},0)`} fill="none" stroke={INK} strokeWidth={30} strokeLinecap="round" />)}
    {[0, 1, 2].map((i) => <path key={"c" + i} d={`M10,${90 + i * 70} q35,-35 70,0 t70,0 t70,0 t70,0`} transform={`translate(${-((t * 60 + i * 20) % 70)},0)`} fill="none" stroke="#3fb5ff" strokeWidth={16} strokeLinecap="round" />)}</g>
);
const Eyes: React.FC<{ t: number }> = ({ t }) => (
  <g>{[90, 210].map((x, i) => <g key={i}><ellipse cx={x} cy={150} rx={56} ry={70} fill="#fff" stroke={INK} strokeWidth={10} /><circle cx={x + 18 * Math.sin(t * 3)} cy={160} r={24} fill={INK} /></g>)}</g>
);
const Calendar2: React.FC = () => (
  <g>
    <rect x={20} y={40} width={280} height={250} rx={20} fill="#fff" stroke={INK} strokeWidth={10} />
    <path d="M20,60 a20,20 0 0 1 20,-20 H280 a20,20 0 0 1 20,20 V110 H20 Z" fill="#e8262b" stroke={INK} strokeWidth={10} />
    <rect x={80} y={15} width={22} height={55} rx={10} fill="#ddd" stroke={INK} strokeWidth={7} /><rect x={218} y={15} width={22} height={55} rx={10} fill="#ddd" stroke={INK} strokeWidth={7} />
    <Txt x={160} y={225} size={110} fill="#ffd84a">2</Txt>
  </g>
);
const items = (): Item[] => {
  const L: Item[] = [];
  const fl = (at: number, Flag: React.FC<{ wave: number }>, name?: string) => L.push({
    at, dur: 72, x: 560, y: 560, vw: 560, vh: 560, tilt: -3,
    draw: (_u, t) => (
      <g transform="translate(90,90)">
        <Flag wave={t * 5} />
        {name ? <Txt x={FLAG_W / 2} y={FLAG_H + 150} size={92} fill="#fff">{name}</Txt> : null}
      </g>
    ),
  });
  const ic = (at: number, dur: number, vw: number, vh: number, draw: Item["draw"], extra: Partial<Item> = {}) => L.push({ at, dur, x: 540, y: 560, vw, vh, scale: 1.4, ...extra, draw });
  L.push(LABEL(10, 80, "HISTORIA REAL", "#ffd84a", 130));
  ic(W("nadie") - 3, 38, 300, 300, (_u, t) => <Eyes t={t} />);
  fl(W("zelanda") - 2, NewZealand, "NUEVA ZELANDA");
  L.push(LABEL(W("2014") - 2, 50, "2014", "#ffd84a", 210));
  L.push(LABEL(W("napier") - 2, 40, "NAPIER", "#fff", 140));
  ic(W("curaron") - 3, 40, 300, 300, () => <Bandage />);
  ic(W("curioso") - 3, 44, 300, 300, (_u, t) => <Magnifier t={t} />);
  L.push(LABEL(W("blotchy") - 2, 44, "BLOTCHY", "#ffd84a", 150));
  ic(W("anos") - 4, 50, 320, 300, () => <Calendar2 />);
  L.push({ at: W("sigueme") - 4, dur: 76, x: 540, y: 560, vw: 600, vh: 160, scale: 1.3, draw: (_u, t) => <g transform={`translate(300,80) scale(${1 + 0.05 * Math.sin(t * 9)})`}><Pill x={0} y={0} w={560} text="+ SÍGUEME" fill="#ff3b6b" size={88} /></g> });
  L.push(LABEL(W("2016") - 2, 50, "2016", "#ffd84a", 210));
  ic(W("puerta") - 4, 44, 300, 300, (_u, t) => <Door t={t} />);
  L.push(LABEL(W("reglas") - 6, 38, "¡¿QUÉ?!", "#ff5a3d", 170));
  L.push({ at: W("15") - 4, dur: 56, x: 540, y: 560, vw: 820, vh: 330, scale: 0.75, draw: (u) => <g transform="translate(30,150)"><g transform={`scale(${Math.min(1, u * 1.6)},1)`}><rect x={0} y={0} width={760} height={96} rx={14} fill="#ffd84a" stroke={INK} strokeWidth={9} />{Array.from({ length: 27 }, (_, i) => <rect key={i} x={18 + i * ((760 - 36) / 26)} y={0} width={6} height={i % 2 ? 26 : 46} fill={INK} />)}</g><Txt x={380} y={-30} size={110} fill="#ffd84a">15 CM</Txt></g> });
  L.push({ at: W("50") - 4, dur: 50, x: 540, y: 600, vw: 360, vh: 520, scale: 1.1, draw: (_u, t) => <g><DownArrow t={t} /><Txt x={150} y={420} size={130} fill="#ffd84a">50 M</Txt></g> });
  ic(W("mar", 2) - 3, 40, 340, 300, (_u, t) => <Waves t={t} />);
  ic(W("manana") - 3, 40, 300, 300, (_u, t) => <Sun t={t} />);
  ic(W("como") - 3, 40, 300, 300, () => <Question />);
  ic(W("huesos") - 4, 46, 300, 300, () => <Bone />);
  ic(W("pico") - 4, 50, 300, 300, () => <Beak />);
  ic(W("caras") - 4, 46, 300, 300, (_u, t) => <Face t={t} />);
  fl(W("bermudas") - 2, Bermuda, "BERMUDAS");
  L.push(LABEL(W("vecinos") - 4, 40, "¡A COMER!", "#ffd84a", 150));
  ic(W("mundo") - 4, 50, 300, 300, (_u, t) => <Globe t={t} />);
  ic(W("vigilarian") - 4, 46, 300, 300, (_u, t) => <Eyes t={t} />);
  L.push({ at: W("comentarios") - 2, dur: 28, x: 540, y: 820, vw: 360, vh: 260, scale: 1.2, draw: () => <Bubble /> });
  L.push({ at: W("sigueme", 2) - 2, dur: 4751 - W("sigueme", 2) + 2, x: 540, y: 780, vw: 600, vh: 160, scale: 1.3, draw: (_u, t) => <g transform={`translate(300,80) scale(${1 + 0.04 * Math.sin(t * 8)})`}><Pill x={0} y={0} w={560} text="+ SÍGUEME" fill="#ff3b6b" size={88} /></g> });
  return L;
};

export const Overlay: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ok = useFont();
  const L = React.useMemo(items, []);
  if (!ok) return null;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {L.filter((it) => f >= it.at && f < it.at + it.dur).map((it, i) => {
        const lf = f - it.at;
        const pin = spring({ frame: lf, fps, config: { damping: 9, stiffness: 180, mass: 0.6 } });
        const pout = interpolate(lf, [it.dur - 6, it.dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        const s = pin * pout * (it.scale ?? 1.18);
        const bob = Math.sin(lf / 9) * 6;
        const rot = (it.tilt ?? 0) * pout + Math.sin(lf / 13) * 1.5;
        return (
          <svg key={`${it.at}-${i}`} width={it.vw} height={it.vh} viewBox={`0 0 ${it.vw} ${it.vh}`}
            style={{ position: "absolute", left: it.x - it.vw / 2, top: it.y - it.vh / 2 + bob, overflow: "visible",
              transform: `scale(${s}) rotate(${rot}deg)`, transformOrigin: "50% 50%", filter: "drop-shadow(0px 10px 0px rgba(36,23,38,0.35))" }}>
            {it.draw(lf / it.dur, lf / fps)}
          </svg>
        );
      })}
    </AbsoluteFill>
  );
};
