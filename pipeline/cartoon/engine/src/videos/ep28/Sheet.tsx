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
      [20, 20, A.ANT_W, A.ANT_H, 0.5, (p) => A.anteater(p, {})],
      [540, 20, A.ANT_W, A.ANT_H, 0.5, (p) => A.anteater(p, { mode: "walk", phase: 0.25 })],
      [20, 440, A.ANT_W, A.ANT_H, 0.5, (p) => A.anteater(p, { mode: "eat", tongue: 1, phase: 0.2 })],
      [540, 440, A.ANT_W, A.ANT_H, 0.5, (p) => A.anteater(p, { mode: "rear", eyes: "wide" })],
      [20, 860, A.ANT_W, A.ANT_H, 0.5, (p) => A.anteater(p, { mode: "sleep", blanket: 1 })],
      [540, 860, A.ANT_W, A.ANT_H, 0.5, (p) => A.anteater(p, { mode: "stand", rider: true })],
      [20, 1300, A.ANT_W, A.ANT_H, 0.5, (p) => A.anteater(p, { mode: "sleep", blanket: 0 })],
      [540, 1300, 400, 420, 0.6, (p) => A.mound(p, { open: 1 })],
      [800, 1300, 200, 120, 1, (p) => A.ants(p, 0.3)],
      [540, 1600, A.JAG_W, A.JAG_H, 0.4, (p) => A.jaguar(p, { crouch: 0.5 })],
    ];
    for (const [x, y, w, h, s, d] of items) { g.setTransform(s, 0, 0, s, x, y); g.strokeStyle = "#9ab"; g.lineWidth = 2 / s; g.strokeRect(0, 0, w, h); d(new Pen(g)); }
    g.setTransform(1, 0, 0, 1, 0, 0);
  }, []);
  return <AbsoluteFill><canvas ref={ref} width={1080} height={1920} /></AbsoluteFill>;
};
