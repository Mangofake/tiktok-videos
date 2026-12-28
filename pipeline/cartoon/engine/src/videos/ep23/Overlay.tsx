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
const Brazil: React.FC<{ wave: number }> = ({ wave }) => (
  <FlagFrame w={FLAG_W} h={FLAG_H} wave={wave} id="br">
    <rect x={0} y={-20} width={FLAG_W} height={FLAG_H + 40} fill="#009C3B" />
    <polygon points={`${FLAG_W / 2},${FLAG_H * 0.1} ${FLAG_W * 0.92},${FLAG_H / 2} ${FLAG_W / 2},${FLAG_H * 0.9} ${FLAG_W * 0.08},${FLAG_H / 2}`} fill="#FFDF00" />
    <circle cx={FLAG_W / 2} cy={FLAG_H / 2} r={FLAG_H * 0.25} fill="#002776" />
    <clipPath id="brc"><circle cx={FLAG_W / 2} cy={FLAG_H / 2} r={FLAG_H * 0.25} /></clipPath>
    <path d={`M${FLAG_W / 2 - 90},${FLAG_H / 2 - 4} Q${FLAG_W / 2},${FLAG_H / 2 - 40} ${FLAG_W / 2 + 90},${FLAG_H / 2 + 22}`} stroke="#fff" strokeWidth={13} fill="none" clipPath="url(#brc)" />
    {[[-30, 25], [0, 38], [28, 22], [-12, 52], [40, 44], [14, 10], [-44, 44]].map(([dx, dy], i) => <circle key={i} cx={FLAG_W / 2 + dx} cy={FLAG_H / 2 + dy - 6} r={4} fill="#fff" />)}
  </FlagFrame>
);
const China: React.FC<{ wave: number }> = ({ wave }) => (
  <FlagFrame w={FLAG_W} h={FLAG_H} wave={wave} id="cn">
    <rect x={0} y={-20} width={FLAG_W} height={FLAG_H + 40} fill="#EE1C25" />
    <Star cx={FLAG_W * 0.17} cy={FLAG_H * 0.27} r={FLAG_H * 0.16} fill="#FFDE00" />
    {[[0.33, 0.1, 20], [0.4, 0.2, -10], [0.4, 0.35, 0], [0.33, 0.45, 20]].map(([x, y], i) => <Star key={i} cx={FLAG_W * x} cy={FLAG_H * y} r={FLAG_H * 0.055} fill="#FFDE00" />)}
  </FlagFrame>
);
const Japan: React.FC<{ wave: number }> = ({ wave }) => (
  <FlagFrame w={FLAG_W} h={FLAG_H} wave={wave} id="jp">
    <rect x={0} y={-20} width={FLAG_W} height={FLAG_H + 40} fill="#fff" />
    <circle cx={FLAG_W / 2} cy={FLAG_H / 2} r={FLAG_H * 0.3} fill="#BC002D" />
  </FlagFrame>
);
const Ruler: React.FC<{ grow: number; label: string }> = ({ grow, label }) => {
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
      <Txt x={L / 2} y={-30} size={110} fill="#ffd84a">{label}</Txt>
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

const Stopwatch: React.FC<{ t: number; label: string }> = ({ t, label }) => (
  <g>
    <rect x={130} y={-40} width={40} height={40} fill="#e9e9ee" stroke={INK} strokeWidth={8} />
    <rect x={110} y={-62} width={80} height={30} rx={10} fill="#ff6b3d" stroke={INK} strokeWidth={8} />
    <circle cx={150} cy={140} r={140} fill="#fff" stroke={INK} strokeWidth={12} />
    <circle cx={150} cy={140} r={112} fill="#e6f7ff" />
    <path d={`M150,140 L${150 + 96 * Math.sin(t)},${140 - 96 * Math.cos(t)}`} stroke="#ff3b3b" strokeWidth={10} strokeLinecap="round" />
    <circle cx={150} cy={140} r={14} fill={INK} />
    <Txt x={150} y={380} size={96} fill="#7fe3ff">{label}</Txt>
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

// ---------------------------------------------------------------- tapir icons
const TrunkIcon: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${Math.sin(t * 6) * 6} 60 150)`}>
    <path d="M20,150 C60,110 140,120 190,160 C230,190 250,240 230,270" fill="none" stroke={INK} strokeWidth={70} strokeLinecap="round" />
    <path d="M20,150 C60,110 140,120 190,160 C230,190 250,240 230,270" fill="none" stroke="#7a6460" strokeWidth={50} strokeLinecap="round" />
    <ellipse cx={230} cy={272} rx={28} ry={20} fill="#5a4848" stroke={INK} strokeWidth={8} /><circle cx={238} cy={272} r={7} fill={INK} />
  </g>
);
const Ammonite: React.FC<{ t: number }> = ({ t }) => {
  const pts: string[] = [];
  for (let i = 0; i <= 120; i++) { const a = i * 0.11, r = 8 + i * 1.05; pts.push(`${150 + r * Math.cos(a)},${150 + r * Math.sin(a)}`); }
  return (
    <g transform={`rotate(${t * 20} 150 150)`}>
      <circle cx={150} cy={150} r={135} fill="#e3c48f" stroke={INK} strokeWidth={12} />
      <polyline points={pts.join(" ")} fill="none" stroke="#8b5a2b" strokeWidth={12} strokeLinecap="round" />
    </g>
  );
};
const LipsIcon: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`translate(110,110) scale(${1 + 0.05 * Math.sin(t * 10)}) translate(-110,-110)`}>
    <path d="M15,110 C50,50 90,70 110,85 C130,70 170,50 205,110 C170,170 50,170 15,110 Z" fill="#c76b6b" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
    <path d="M25,110 Q110,125 195,110" fill="none" stroke={INK} strokeWidth={8} />
  </g>
);
const NoseIcon2: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`translate(110,110) scale(${1 + 0.06 * Math.max(0, Math.sin(t * 14))}) translate(-110,-110)`}>
    <rect x={25} y={40} width={170} height={140} rx={60} fill="#7a6460" stroke={INK} strokeWidth={10} />
    <path d="M60,110 q20,-30 40,0 q-20,25 -40,0 Z" fill={INK} /><path d="M120,110 q20,-30 40,0 q-20,25 -40,0 Z" fill={INK} />
  </g>
);
const Hand: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${Math.sin(t * 8) * 10} 150 260)`}>
    <path d="M90,270 L80,150 C78,120 110,120 112,150 L115,80 C116,50 150,50 150,80 L152,70 C154,40 188,42 186,72 L188,95 C190,68 222,70 220,100 L214,200 C250,160 285,180 260,215 L200,280 Z" fill="#fff" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
  </g>
);
const Leaf: React.FC = () => (
  <g><path d="M40,240 C40,100 160,30 270,40 C270,160 190,260 40,240 Z" fill="#5fb84a" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
    <path d="M40,240 C110,170 170,110 250,60" fill="none" stroke={INK} strokeWidth={8} strokeLinecap="round" /></g>
);
const Fruit: React.FC = () => (
  <g><circle cx={150} cy={160} r={110} fill="#ff8a3a" stroke={INK} strokeWidth={10} />
    <path d="M150,52 q12,-36 56,-34 q-12,38 -56,34" fill="#4fc04f" stroke={INK} strokeWidth={8} />
    <path d="M95,120 a70,70 0 0 1 40,-35" fill="none" stroke="#fff" strokeWidth={14} strokeLinecap="round" opacity={0.7} /></g>
);
const Waves: React.FC<{ t: number }> = ({ t }) => (
  <g>{[0, 1, 2].map((i) => <path key={i} transform={`translate(${Math.sin(t * 5 + i) * 14},0)`} d={`M10,${80 + i * 70} q35,-35 70,0 t70,0 t70,0 t70,0`} fill="none" stroke={INK} strokeWidth={30} strokeLinecap="round" />)}
    {[0, 1, 2].map((i) => <path key={`w${i}`} transform={`translate(${Math.sin(t * 5 + i) * 14},0)`} d={`M10,${80 + i * 70} q35,-35 70,0 t70,0 t70,0 t70,0`} fill="none" stroke="#3fb5ff" strokeWidth={16} strokeLinecap="round" />)}</g>
);
const Mask: React.FC = () => (
  <g>
    <rect x={20} y={110} width={220} height={120} rx={50} fill="#3fb5ff" stroke={INK} strokeWidth={12} />
    <rect x={45} y={132} width={75} height={75} rx={24} fill="#cdefff" stroke={INK} strokeWidth={8} /><rect x={140} y={132} width={75} height={75} rx={24} fill="#cdefff" stroke={INK} strokeWidth={8} />
    <path d="M250,200 V40 q0,-20 20,-20 h10" fill="none" stroke={INK} strokeWidth={34} strokeLinecap="round" />
    <path d="M250,200 V40 q0,-20 20,-20 h10" fill="none" stroke="#ffcf3a" strokeWidth={18} strokeLinecap="round" />
  </g>
);
const Chest: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <path d="M30,140 H270 V270 H30 Z" fill="#a8652e" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
    <g transform={`rotate(${-18 - 6 * Math.sin(t * 6)} 30 140)`}><path d="M30,140 C30,60 270,60 270,140 Z" fill="#c07a3a" stroke={INK} strokeWidth={12} strokeLinejoin="round" /></g>
    {[[90, 130], [150, 118], [210, 130], [120, 100], [180, 102]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={26} fill="#ffcf3a" stroke={INK} strokeWidth={7} />)}
    <rect x={130} y={170} width={40} height={50} rx={8} fill="#ffcf3a" stroke={INK} strokeWidth={8} />
    {[0, 1, 2].map((i) => <Star key={i} cx={60 + i * 90} cy={40 - 10 * Math.sin(t * 6 + i)} r={20} fill="#fff6a0" />)}
  </g>
);
const Seeds: React.FC = () => (
  <g>{[[60, 120, 20], [120, 90, -30], [180, 130, 40], [240, 100, -10], [100, 170, 60], [200, 190, -40]].map(([x, y, a], i) => (
    <ellipse key={i} cx={x} cy={y} rx={30} ry={20} transform={`rotate(${a} ${x} ${y})`} fill="#e9c46a" stroke={INK} strokeWidth={8} />))}</g>
);
const Tree: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`translate(150,280) scale(${Math.min(1, 0.3 + t * 2)}) translate(-150,-280)`}>
    <rect x={130} y={170} width={40} height={110} rx={10} fill="#8b5a2b" stroke={INK} strokeWidth={10} />
    <circle cx={150} cy={120} r={95} fill="#4fb84a" stroke={INK} strokeWidth={10} />
    <circle cx={110} cy={100} r={20} fill="#7fd86a" />
  </g>
);
const Can: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${-12 + 8 * Math.sin(t * 5)} 150 150)`}>
    <path d="M60,110 H200 V250 H60 Z" fill="#3fb5ff" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
    <path d="M200,140 L290,80 L300,100 L210,170" fill="#3fb5ff" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
    <path d="M70,110 C70,40 190,40 190,110" fill="none" stroke={INK} strokeWidth={14} />
    {[0, 1, 2].map((i) => <circle key={i} cx={300 + i * 10} cy={120 + ((t * 120 + i * 30) % 80)} r={8} fill="#9fe0ff" stroke={INK} strokeWidth={4} />)}
  </g>
);
const Melon: React.FC = () => (
  <g>
    <path d="M20,120 A130,130 0 0 0 280,120 Z" fill="#3fa34d" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
    <path d="M42,120 A108,108 0 0 0 258,120 Z" fill="#f4f1e0" />
    <path d="M56,120 A94,94 0 0 0 244,120 Z" fill="#ff5a6a" />
    {[[100, 150], [150, 175], [200, 150], [125, 205], [175, 205]].map(([x, y], i) => <ellipse key={i} cx={x} cy={y} rx={7} ry={11} fill={INK} />)}
    <path d="M20,120 H280" stroke={INK} strokeWidth={12} />
  </g>
);
const Cookie: React.FC = () => (
  <g>
    <ellipse cx={150} cy={200} rx={130} ry={44} fill="#2b2530" stroke={INK} strokeWidth={10} />
    <rect x={20} y={140} width={260} height={50} fill="#f4f1ea" stroke={INK} strokeWidth={10} />
    <ellipse cx={150} cy={130} rx={130} ry={44} fill="#2b2530" stroke={INK} strokeWidth={10} />
    {[0, 1, 2, 3, 4].map((i) => <circle key={i} cx={80 + i * 35} cy={128} r={7} fill="#4a4250" />)}
  </g>
);
const Nightmare: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <path d="M60,210 C10,210 10,140 60,135 C55,80 120,60 150,95 C170,50 250,60 245,120 C290,125 290,210 240,210 Z" fill="#6c5a8c" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
    <path d={`M150,210 L130,260 L160,255 L140,${300 + 6 * Math.sin(t * 20)}`} fill="none" stroke="#ffd84a" strokeWidth={14} strokeLinejoin="round" />
    <circle cx={115} cy={150} r={12} fill="#ff5a5a" /><circle cx={185} cy={150} r={12} fill="#ff5a5a" />
    <path d="M110,185 l15,-10 l15,10 l15,-10 l15,10 l15,-10" fill="none" stroke={INK} strokeWidth={7} />
  </g>
);
const Moon: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${Math.sin(t * 2) * 8} 150 150)`}>
    <path d="M190,30 A125,125 0 1 0 270,200 A100,100 0 1 1 190,30 Z" fill="#ffe27a" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
    {[[60, 60], [250, 70], [230, 260]].map(([x, y], i) => <Star key={i} cx={x} cy={y} r={20 + 4 * Math.sin(t * 4 + i)} fill="#fff6c0" />)}
  </g>
);
const Elephant: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <ellipse cx={80} cy={130} rx={60} ry={80} fill="#9aa3b5" stroke={INK} strokeWidth={10} />
    <circle cx={160} cy={120} r={90} fill="#aab3c4" stroke={INK} strokeWidth={10} />
    <path d={`M200,170 C220,230 210,270 ${240 + 10 * Math.sin(t * 6)},290`} fill="none" stroke={INK} strokeWidth={56} strokeLinecap="round" />
    <path d={`M200,170 C220,230 210,270 ${240 + 10 * Math.sin(t * 6)},290`} fill="none" stroke="#aab3c4" strokeWidth={36} strokeLinecap="round" />
    <circle cx={185} cy={95} r={12} fill={INK} />
    <path d="M150,180 q-10,40 -40,50" fill="none" stroke="#f4efe0" strokeWidth={14} strokeLinecap="round" />
  </g>
);
const Paw: React.FC = () => (
  <g>
    <ellipse cx={150} cy={190} rx={85} ry={70} fill="#f0a23a" stroke={INK} strokeWidth={10} />
    {[[70, 90], [125, 60], [180, 60], [235, 90]].map(([x, y], i) => <ellipse key={i} cx={x} cy={y} rx={30} ry={36} fill="#f0a23a" stroke={INK} strokeWidth={10} />)}
    <path d="M100,175 l100,0 M95,210 l110,0" stroke={INK} strokeWidth={12} strokeLinecap="round" />
  </g>
);

