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
      [20, 20, A.ARM_W, A.ARM_H, 0.5, (p) => A.armadillo(p, {})],
      [540, 20, A.ARM_W, A.ARM_H, 0.5, (p) => A.armadillo(p, { mode: "walk", phase: 0.25 })],
      [20, 360, A.ARM_W, A.ARM_H, 0.5, (p) => A.armadillo(p, { mode: "sniff", phase: 0.2 })],
      [540, 360, A.ARM_W, A.ARM_H, 0.5, (p) => A.armadillo(p, { mode: "dig", phase: 0.1 })],
      [20, 700, A.ARM_W, A.ARM_H, 0.5, (p) => A.armadillo(p, { mode: "jump" })],
      [540, 700, A.ARM_W, A.ARM_H, 0.5, (p) => A.armadillo(p, { mode: "float", wet: true })],
      [20, 1040, A.ARM_W, A.ARM_H, 0.5, (p) => A.armadillo(p, { mode: "bend", bend: 1, eyes: "wide" })],
      [540, 1040, A.ARM_W, A.ARM_H, 0.5, (p) => A.armadillo(p, { kind: "three" })],
      [20, 1380, A.ARM_W, A.ARM_H, 0.5, (p) => A.armadillo(p, { kind: "baby" })],
      [540, 1380, 520, 520, 0.5, (p) => A.triBall(p, { close: 1 })],
      [800, 1380, 520, 520, 0.5, (p) => A.triBall(p, { close: 0.3 })],
      [20, 1700, A.CROC_W, A.CROC_H, 0.35, (p) => A.croc(p, {})],
      [500, 1650, 600, 520, 0.4, (p) => A.table(p)],
      [780, 1650, 300, 320, 0.6, (p) => A.football(p, {})],
      [20, 1600, A.ARM_W, A.ARM_H, 0.3, (p) => A.armadillo(p, { mode: "stand", puff: 0.6 })],
    ];
    for (const [x, y, w, h, s, d] of items) { g.setTransform(s, 0, 0, s, x, y); g.strokeStyle = "#9ab"; g.lineWidth = 2 / s; g.strokeRect(0, 0, w, h); d(new Pen(g)); }
    g.setTransform(1, 0, 0, 1, 0, 0);
  }, []);
  return <AbsoluteFill><canvas ref={ref} width={1080} height={1920} /></AbsoluteFill>;
};
