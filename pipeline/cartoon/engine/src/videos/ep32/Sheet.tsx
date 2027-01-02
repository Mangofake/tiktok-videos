// Model sheet of the ep32 cast (the sea otter) before it goes into the 3D world
import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill } from "remotion";
import { Pen, bodyFront } from "./toon";
import * as A from "./animals";

type Item = [number, number, number, number, number, (p: Pen) => void];
export const Sheet: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    const g = ref.current!.getContext("2d")!;
    g.fillStyle = "#cfe0ee"; g.fillRect(0, 0, 1080, 1920);
    const W = A.OT_W, H = A.OT_H;
    const items: Item[] = [
      [20, 20, W, H, 0.5, (p) => A.seaOtter(p, { mode: "back" })],
      [540, 20, W, H, 0.5, (p) => A.seaOtter(p, { mode: "back", paws: "bang", phase: 0.3, item: "clam", eyes: "wide" })],
      [20, 360, W, H, 0.5, (p) => A.seaOtter(p, { mode: "back", paws: "rub", phase: 0.2, fluff: 1 })],
      [540, 360, W, H, 0.5, (p) => A.seaOtter(p, { mode: "back", paws: "eat", item: "crab", mouth: 0.6 })],
      [20, 700, W, H, 0.5, (p) => A.seaOtter(p, { mode: "back", eyes: "closed", kelp: 1, pup: true })],
      [540, 700, W, H, 0.5, (p) => A.seaOtter(p, { mode: "swim", phase: 0.3 })],
      [20, 1040, W, H, 0.5, (p) => A.seaOtter(p, { mode: "dive", dive: 0.2 })],
      [540, 1040, W, H, 0.5, (p) => A.seaOtter(p, { mode: "sit", pouch: 1, eyes: "open" })],
      [20, 1380, W, H, 0.5, (p) => A.seaOtter(p, { mode: "sit", paws: "rub", phase: 0.1 })],
      [540, 1380, W, H, 0.5, (p) => A.pupFloat(p, {})],
      [20, 1600, A.OTPAIR_W, A.OTPAIR_H, 0.3, (p) => A.otterPair(p, {})],
      [280, 1700, 700, 420, 0.3, (p) => A.foodPile(p, {})],
      [500, 1700, 200, 200, 0.8, (p) => A.urchin(p, {})],
      [680, 1660, 512, 512, 0.4, (p) => A.kelpMat(p, 0.3, 1)],
      [900, 1620, 300, 900, 0.3, (p) => A.kelpStalk(p, { k: 1 })],
      [540, 1040, 600, 1000, 0.0, (p) => void bodyFront],
    ];
    for (const [x, y, w, h, s, d] of items) { if (!s) continue; g.setTransform(s, 0, 0, s, x, y); g.strokeStyle = "#9ab"; g.lineWidth = 2 / s; g.strokeRect(0, 0, w, h); d(new Pen(g)); }
    g.setTransform(1, 0, 0, 1, 0, 0);
  }, []);
  return <AbsoluteFill><canvas ref={ref} width={1080} height={1920} /></AbsoluteFill>;
};
