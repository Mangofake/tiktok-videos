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

// ---------------------------------------------------------------- anteater icons
const Moon: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${Math.sin(t * 2) * 8} 150 150)`}>
    <path d="M190,30 A125,125 0 1 0 270,200 A100,100 0 1 1 190,30 Z" fill="#ffe27a" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
    {[[60, 60], [250, 70], [230, 260]].map(([x, y], i) => <Star key={i} cx={x} cy={y} r={20 + 4 * Math.sin(t * 4 + i)} fill="#fff6c0" />)}
  </g>
);
const Thermo: React.FC<{ k: number; label: string; col: string }> = ({ k, label, col }) => (
  <g>
    <rect x={110} y={20} width={80} height={250} rx={40} fill="#fff" stroke={INK} strokeWidth={12} />
    <circle cx={150} cy={290} r={62} fill={col} stroke={INK} strokeWidth={12} />
    <rect x={130} y={270 - 220 * k} width={40} height={220 * k + 10} rx={18} fill={col} />
    {[0, 1, 2, 3].map((i) => <rect key={i} x={190} y={70 + i * 50} width={30} height={9} rx={4} fill={INK} />)}
    <Txt x={150} y={460} size={100} fill="#fff">{label}</Txt>
  </g>
);
const AntIcon: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${Math.sin(t * 10) * 5} 150 150)`}>
    {[-1, 1].map((sd) => [0, 1, 2].map((i) => <path key={`${sd}${i}`} d={`M${110 + i * 45},150 l${-10 + i * 10},${sd * 70}`} stroke={INK} strokeWidth={12} strokeLinecap="round" />))}
    <ellipse cx={70} cy={150} rx={55} ry={45} fill="#3a2420" stroke={INK} strokeWidth={9} />
    <ellipse cx={150} cy={150} rx={35} ry={30} fill="#3a2420" stroke={INK} strokeWidth={9} />
    <circle cx={220} cy={140} r={38} fill="#3a2420" stroke={INK} strokeWidth={9} />
    <path d="M240,110 q20,-50 50,-55 M225,105 q0,-55 25,-70" fill="none" stroke={INK} strokeWidth={9} strokeLinecap="round" />
    <circle cx={232} cy={132} r={8} fill="#fff" />
  </g>
);
const ToothBan: React.FC = () => (
  <g>
    <path d="M90,70 C90,30 150,40 180,50 C210,40 270,30 270,70 C270,130 250,170 245,250 C240,290 210,290 205,250 L195,190 C190,170 170,170 165,190 L155,250 C150,290 120,290 115,250 C110,170 90,130 90,70 Z" fill="#fff" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
    <circle cx={180} cy={160} r={165} fill="none" stroke={INK} strokeWidth={50} /><circle cx={180} cy={160} r={165} fill="none" stroke="#e8262b" strokeWidth={34} />
    <path d="M63,43 L297,277" stroke={INK} strokeWidth={50} /><path d="M63,43 L297,277" stroke="#e8262b" strokeWidth={34} />
  </g>
);
const Grinder: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <path d="M60,90 C60,20 240,20 250,110 C260,220 180,280 110,270 C40,260 40,170 80,150 C60,130 60,110 60,90 Z" fill="#f2a7b4" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
    {Array.from({ length: 10 }, (_, i) => <circle key={i} cx={120 + 60 * Math.cos(t * 4 + i * 0.63)} cy={160 + 45 * Math.sin(t * 4 + i * 0.63)} r={9} fill="#d9b26a" stroke={INK} strokeWidth={4} />)}
    <path d="M100,120 q40,30 90,0 M100,190 q40,-30 90,0" fill="none" stroke="#c46a7a" strokeWidth={10} strokeLinecap="round" />
  </g>
);
const Claw: React.FC = () => (
  <g>
    {[0, 1, 2].map((i) => <path key={i} d={`M${70 + i * 70},250 C${60 + i * 70},150 ${100 + i * 70},60 ${170 + i * 60},20 C${140 + i * 70},90 ${130 + i * 70},170 ${120 + i * 70},250 Z`} fill="#efe4c8" stroke={INK} strokeWidth={10} strokeLinejoin="round" />)}
    <rect x={40} y={240} width={240} height={50} rx={22} fill="#ece5d8" stroke={INK} strokeWidth={10} />
  </g>
);
const Glove: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${-10 + 14 * Math.sin(t * 9)} 150 200)`}>
    <path d="M70,150 C60,70 120,40 180,50 C250,60 270,120 250,190 C240,230 200,250 150,250 C110,250 80,220 70,150 Z" fill="#e8262b" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
    <path d="M70,150 C40,140 30,100 60,90 C90,80 100,110 100,130" fill="#e8262b" stroke={INK} strokeWidth={10} />
    <rect x={110} y={240} width={90} height={50} rx={10} fill="#fff" stroke={INK} strokeWidth={10} />
    <path d="M120,80 q40,-20 80,0" fill="none" stroke="#fff" strokeWidth={12} strokeLinecap="round" opacity={0.6} />
  </g>
);
const Tongue: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <path d={`M20,150 Q${100},${150 + 30 * Math.sin(t * 16)} ${180},150 T${330},${150 + 20 * Math.sin(t * 16 + 1)}`} fill="none" stroke={INK} strokeWidth={36} strokeLinecap="round" />
    <path d={`M20,150 Q${100},${150 + 30 * Math.sin(t * 16)} ${180},150 T${330},${150 + 20 * Math.sin(t * 16 + 1)}`} fill="none" stroke="#e5708a" strokeWidth={20} strokeLinecap="round" />
    {[60, 150, 250].map((x, i) => <circle key={i} cx={x} cy={130 + 10 * (i % 2)} r={8} fill="#dff3ff" stroke={INK} strokeWidth={4} />)}
  </g>
);

// ---------------------------------------------------------------- armadillo icons
const Spain: React.FC<{ wave: number }> = ({ wave }) => (
  <FlagFrame w={FLAG_W} h={FLAG_H} wave={wave} id="es">
    <rect x={0} y={-20} width={FLAG_W} height={FLAG_H + 40} fill="#AA151B" />
    <rect x={0} y={FLAG_H * 0.25} width={FLAG_W} height={FLAG_H * 0.5} fill="#F1BF00" />
  </FlagFrame>
);
const Helmet: React.FC = () => (
  <g>
    <path d="M60,250 C40,120 90,30 160,30 C230,30 280,120 260,250 Z" fill="#c9ced8" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
    <path d="M160,30 C150,10 175,-10 200,0 C185,10 180,20 175,34" fill="#e8262b" stroke={INK} strokeWidth={8} />
    <rect x={80} y={130} width={160} height={26} rx={10} fill={INK} />
    {[0, 1, 2, 3].map((i) => <rect key={i} x={108 + i * 30} y={178} width={12} height={46} rx={5} fill={INK} />)}
    <path d="M95,80 q30,-30 70,-30" fill="none" stroke="#fff" strokeWidth={12} strokeLinecap="round" opacity={0.6} />
  </g>
);
const Bone: React.FC = () => (
  <g transform="rotate(-25 150 150)">
    <path d="M70,120 a35,35 0 1 1 30,-35 H200 a35,35 0 1 1 30,35 a35,35 0 1 1 -30,35 H100 a35,35 0 1 1 -30,-35 Z" fill="#fff6e0" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
  </g>
);
const Accordion: React.FC<{ t: number }> = ({ t }) => {
  const k = 0.75 + 0.25 * Math.sin(t * 6);
  return (
    <g>
      <rect x={20} y={60} width={60} height={200} rx={10} fill="#e8262b" stroke={INK} strokeWidth={10} />
      <g transform={`translate(80,0) scale(${k},1)`}>{Array.from({ length: 7 }, (_, i) => <path key={i} d={`M${i * 24},60 L${i * 24 + 12},50 L${i * 24 + 24},60 V260 L${i * 24 + 12},270 L${i * 24},260 Z`} fill={i % 2 ? "#ffd84a" : "#ffb43a"} stroke={INK} strokeWidth={6} />)}</g>
      <rect x={80 + 168 * k} y={60} width={60} height={200} rx={10} fill="#e8262b" stroke={INK} strokeWidth={10} />
      {[0, 1, 2].map((i) => <circle key={i} cx={50} cy={110 + i * 50} r={9} fill="#fff" />)}
    </g>
  );
};
const TV: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <path d="M120,40 L160,80 L200,40" fill="none" stroke={INK} strokeWidth={10} strokeLinecap="round" />
    <rect x={20} y={80} width={320} height={230} rx={30} fill="#8a4fd6" stroke={INK} strokeWidth={12} />
    <rect x={45} y={105} width={230} height={180} rx={18} fill="#bfe6ff" stroke={INK} strokeWidth={8} />
    <clipPath id="tvc"><rect x={45} y={105} width={230} height={180} rx={18} /></clipPath>
    <g clipPath="url(#tvc)"><g transform={`translate(${40 + ((t * 160) % 260)},240) rotate(${t * 400})`}>
      <circle r={34} fill="#b49a80" stroke={INK} strokeWidth={7} />
      <path d="M-34,0 H34 M-24,-24 L24,24" stroke="#8a705c" strokeWidth={6} />
    </g></g>
    <circle cx={307} cy={150} r={12} fill="#ffd84a" stroke={INK} strokeWidth={5} /><circle cx={307} cy={200} r={12} fill="#ffd84a" stroke={INK} strokeWidth={5} />
  </g>
);
const NoSign: React.FC = () => (
  <g>
    <circle cx={150} cy={150} r={130} fill="none" stroke={INK} strokeWidth={46} /><circle cx={150} cy={150} r={130} fill="none" stroke="#e8262b" strokeWidth={30} />
    <path d="M58,58 L242,242" stroke={INK} strokeWidth={46} /><path d="M58,58 L242,242" stroke="#e8262b" strokeWidth={30} />
  </g>
);
const Door: React.FC<{ t: number }> = ({ t }) => {
  const k = Math.min(1, t * 2.2);
  return (
    <g>
      <rect x={60} y={20} width={200} height={280} rx={10} fill="#5a3a26" stroke={INK} strokeWidth={10} />
      <g transform={`translate(70,30) scale(${0.25 + 0.75 * k},1)`}>
        <rect x={0} y={0} width={180} height={260} rx={8} fill="#c8843f" stroke={INK} strokeWidth={10} />
        <rect x={25} y={25} width={130} height={90} rx={6} fill="none" stroke={INK} strokeWidth={6} />
        <rect x={25} y={140} width={130} height={95} rx={6} fill="none" stroke={INK} strokeWidth={6} />
        <circle cx={150} cy={135} r={12} fill="#ffd84a" stroke={INK} strokeWidth={5} />
      </g>
    </g>
  );
};
const Football: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${t * 120} 150 150)`}>
    <circle cx={150} cy={150} r={120} fill="#fff" stroke={INK} strokeWidth={12} />
    <polygon points="150,105 193,136 177,186 123,186 107,136" fill={INK} />
    {[0, 1, 2, 3, 4].map((i) => { const a = -Math.PI / 2 + i * 1.2566; return <path key={i} d={`M${150 + 45 * Math.cos(a)},${150 + 45 * Math.sin(a)} L${150 + 105 * Math.cos(a)},${150 + 105 * Math.sin(a)}`} stroke={INK} strokeWidth={9} />; })}
  </g>
);
const UpArrow: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`translate(0,${-Math.abs(Math.sin(t * 8)) * 18}) rotate(180 150 140)`}>
    <path d="M110,10 H190 V150 H250 L150,270 L50,150 H110 Z" fill="#3fd26b" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
  </g>
);
const LifeRing: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${Math.sin(t * 4) * 10} 150 150)`}>
    <circle cx={150} cy={150} r={120} fill="#fff" stroke={INK} strokeWidth={12} />
    {[0, 1, 2, 3].map((i) => <path key={i} d={`M150,150 L${150 + 125 * Math.cos(i * Math.PI / 2 + 0.4)},${150 + 125 * Math.sin(i * Math.PI / 2 + 0.4)} A125,125 0 0 1 ${150 + 125 * Math.cos(i * Math.PI / 2 + 1.1)},${150 + 125 * Math.sin(i * Math.PI / 2 + 1.1)} Z`} fill="#ff3b3b" />)}
    <circle cx={150} cy={150} r={120} fill="none" stroke={INK} strokeWidth={12} />
    <circle cx={150} cy={150} r={58} fill="#3fb5ff" stroke={INK} strokeWidth={12} />
  </g>
);
/** cross-section of the river: the armadillo walks along the bottom, bubbles rise */
const RiverSection: React.FC<{ u: number; t: number }> = ({ u, t }) => {
  const x = 110 + 560 * Math.min(1, u * 1.1);
  return (
    <g>
      <rect x={0} y={0} width={780} height={400} rx={30} fill="#7fd0ff" stroke={INK} strokeWidth={12} />
      <clipPath id="rsc"><rect x={0} y={0} width={780} height={400} rx={30} /></clipPath>
      <g clipPath="url(#rsc)">
        <path d="M0,70 Q100,55 200,70 T400,70 T600,70 T800,70 V0 H0 Z" fill="#dff3ff" />
        <path d="M0,330 Q200,300 390,320 T780,330 V400 H0 Z" fill="#8a5a3a" stroke={INK} strokeWidth={8} />
        {[0, 1, 2, 3].map((i) => { const v = (t * 0.8 + i / 4) % 1; return <circle key={i} cx={x + 40 + 10 * Math.sin(v * 12)} cy={280 - v * 210} r={9 + 5 * v} fill="#fff" stroke={INK} strokeWidth={4} opacity={1 - v} />; })}
        <g transform={`translate(${x},${292 - Math.abs(Math.sin(t * 9)) * 6})`}>
          <path d="M-70,10 L-100,24" stroke="#8a705c" strokeWidth={10} strokeLinecap="round" />
          <path d="M-70,20 C-70,-40 50,-40 50,20 Z" fill="#b49a80" stroke={INK} strokeWidth={7} />
          {[-40, -20, 0, 20].map((d) => <path key={d} d={`M${d},-22 V18`} stroke="#8a705c" strokeWidth={5} />)}
          <path d="M45,-5 L100,15 L45,22 Z" fill="#e2c3ab" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
          {[-50, -20, 20, 40].map((d, i) => <path key={d} d={`M${d},18 l${Math.sin(t * 12 + i) * 6},14`} stroke={INK} strokeWidth={8} strokeLinecap="round" />)}
        </g>
      </g>
    </g>
  );
};
/** soil cross-section with a grub hidden 20 cm deep and the depth marker */
const SoilSection: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <rect x={0} y={0} width={620} height={420} rx={30} fill="#9a6a42" stroke={INK} strokeWidth={12} />
    <path d="M0,70 H620" stroke={INK} strokeWidth={8} /><rect x={6} y={6} width={608} height={62} rx={24} fill="#6cbf4a" />
    {[[80, 150], [200, 300], [480, 120], [540, 330], [120, 360]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={12} fill="#7a5232" />)}
    <g transform={`translate(330,${330 + Math.sin(t * 6) * 4})`}>
      {[0, 1, 2, 3].map((i) => <circle key={i} cx={-45 + i * 30} cy={0} r={22} fill="#fff1c9" stroke={INK} strokeWidth={6} />)}
      <circle cx={55} cy={-4} r={18} fill="#e0a83a" stroke={INK} strokeWidth={6} />
    </g>
    <path d="M150,80 V320 M130,80 H170 M130,320 H170" stroke="#ffd84a" strokeWidth={12} strokeLinecap="round" />
    <Txt x={150} y={225} size={72} fill="#ffd84a">20 CM</Txt>
  </g>
);
/** one egg cell splits into 2, then into 4 identical babies */
const EggSplit: React.FC<{ u: number }> = ({ u }) => {
  const k1 = Math.min(1, Math.max(0, (u - 0.25) * 4)), k2 = Math.min(1, Math.max(0, (u - 0.55) * 4));
  const cells: [number, number][] = k2 > 0 ? [[-1, -1], [1, -1], [-1, 1], [1, 1]] : [[-1, 0], [1, 0]];
  const sp = k2 > 0 ? 70 * k2 : 70 * k1, r = k2 > 0 ? 70 - 14 * k2 : 105 - 35 * k1;
  return (
    <g transform="translate(200,200)">
      <circle r={170} fill="#ffe7ef" stroke={INK} strokeWidth={10} />
      {cells.map(([a, b], i) => <g key={i} transform={`translate(${a * sp},${b * (k2 > 0 ? sp : 0)})`}>
        <circle r={r} fill="#ffb6c8" stroke={INK} strokeWidth={8} />
        <circle r={r * 0.32} fill="#ff7a9a" />
      </g>)}
    </g>
  );
};

// ---------------------------------------------------------------- ep32 icons (sea otter)
const Pocket: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <path d="M40,60 Q150,20 260,60 L245,230 Q150,290 55,230 Z" fill="#c9905c" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
    <path d="M40,60 Q150,110 260,60" fill="none" stroke={INK} strokeWidth={10} />
    <ellipse cx={150} cy={70 - 14 * Math.abs(Math.sin(t * 5))} rx={58} ry={30} fill="#8e96a4" stroke={INK} strokeWidth={9} />
    <path d="M70,140 q80,30 160,0" fill="none" stroke="#a06a3e" strokeWidth={8} strokeLinecap="round" />
  </g>
);
const RockIcon: React.FC<{ star?: boolean; t?: number }> = ({ star, t = 0 }) => (
  <g>
    <path d="M40,190 C20,120 80,60 160,62 C240,64 290,120 270,190 C255,240 60,245 40,190 Z" fill="#8e96a4" stroke={INK} strokeWidth={12} />
    <path d="M90,110 q40,-25 90,-10" fill="none" stroke="#c4cad4" strokeWidth={12} strokeLinecap="round" />
    {star ? <g transform={`rotate(${t * 60} 250 60)`}><Star cx={250} cy={60} r={52} fill="#ffd84a" /></g> : null}
  </g>
);
const HairSquare: React.FC<{ u: number }> = ({ u }) => {
  const n = Math.floor(Math.min(1, u * 1.6) * 144);
  return (
    <g>
      <rect x={20} y={20} width={260} height={260} rx={10} fill="#6e4a34" stroke={INK} strokeWidth={12} />
      {Array.from({ length: n }, (_, i) => <path key={i} d={`M${38 + (i % 12) * 20},${40 + Math.floor(i / 12) * 20} l6,-14`} stroke="#c9a47c" strokeWidth={5} strokeLinecap="round" />)}
      <path d="M20,310 H280 M20,296 V324 M280,296 V324" stroke={INK} strokeWidth={8} fill="none" />
      <Txt x={150} y={400} size={96} fill="#ffd84a">1 CM²</Txt>
    </g>
  );
};
const Seal: React.FC = () => (
  <g>
    <path d="M40,220 C40,140 120,70 200,80 C250,86 280,120 270,150 C260,180 220,180 200,200 L260,250 L180,240 C120,250 50,260 40,220 Z" fill="#9aa4b4" stroke={INK} strokeWidth={11} strokeLinejoin="round" />
    <circle cx={230} cy={118} r={9} fill={INK} /><circle cx={268} cy={140} r={7} fill={INK} />
    <path d="M60,230 q60,-30 140,-20" fill="none" stroke="#fff" strokeWidth={10} opacity={0.5} />
  </g>
);
const Whale: React.FC = () => (
  <g>
    <path d="M30,170 C30,90 140,60 220,90 C270,110 280,160 260,190 C230,230 80,240 30,170 Z" fill="#4f7fb8" stroke={INK} strokeWidth={11} />
    <path d="M40,160 L10,110 L60,130 Z M40,170 L0,200 L55,190 Z" fill="#4f7fb8" stroke={INK} strokeWidth={9} strokeLinejoin="round" />
    <path d="M90,190 q80,25 160,-10" fill="#dfe9f4" stroke={INK} strokeWidth={7} />
    <circle cx={220} cy={130} r={9} fill={INK} />
    <path d="M200,80 q-10,-40 -30,-50 M200,80 q10,-40 30,-50" fill="none" stroke="#7fe3ff" strokeWidth={9} strokeLinecap="round" />
  </g>
);
const Comb: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${Math.sin(t * 9) * 10} 150 150)`}>
    <rect x={30} y={90} width={240} height={60} rx={14} fill="#ff6b9a" stroke={INK} strokeWidth={10} />
    {Array.from({ length: 11 }, (_, i) => <rect key={i} x={42 + i * 21} y={140} width={11} height={80} rx={5} fill="#ff6b9a" stroke={INK} strokeWidth={6} />)}
  </g>
);
const Pie: React.FC<{ u: number }> = ({ u }) => {
  const k = Math.min(1, u * 2.5), a = -Math.PI / 2 + k * Math.PI / 2;
  return (
    <g>
      <circle cx={150} cy={150} r={130} fill="#fff" stroke={INK} strokeWidth={12} />
      <path d={`M150,150 L150,20 A130,130 0 0 1 ${150 + 130 * Math.cos(a)},${150 + 130 * Math.sin(a)} Z`} fill="#ff6b3d" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
      <Txt x={150} y={380} size={110} fill="#ffd84a">1/4</Txt>
    </g>
  );
};
const CrabIcon: React.FC<{ t: number }> = ({ t }) => (
  <g>
    {[-1, 1].map((s) => [0, 1, 2].map((i) => <path key={`${s}${i}`} d={`M${150 + s * 60},${170 + i * 18} l${s * 60},${25 + i * 8}`} stroke={INK} strokeWidth={12} strokeLinecap="round" />))}
    {[-1, 1].map((s) => <g key={s} transform={`rotate(${s * 10 * Math.sin(t * 10)} ${150 + s * 80} 110)`}><path d={`M${150 + s * 60},140 L${150 + s * 95},80`} stroke={INK} strokeWidth={14} /><circle cx={150 + s * 100} cy={70} r={32} fill="#e0573a" stroke={INK} strokeWidth={9} /></g>)}
    <ellipse cx={150} cy={170} rx={85} ry={55} fill="#e0573a" stroke={INK} strokeWidth={11} />
    <circle cx={125} cy={130} r={9} fill={INK} /><circle cx={175} cy={130} r={9} fill={INK} />
  </g>
);
const ClamIcon: React.FC = () => (
  <g>
    <path d="M40,200 C40,80 260,80 260,200 Z" fill="#e9d7b4" stroke={INK} strokeWidth={11} strokeLinejoin="round" />
    {[-60, -30, 0, 30, 60].map((d) => <path key={d} d={`M150,200 L${150 + d * 1.5},${110 + Math.abs(d) * 0.5}`} stroke="#b89a72" strokeWidth={8} />)}
    <rect x={120} y={196} width={60} height={26} rx={8} fill="#e9d7b4" stroke={INK} strokeWidth={9} />
  </g>
);
const UrchinIcon: React.FC<{ t: number; n?: number }> = ({ t, n = 1 }) => (
  <g>{Array.from({ length: n }, (_, j) => {
    const cx = n > 1 ? 80 + (j % 3) * 70 : 150, cy = n > 1 ? 110 + Math.floor(j / 3) * 80 : 150, r = n > 1 ? 30 : 70;
    return <g key={j}>{Array.from({ length: 20 }, (_, i) => { const a = (i / 20) * Math.PI * 2 + 0.1 * Math.sin(t * 4 + i); return <path key={i} d={`M${cx + r * 0.6 * Math.cos(a)},${cy + r * 0.6 * Math.sin(a)} L${cx + r * 1.6 * Math.cos(a)},${cy + r * 1.6 * Math.sin(a)}`} stroke="#4a2a66" strokeWidth={r * 0.13} strokeLinecap="round" />; })}
      <circle cx={cx} cy={cy} r={r} fill="#7b4aa0" stroke={INK} strokeWidth={r * 0.15} /></g>;
  })}</g>
);
const Flame: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`translate(150,270) scale(${1 + 0.06 * Math.sin(t * 14)},${1 + 0.1 * Math.sin(t * 11)}) translate(-150,-270)`}>
    <path d="M150,20 C210,90 260,130 250,200 C240,260 200,280 150,280 C100,280 60,260 50,200 C44,150 80,120 100,80 C110,120 130,130 140,120 C130,90 135,50 150,20 Z" fill="#ff7a2a" stroke={INK} strokeWidth={11} strokeLinejoin="round" />
    <path d="M150,130 C185,170 200,200 190,230 C180,260 120,260 110,230 C102,205 120,180 150,130 Z" fill="#ffd84a" />
  </g>
);
const KelpIcon: React.FC<{ t: number; k?: number }> = ({ t, k = 1 }) => (
  <g>{[0, 1, 2].map((i) => {
    const x = 70 + i * 80, h = (200 + 40 * (i % 2)) * k, sw = Math.sin(t * 2 + i) * 14;
    return <g key={i}><path d={`M${x},290 Q${x + sw},${290 - h / 2} ${x + sw * 1.5},${290 - h}`} fill="none" stroke={INK} strokeWidth={22} strokeLinecap="round" />
      <path d={`M${x},290 Q${x + sw},${290 - h / 2} ${x + sw * 1.5},${290 - h}`} fill="none" stroke="#8aa03a" strokeWidth={12} strokeLinecap="round" />
      {[0.35, 0.6, 0.85].map((u) => <ellipse key={u} cx={x + sw * u * 1.2 + (u * 100 % 2 > 1 ? 18 : -18)} cy={290 - h * u} rx={22} ry={9} fill="#a7bf45" stroke={INK} strokeWidth={5} transform={`rotate(${u > 0.5 ? 30 : -30} ${x} ${290 - h * u})`} />)}
      <circle cx={x + sw * 1.5} cy={290 - h} r={13} fill="#c4a544" stroke={INK} strokeWidth={6} /></g>;
  })}</g>
);
/** under-the-sea cross-section: kelp forest; urchins crawl in from the right at u > 0.45 and nibble */
const KelpSection: React.FC<{ u: number; t: number }> = ({ u, t }) => {
  const n = u > 0.45 ? Math.min(5, Math.floor((u - 0.45) * 14) + 1) : 0;
  return (
    <g>
      <rect x={20} y={20} width={660} height={380} rx={26} fill="#2f7fb0" stroke={INK} strokeWidth={12} />
      <rect x={20} y={20} width={660} height={60} rx={26} fill="#7fd0f0" />
      <path d="M20,80 Q120,66 220,80 T420,80 T680,80" fill="none" stroke="#fff" strokeWidth={8} />
      <rect x={32} y={340} width={636} height={48} rx={16} fill="#c9a874" />
      <g transform="translate(20,60) scale(0.9,1.05)"><KelpIcon t={t} /></g>
      <g transform="translate(300,60) scale(0.9,1.05)"><KelpIcon t={t + 1} /></g>
      {Array.from({ length: n }, (_, i) => <g key={i} transform={`translate(${560 - i * 90},330) scale(0.32)`}><UrchinIcon t={t} /></g>)}
      <Txt x={350} y={-10} size={64} fill="#fff">BAJO EL MAR</Txt>
    </g>
  );
};
const Cactus: React.FC = () => (
  <g>
    <path d="M130,280 V80 a25,25 0 0 1 50,0 V280 Z M130,180 H90 V120 a20,20 0 0 1 40,0 Z M180,150 H220 V100 a20,20 0 0 0 -40,0 Z" fill="#5aa04a" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
    <rect x={40} y={270} width={230} height={26} rx={12} fill="#e8c27a" stroke={INK} strokeWidth={8} />
  </g>
);
const Sprout: React.FC<{ t: number }> = ({ t }) => {
  const k = Math.min(1, t * 2);
  return (
    <g>
      <path d={`M150,280 V${280 - 170 * k}`} stroke={INK} strokeWidth={22} strokeLinecap="round" /><path d={`M150,280 V${280 - 170 * k}`} stroke="#6cc04a" strokeWidth={12} strokeLinecap="round" />
      <ellipse cx={110} cy={280 - 150 * k} rx={44 * k} ry={22 * k} fill="#8fd65a" stroke={INK} strokeWidth={8} transform={`rotate(-25 110 ${280 - 150 * k})`} />
      <ellipse cx={190} cy={280 - 120 * k} rx={44 * k} ry={22 * k} fill="#8fd65a" stroke={INK} strokeWidth={8} transform={`rotate(25 190 ${280 - 120 * k})`} />
      <path d="M210,60 l30,-30 l30,30 M240,30 v70" stroke="#ffd84a" strokeWidth={14} strokeLinecap="round" fill="none" />
    </g>
  );
};
const Blanket: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <path d={`M30,80 Q150,${50 + 10 * Math.sin(t * 4)} 270,80 L280,240 Q150,${270 + 10 * Math.sin(t * 4 + 1)} 20,240 Z`} fill="#8aa03a" stroke={INK} strokeWidth={11} strokeLinejoin="round" />
    {[0, 1, 2, 3].map((i) => <path key={i} d={`M${60 + i * 60},95 q20,70 0,140`} fill="none" stroke="#a7bf45" strokeWidth={10} strokeLinecap="round" />)}
    {[0, 1, 2].map((i) => <circle key={i} cx={90 + i * 60} cy={170} r={10} fill="#c4a544" stroke={INK} strokeWidth={5} />)}
  </g>
);
const Cork: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`translate(0,${Math.sin(t * 6) * 12})`}>
    <path d="M90,60 H210 L230,220 H70 Z" fill="#d9a466" stroke={INK} strokeWidth={11} strokeLinejoin="round" />
    {[[120, 110], [170, 150], [130, 190], [190, 95]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={7} fill="#a8743c" />)}
    <path d="M20,200 Q80,180 150,200 T280,200" fill="none" stroke="#7fe3ff" strokeWidth={14} strokeLinecap="round" />
  </g>
);
const Hammer: React.FC<{ t: number }> = ({ t }) => (
  <g transform={`rotate(${-20 + 30 * Math.abs(Math.sin(t * 6))} 150 260)`}>
    <rect x={135} y={90} width={30} height={190} rx={12} fill="#c8843f" stroke={INK} strokeWidth={10} />
    <path d="M60,40 C60,20 240,20 240,40 C250,90 60,100 60,40 Z" fill="#8e96a4" stroke={INK} strokeWidth={11} />
  </g>
);
const Raft: React.FC<{ t: number }> = ({ t }) => (
  <g>{[0, 1, 2, 3, 4].map((i) => <g key={i} transform={`translate(${40 + (i % 3) * 80 + (i > 2 ? 40 : 0)},${90 + (i > 2 ? 80 : 0) + Math.sin(t * 3 + i) * 6})`}>
    <ellipse cx={40} cy={40} rx={46} ry={20} fill="#6e4a34" stroke={INK} strokeWidth={7} /><circle cx={84} cy={30} r={20} fill="#e3cfb0" stroke={INK} strokeWidth={7} /></g>)}
    <path d="M10,250 Q80,230 150,250 T290,250" fill="none" stroke="#7fe3ff" strokeWidth={12} strokeLinecap="round" />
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

export const END = 4604;
const items = (): Item[] => {
  const L: Item[] = [];
  const ic = (at: number, dur: number, vw: number, vh: number, draw: Item["draw"], extra: Partial<Item> = {}) => L.push({ at, dur, x: 540, y: 450, vw, vh, scale: 1.3, ...extra, draw });
  const cnt = (at: number, dur: number, to: number, suffix: string, col = "#ffd84a", size = 170, y = 460) => L.push({ at, dur, x: 540, y, vw: 900, vh: 300, scale: 1.0, tilt: -2,
    draw: (u) => <Txt x={450} y={200} size={size} fill={col}>{Math.round(Math.min(1, u * 1.8) * to).toLocaleString("es-ES").replace(/,/g, ".") + suffix}</Txt> });
  const pill = (at: number, dur: number, y: number) => L.push({ at, dur, x: 540, y, vw: 600, vh: 160, scale: 1.3, draw: (_u, t) => <g transform={`translate(300,80) scale(${1 + 0.05 * Math.sin(t * 9)})`}><Pill x={0} y={0} w={560} text="+ SÍGUEME" fill="#ff3b6b" size={88} /></g> });
  // ---- hook
  ic(W("bolsillo") - 3, 44, 300, 300, (_u, t) => <Pocket t={t} />, { scale: 1.1 });
  ic(W("piedra") - 3, 44, 320, 280, (_u, t) => <RockIcon star t={t} />, { scale: 1.1 });
  L.push(LABEL(W("favorita") - 2, 34, "¡FAVORITA!", "#ffd84a", 120, 330));
  L.push(LABEL(W("cinco") - 2, 30, "5 DATOS", "#ffd84a", 160));
  L.push(LABEL(W("marina") - 8, 32, "NUTRIA MARINA", "#fff", 110));
  L.push(LABEL(W("loco") - 4, 40, "¡EL MÁS LOCO!", "#ff5a3d", 120));
  // ---- datos
  [1, 2, 4, 6, 7].forEach((nth, i) => L.push(DATO(i + 1, W("dato", nth) - 34)));
  // dato 1: the densest fur
  ic(W("denso") - 3, 44, 300, 300, () => <Trophy />, { y: 440, scale: 1.1 });
  L.push(LABEL(W("planeta") - 3, 30, "#1 DEL PLANETA", "#ffd84a", 100, 700));
  ic(W("centimetro") - 3, W("ciento") - W("centimetro") + 2, 300, 420, (u) => <HairSquare u={u} />, { x: 800, y: 470, scale: 0.9 });
  cnt(W("ciento") - 2, 56, 150000, "", "#ffd84a", 190);
  L.push(LABEL(W("pelos") - 2, 24, "PELOS", "#fff", 130, 640));
  L.push(LABEL(W("cabeza") - 3, 34, "¡MÁS QUE UNA CABEZA!", "#ffd84a", 86, 380));
  ic(W("focas") - 3, 24, 300, 280, () => <Seal />, { x: 340, y: 450, scale: 1.0 });
  ic(W("ballenas") - 3, 30, 300, 260, () => <Whale />, { x: 740, y: 450, scale: 1.0 });
  L.push(LABEL(W("grasa") - 3, 32, "SIN GRASA", "#ff5a3d", 140, 450));
  ic(W("aire") - 3, 30, 300, 300, () => <Bubble />, { y: 450, scale: 1.0 });
  ic(W("helada") - 3, 30, 300, 300, (_u, t) => <Snow t={t} />, { y: 450, scale: 1.0 });
  L.push(LABEL(W("piel") - 3, 24, "¡PIEL SECA!", "#7fe3ff", 120, 450));
  ic(W("peinandose") - 3, 44, 300, 300, (_u, t) => <Comb t={t} />, { y: 440, scale: 1.1 });
  pill(W("sigueme") - 4, 76, 560);
  // dato 2: eats a quarter of its weight a day
  L.push(LABEL(W("muchisimo") - 3, 40, "¡MUCHÍSIMO!", "#ffd84a", 130, 450));
  ic(W("cuarta") - 3, 50, 300, 420, (u) => <Pie u={u} />, { y: 470, scale: 1.0 });
  L.push({ at: W("sesenta") - 3, dur: 38, x: 540, y: 470, vw: 300, vh: 260, scale: 1.2, draw: () => <Weight label="60 KG" /> });
  L.push({ at: W("quince") - 3, dur: 40, x: 540, y: 470, vw: 300, vh: 260, scale: 1.35, tilt: -5, draw: () => <Weight label="15 KG" /> });
  L.push({ at: W("dia", 2) - 3, dur: 32, x: 540, y: 470, vw: 320, vh: 420, scale: 1.1, draw: () => <g><Calendar /><Txt x={160} y={240} size={80}>CADA</Txt><Txt x={160} y={400} size={90} fill="#ffd84a">DÍA</Txt></g> });
  ic(W("cangrejos") - 3, 62, 300, 300, (_u, t) => <CrabIcon t={t} />, { x: 280, y: 450, scale: 0.9 });
  ic(W("almejas") - 3, 46, 300, 300, () => <ClamIcon />, { x: 540, y: 450, scale: 0.9 });
  ic(W("erizos") - 3, 34, 300, 300, (_u, t) => <UrchinIcon t={t} />, { x: 800, y: 450, scale: 0.75 });
  L.push(LABEL(W("fondo") - 3, 26, "DEL FONDO", "#7fe3ff", 120, 450));
  ic(W("quema") - 3, 46, 300, 300, (_u, t) => <Flame t={t} />, { y: 440, scale: 1.1 });
  L.push(LABEL(W("nadie") - 3, 40, "¡CASI NADIE LO SABE!", "#ff5a3d", 90, 450));
  // dato 3: the kelp forest keeper
  L.push({ at: W("bosques") - 3, dur: W("kelp") + 26 - W("bosques"), x: 540, y: 560, vw: 700, vh: 420, scale: 1.0, draw: (u, t) => <KelpSection u={u} t={t} /> });
  ic(W("multiplican") - 3, 40, 300, 300, (_u, t) => <UrchinIcon t={t} n={6} />, { y: 450, scale: 1.1 });
  ic(W("desierto") - 3, 40, 300, 300, () => <Cactus />, { y: 430, scale: 1.0 });
  L.push(LABEL(W("desierto") + 4, 34, "¡DESIERTO!", "#ffd84a", 130, 720));
  ic(W("crecer") - 3, 34, 300, 300, (_u, t) => <Sprout t={t} />, { y: 440, scale: 1.1 });
  ic(W("siglo") - 3, 38, 300, 300, (_u, t) => <Hourglass t={t} />, { y: 440, scale: 1.1 });
  L.push(LABEL(W("mil", 2) - 8, 40, "¡SOLO 2.000!", "#ffd84a", 140, 450));
  L.push(LABEL(W("novecientos") - 6, 40, "1911", "#ffd84a", 200, 330));
  ic(W("protegieron") - 3, 40, 300, 300, () => <Shield />, { x: 300, y: 420, scale: 1.0 });
  L.push(LABEL(W("adorable") - 3, 36, "¡ADORABLE!", "#ff8fb0", 130, 450));
  // dato 4: sleeping on the water
  ic(W("duerme") - 3, 70, 300, 300, (_u, t) => <Zzz t={t} />, { x: 760, y: 430, scale: 1.0 });
  L.push(LABEL(W("arriba") - 3, 30, "BOCA ARRIBA", "#fff", 120, 600));
  ic(W("cobija") - 3, 40, 300, 300, (_u, t) => <Blanket t={t} />, { y: 440, scale: 1.1 });
  ic(W("balsas") - 3, 34, 300, 300, (_u, t) => <Raft t={t} />, { y: 440, scale: 1.1 });
  cnt(W("cien") - 3, 40, 100, "+", "#ffd84a", 200);
  ic(W("patas", 2) - 3, 34, 300, 300, (_u, t) => <Hearts t={t} />, { y: 440, scale: 1.1 });
  ic(W("video") - 3, 40, 360, 330, (_u, t) => <TV t={t} />, { x: 300, y: 420, scale: 1.0 });
  L.push(LABEL(W("bebe") - 3, 28, "BEBÉ", "#ff8fb0", 150, 450));
  L.push(LABEL(W("esponjoso") - 3, 28, "¡ESPONJOSO!", "#fff", 120, 450));
  ic(W("corcho") - 3, 44, 300, 300, (_u, t) => <Cork t={t} />, { y: 440, scale: 1.1 });
  // dato 5: the pouch and the rock tool
  ic(W("herramientas") - 3, 40, 300, 300, (_u, t) => <Hammer t={t} />, { y: 440, scale: 1.1 });
  ic(W("bolsillo", 2) - 3, 36, 300, 300, (_u, t) => <Pocket t={t} />, { y: 430, scale: 1.0 });
  ic(W("comida", 2) - 3, 30, 300, 300, () => <ClamIcon />, { y: 430, scale: 0.9 });
  ic(W("piedra", 2) - 3, 30, 320, 280, () => <RockIcon />, { y: 430, scale: 1.0 });
  L.push(LABEL(W("golpea") - 2, 22, "¡PUM!", "#ffd84a", 180, 450));
  L.push(LABEL(W("romperlas") - 2, 28, "¡CRACK!", "#ff5a3d", 170, 450));
  ic(W("pocos") - 3, 44, 300, 300, () => <Trophy />, { y: 440, scale: 1.1 });
  ic(W("funciona") - 3, 26, 300, 300, () => <Check />, { x: 820, y: 420, scale: 0.8 });
  ic(W("guarda", 3) - 3, 30, 300, 300, (_u, t) => <Pocket t={t} />, { y: 440, scale: 1.0 });
  // recap
  ic(W("abrigo") - 3, 26, 300, 300, (_u, t) => <Comb t={t} />, { y: 440, scale: 1.0 });
  ic(W("bosque", 2) - 3, 30, 300, 300, (_u, t) => <KelpIcon t={t} />, { y: 440, scale: 1.0 });
  ic(W("piedra", 5) - 3, 40, 320, 280, (_u, t) => <RockIcon star t={t} />, { y: 440, scale: 1.1 });
  // outro: the five facts as chips
  L.push({
    at: W("cual") - 2, dur: W("comentarios") + 22 - W("cual"), x: 540, y: 520, vw: 940, vh: 220,
    draw: (_u, t) => (
      <g>{[1, 2, 3, 4, 5].map((n, i) => {
        const k = Math.max(0, Math.min(1, t * 6 - i * 0.7));
        return <g key={n} transform={`translate(${100 + i * 185},110) scale(${k})`}>
          <circle r={78} fill={["#ff6b3d", "#3fb5ff", "#8aa03a", "#ff5a6a", "#8e96a4"][i]} stroke={INK} strokeWidth={10} />
          <Txt x={0} y={42} size={120}>{String(n)}</Txt>
        </g>;
      })}</g>
    ),
  });
  L.push({ at: W("comentarios") - 2, dur: 30, x: 780, y: 760, vw: 360, vh: 260, scale: 1.0, draw: () => <Bubble /> });
  pill(W("sigueme", 2) - 2, END - W("sigueme", 2) + 2, 780);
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