// ---------------------------------------------------------------- timeline
type Item = { at: number; dur: number; x: number; y: number; draw: (u: number, t: number) => React.ReactNode; vw: number; vh: number; scale?: number; tilt?: number };
const DATO = (n: number, at: number): Item => ({
  at, dur: 62, x: 540, y: 460, vw: 640, vh: 520, tilt: -4,
  draw: () => (
    <g>
      <Txt x={320} y={140} size={130} fill="#ffd84a">DATO</Txt>
      <circle cx={320} cy={330} r={150} fill="#ff6b3d" stroke={INK} strokeWidth={14} />
      <circle cx={320} cy={330} r={150} fill="none" stroke="#fff" strokeWidth={6} opacity={0.5} transform="scale(0.92) translate(28,29)" />
      <Txt x={320} y={410} size={230}>{String(n)}</Txt>
    </g>
  ),
});
const LABEL = (at: number, dur: number, text: string, fill = "#fff", size = 150, y = 500): Item => ({
  at, dur, x: 540, y, vw: 900, vh: 260, tilt: 3,
  draw: () => <Txt x={450} y={180} size={size} fill={fill}>{text}</Txt>,
});

export const END = 4967;
const items = (): Item[] => {
  const L: Item[] = [];
  const fl = (at: number, dur: number, Flag: React.FC<{ wave: number }>, name?: string) => L.push({
    at, dur, x: 500, y: 450, vw: 560, vh: 560, tilt: -3,
    draw: (_u, t) => (
      <g transform="translate(90,90)">
        <Flag wave={t * 5} />
        {name ? <Txt x={FLAG_W / 2} y={FLAG_H + 150} size={92} fill="#fff">{name}</Txt> : null}
      </g>
    ),
  });
  const ic = (at: number, dur: number, vw: number, vh: number, draw: Item["draw"], extra: Partial<Item> = {}) => L.push({ at, dur, x: 540, y: 450, vw, vh, scale: 1.3, ...extra, draw });
  // ---- hook
  ic(W("trompa") - 3, 36, 300, 320, (_u, t) => <TrunkIcon t={t} />);
  ic(W("fondo") - 3, 36, 300, 300, (_u, t) => <g><Waves t={t} /></g>);
  fl(W("japon") - 2, 52, Japan, "JAPÓN");
  ic(W("pesadillas") - 2, 40, 300, 320, (_u, t) => <Nightmare t={t} />);
  L.push(LABEL(W("cinco") - 2, 30, "5 DATOS", "#ffd84a", 160));
  L.push(LABEL(W("loco") - 4, 40, "¡EL MÁS LOCO!", "#ff5a3d", 120));
  // ---- datos
  [1, 2, 4, 6, 7].forEach((nth, i) => L.push(DATO(i + 1, W("dato", nth) - 34)));
  // dato 1
  ic(W("fosil") - 3, 40, 300, 300, (_u, t) => <Ammonite t={t} />);
  L.push({ at: W("veinte") - 4, dur: 100, x: 540, y: 520, vw: 900, vh: 560, scale: 1.0, draw: (_u, t) => <g>
    <g transform="translate(300,0) scale(0.9)"><Hourglass t={t} /></g>
    {t * 30 > 10 ? <g><Txt x={450} y={400} size={120} fill="#ffd84a">20 MILLONES</Txt><Txt x={450} y={520} size={100}>DE AÑOS</Txt></g> : null}
  </g> });
  L.push(LABEL(W("cerdo") - 6, 30, "¿CERDO?", "#ffb3c1", 150));
  L.push(LABEL(W("caballo") - 2, 50, "¡FAMILIA!", "#ffd84a", 150, 520));
  L.push({ at: W("doscientos") - 3, dur: 50, x: 540, y: 440, vw: 320, vh: 320, scale: 1.5, draw: () => <g transform="translate(10,50)"><Weight label="225 KG" /></g> });
  L.push({ at: W("dos") - 3, dur: 50, x: 540, y: 560, vw: 820, vh: 330, scale: 1.12, draw: (u) => <g transform="translate(30,150)"><Ruler grow={Math.min(1, u * 1.6)} label="2,5 m" /></g> });
  ic(W("grande") - 4, 40, 300, 300, () => <Trophy />);
  L.push({ at: W("amazonia") + 6, dur: 24, x: 540, y: 520, vw: 700, vh: 160, scale: 1.1, draw: () => <g transform="translate(350,80)"><Pill x={0} y={0} w={640} text="AMAZONÍA" fill="#3fa34d" size={84} /></g> });
  L.push(LABEL(W("personas") - 2, 40, "= 3 PERSONAS", "#fff", 105));
  L.push({ at: W("sigueme") - 4, dur: 76, x: 540, y: 560, vw: 600, vh: 160, scale: 1.3, draw: (_u, t) => <g transform={`translate(300,80) scale(${1 + 0.05 * Math.sin(t * 9)})`}><Pill x={0} y={0} w={560} text="+ SÍGUEME" fill="#ff3b6b" size={88} /></g> });
  // dato 2
  L.push({ at: W("nariz", 2) - 2, dur: 52, x: 540, y: 560, vw: 560, vh: 320, scale: 1.2, draw: (_u, t) => {
    const lf = t * 30, m = [0, W("labio") - W("nariz", 2)];
    const Ic = [NoseIcon2, LipsIcon];
    return <g>{Ic.map((C, i) => {
      if (lf < m[i]) return null;
      const k = spring({ frame: lf - m[i], fps: 30, config: { damping: 8, stiffness: 200, mass: 0.5 } });
      return <g key={i} transform={`translate(${150 + i * 260},160) scale(${k}) translate(-110,-110)`}><C t={t} /></g>;
    })}<Txt x={280} y={190} size={110} fill="#ffd84a">+</Txt></g>;
  } });
  ic(W("mano") - 3, 28, 300, 300, (_u, t) => <Hand t={t} />);
  ic(W("hojas") - 3, 28, 300, 300, () => <Leaf />, { x: 420, y: 420, scale: 1.0 });
  ic(W("frutas") - 3, 32, 300, 300, () => <Fruit />);
  ic(W("nadador") - 4, 34, 300, 300, (_u, t) => <Waves t={t} />);
  L.push(LABEL(W("jaguar") - 4, 34, "¡PELIGRO!", "#ff5a3d", 150));
  L.push({ at: W("minutos") - 14, dur: 50, x: 640, y: 520, vw: 320, vh: 420, scale: 1.4, draw: (_u, t) => <g transform="translate(10,70)"><Stopwatch t={t * 4} label="MINUTOS" /></g> });
  L.push(LABEL(W("hipopotamo") - 2, 36, "¡COMO UN HIPOPÓTAMO!", "#fff", 80));
  ic(W("esnorquel") - 3, 40, 300, 300, () => <Mask />);
  L.push(LABEL(W("escuchar") - 2, 32, "¡IUGH!", "#8be04e", 200, 400));
  // dato 3
  ic(W("caca") - 3, 40, 280, 280, () => <Poop />);
  L.push(LABEL(W("encuentran") - 2, 34, "¿?", "#ffd84a", 220));
  ic(W("tesoro") - 3, 34, 300, 300, (_u, t) => <Chest t={t} />);
  fl(W("brasil") - 2, 60, Brazil, "BRASIL");
  L.push(LABEL(W("ciento") - 2, 44, "163", "#ffd84a", 210, 400));
  L.push({ at: W("ciento", 2) - 2, dur: 52, x: 540, y: 560, vw: 900, vh: 420, scale: 1.0, draw: () => <g><g transform="translate(300,0)"><Seeds /></g><Txt x={450} y={380} size={150} fill="#ffd84a">~130.000</Txt></g> });
  ic(W("arbol") - 3, 32, 300, 300, (_u, t) => <Tree t={t} />);
  L.push({ at: W("jardinero") - 3, dur: 46, x: 540, y: 560, vw: 900, vh: 480, scale: 1.0, draw: (_u, t) => <g><g transform="translate(290,0)"><Can t={t} /></g><Txt x={450} y={430} size={110} fill="#8be04e">¡JARDINERO!</Txt></g> });
  ic(W("tierno") - 3, 32, 340, 260, (_u, t) => <Hearts t={t} />);
  // dato 4
  ic(W("sandia") - 3, 40, 300, 300, () => <Melon />);
  L.push({ at: W("trece") - 4, dur: 46, x: 540, y: 560, vw: 320, vh: 420, scale: 1.4, draw: () => <g><Calendar /><Txt x={160} y={240} size={110}>13</Txt><Txt x={160} y={400} size={90} fill="#ffd84a">MESES</Txt></g> });
  L.push({ at: W("seis") - 4, dur: 44, x: 540, y: 560, vw: 320, vh: 420, scale: 1.4, draw: () => <g><Calendar /><Txt x={160} y={240} size={110}>6</Txt><Txt x={160} y={400} size={90} fill="#ffd84a">MESES</Txt></g> });
  L.push(LABEL(W("miniatura") - 2, 36, "¡MINI TAPIR!", "#fff", 120));
  // dato 5
  fl(W("japon", 2) - 2, 38, Japan, "JAPÓN");
  L.push(LABEL(W("baku") - 2, 42, "BAKU", "#ffd84a", 220));
  ic(W("pesadillas", 2) - 3, 36, 300, 320, (_u, t) => <Nightmare t={t} />);
  fl(W("china") - 2, 56, China, "CHINA");
  ic(W("elefante") - 3, 30, 300, 320, (_u, t) => <Elephant t={t} />, { y: 400 });
  ic(W("tigre") - 3, 34, 300, 300, () => <Paw />);
  L.push(LABEL(W("tres", 4) - 3, 22, "×3", "#ffd84a", 220));
  L.push({ at: W("baku", 2) - 2, dur: 32, x: 540, y: 560, vw: 360, vh: 260, scale: 1.3, draw: () => <g><Bubble /><Txt x={180} y={150} size={70} fill="#ffd84a">¡BAKU!</Txt></g> });
  ic(W("sueno") - 2, 36, 340, 300, (_u, t) => <Zzz t={t} />, { scale: 1.5 });
  ic(W("galleta") - 3, 34, 300, 300, () => <Cookie />);
  L.push({ at: W("quinientos") - 3, dur: 40, x: 540, y: 560, vw: 320, vh: 320, scale: 1.5, draw: () => <g transform="translate(10,50)"><Weight label="500 KG" /></g> });
  L.push(LABEL(W("veinte", 2) - 3, 40, "20 MILLONES", "#ffd84a", 130, 380));
  ic(W("guardian") - 3, 50, 300, 300, (_u, t) => <Moon t={t} />, { y: 330 });
  // outro: the five facts as chips
  L.push({
    at: W("cual") - 2, dur: W("comentarios") + 22 - W("cual"), x: 540, y: 520, vw: 940, vh: 220,
    draw: (_u, t) => (
      <g>{[1, 2, 3, 4, 5].map((n, i) => {
        const k = Math.max(0, Math.min(1, t * 6 - i * 0.7));
        return <g key={n} transform={`translate(${100 + i * 185},110) scale(${k})`}>
          <circle r={78} fill={["#ff6b3d", "#3fb5ff", "#8a5a3a", "#ff5a6a", "#8a7fc8"][i]} stroke={INK} strokeWidth={10} />
          <Txt x={0} y={42} size={120}>{String(n)}</Txt>
        </g>;
      })}</g>
    ),
  });
  L.push({ at: W("comentarios") - 2, dur: 30, x: 620, y: 720, vw: 360, vh: 260, scale: 1.2, draw: () => <Bubble /> });
  L.push({ at: W("sigueme", 2) - 2, dur: END - W("sigueme", 2) + 2, x: 540, y: 780, vw: 600, vh: 160, scale: 1.3, draw: (_u, t) => <g transform={`translate(300,80) scale(${1 + 0.04 * Math.sin(t * 8)})`}><Pill x={0} y={0} w={560} text="+ SÍGUEME" fill="#ff3b6b" size={88} /></g> });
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
