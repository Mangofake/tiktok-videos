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
      [20, 20, A.CAPY_W, A.CAPY_H, 0.55, (p) => A.capybara(p, {})],
      [540, 20, A.CAPY_W, A.CAPY_H, 0.55, (p) => A.capybara(p, { mode: "walk", phase: 0.25 })],
      [20, 340, A.CAPY_W, A.CAPY_H, 0.55, (p) => A.capybara(p, { mode: "graze" })],
      [540, 340, A.CAPY_W, A.CAPY_H, 0.55, (p) => A.capybara(p, { mode: "teeth" })],
      [20, 660, A.CAPY_W, A.CAPY_H, 0.55, (p) => A.capybara(p, { mode: "lie", eyes: "closed" })],
      [540, 660, A.CAPY_W, A.CAPY_H, 0.55, (p) => A.capybara(p, { mode: "chew", wet: true })],
      [20, 980, A.JAG_W, A.JAG_H, 0.48, (p) => A.jaguar(p, {})],
      [560, 980, A.DOG_W, A.DOG_H, 0.45, (p) => A.dog(p)],
      [20, 1300, A.BEAVER_W, A.BEAVER_H, 0.45, (p) => A.beaver(p)],
      [340, 1300, A.CUY_W, A.CUY_H, 0.6, (p) => A.cuy(p)],
      [600, 1290, A.DUCK_W, A.DUCK_H, 0.5, (p) => A.duck(p)],
      [800, 1290, A.BIRD_W, A.BIRD_H, 0.8, (p) => A.bird(p)],
      [20, 1520, 520, 520, 0.6, (p) => A.webbedFoot(p)],
      [340, 1560, 420, 520, 0.6, (p) => A.letter(p)],
      [600, 1560, 520, 300, 0.7, (p) => A.plate(p)],
      [600, 1760, 320, 160, 0.7, (p) => A.pellets(p)],
      [880, 1500, 600, 1000, 0.32, (p) => bodyFront(p, { jacket: "#2b2731", pants: "#2b2731", boots: "#241726", hat: "hair", hair: "#4a3426" }, { mode: "stand", expr: "neutral", seed: 3 })],
      [880, 1700, 600, 1000, 0.32, (p) => bodyFront(p, { jacket: "#3f7a4a", pants: "#3b3f52", boots: "#241726", hat: "cap", cap: "#e2a33c" }, { mode: "stand", expr: "smile", seed: 5 })],
    ];
    for (const [x, y, w, h, s, d] of items) { g.setTransform(s, 0, 0, s, x, y); g.strokeStyle = "#9ab"; g.lineWidth = 2 / s; g.strokeRect(0, 0, w, h); d(new Pen(g)); }
    g.setTransform(1, 0, 0, 1, 0, 0);
  }, []);
  return <AbsoluteFill><canvas ref={ref} width={1080} height={1920} /></AbsoluteFill>;
};
