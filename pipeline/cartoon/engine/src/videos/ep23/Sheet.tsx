// Model sheet of the Animalario cast (design check before they go into the 3D world)
import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill } from "remotion";
import { Pen, bodyFront } from "./toon";
import * as A from "./animals";

type Item = [number, number, number, number, number, (p: Pen) => void]; // x, y, w, h, scale, draw
export const Sheet: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    const g = ref.current!.getContext("2d")!;
    g.fillStyle = "#cfe0ee"; g.fillRect(0, 0, 1080, 1920);
    const items: Item[] = [
      [20, 20, A.TAPIR_W, A.TAPIR_H, 0.55, (p) => A.tapir(p, {})],
      [540, 20, A.TAPIR_W, A.TAPIR_H, 0.55, (p) => A.tapir(p, { mode: "walk", phase: 0.25, curl: -0.4 })],
      [20, 340, A.TAPIR_W, A.TAPIR_H, 0.55, (p) => A.tapir(p, { mode: "reach", curl: 1 })],
      [540, 340, A.TAPIR_W, A.TAPIR_H, 0.55, (p) => A.tapir(p, { mode: "sniff", phase: 0.1 })],
      [20, 660, A.TAPIR_W, A.TAPIR_H, 0.55, (p) => A.tapir(p, { kind: "baby" })],
      [540, 660, A.TAPIR_W, A.TAPIR_H, 0.55, (p) => A.tapir(p, { kind: "malay" })],
      [20, 980, A.TAPIR_W, A.TAPIR_H, 0.55, (p) => A.tapir(p, { mode: "lie", eyes: "closed" })],
      [540, 980, A.TAPIR_W, A.TAPIR_H, 0.55, (p) => A.tapir(p, { kind: "baby", stripes: 0.4, mode: "walk" })],
      [20, 1300, A.HORSE_W, A.HORSE_H, 0.33, (p) => A.horse(p)],
      [330, 1300, A.RHINO_W, A.RHINO_H, 0.33, (p) => A.rhino(p)],
      [700, 1300, A.PIG_W, A.PIG_H, 0.5, (p) => A.pig(p)],
      [20, 1600, A.BAKU_W, A.BAKU_H, 0.38, (p) => A.baku(p, { t: 0.3 })],
      [420, 1620, 360, 220, 0.7, (p) => A.dung(p)],
      [700, 1560, A.SPROUT_W, A.SPROUT_H, 0.8, (p) => A.sprout(p, { g: 1 })],
      [880, 1560, A.SNORK_W, A.SNORK_H, 0.6, (p) => A.snorkel(p)],
      [700, 1780, 360, 360, 0.4, (p) => A.branch(p)],
    ];
    for (const [x, y, w, h, s, d] of items) { g.setTransform(s, 0, 0, s, x, y); g.strokeStyle = "#9ab"; g.lineWidth = 2 / s; g.strokeRect(0, 0, w, h); d(new Pen(g)); }
    g.setTransform(1, 0, 0, 1, 0, 0);
  }, []);
  return <AbsoluteFill><canvas ref={ref} width={1080} height={1920} /></AbsoluteFill>;
};
