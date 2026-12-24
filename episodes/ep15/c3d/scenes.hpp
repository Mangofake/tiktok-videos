// ep15 — El quokka: shot list. qScene(d) picks the scene from GT and draws it.
void qScene(Stage& d) {
  using namespace qk;
  GT = d.frame / 30.f;
  int si = 0; for (int i = 0; i < NS; i++) if (GT >= SC_START[i]) si = i;
  float t = GT - SC_START[si];
  const float* e = EVT[si];
  d.softness = .06f; d.bloom = .08f; d.grain = 1.2f; d.vignette = .25f; d.exposure = .9f;
  MOOD = DAY;
  d.sun({.55f, .8f, .6f}, {0, .5f, 0}, 7.5f);
  QP q; q.t = GT; q.seed = 1;
  auto face = [&](float dist, float hgt, float orbit, float width, float ap) { // camera around the quokka's head
    V h = q.pos + V{0, (1.0f + q.hop) * q.scale, 0};
    return Cam{h + V{dist * sinf(orbit), hgt, dist * cosf(orbit)}, h - V{0, .05f, 0}, width, ap, h};
  };
  auto drift = [&](float a, float b, float dur) { return smooth(a / dur) * b; };

  if (si == S_HOOK) {
    if (t < e[3]) { // hero smile on the beach
      q.yaw = mix(-.5f, .05f, smooth((t - .5f) / 1.2f)); q.smile = .8f; q.tilt = .15f * pulse(1.6f, 2.2f, 2.6f, 3.0f, t);
      beach(d, d.frame); quokka(d, q); shoot(d, face(3.4f - .6f * t / e[3], .3f, -.25f + .1f * t, 2.4f - .5f * t / e[3], 18));
    } else if (t < e[5]) { // a giant hand reaches in; quokka startles
      float r = t - e[3];
      q.brow = .8f; q.open = .6f * smooth(r / .2f); q.eyeL = 1; q.yaw = .35f; q.squash = -.06f * pulse(0, .1f, .3f, .5f, r); q.earPerk = 1;
      q.hop = .12f * arc(.05f, .35f, r);
      beach(d, d.frame); quokka(d, q);
      hand(d, V{2.5f - .85f * smooth(r / 1.2f), 1.55f, .25f}, ry(-pi / 2) * rz(.35f), 1.7f, skin, 0);
      shoot(d, {{.4f, 1.35f, 3.2f}, {.5f, .95f, 0}, 2.6f, 16, {0, 1.05f, .1f}}, kick(r, .05f));
    } else { // push in, smile returns
      float r = t - e[5];
      q.smile = .9f; q.tilt = .12f * sinf(r * 1.2f);
      beach(d, d.frame); quokka(d, q); shoot(d, face(2.2f - .5f * r / 4, .15f, .05f, 1.35f - .25f * r / 4, 24));
    }
  } else if (si == S_QUIEN) {
    if (t < e[2]) { // size of a cat
      q.pos = {-.45f, 0, 0}; q.yaw = .5f; q.face = .2f;
      beach(d, d.frame); quokka(d, q); cat(d, {.5f, 0, 0}, -.3f, GT);
      shoot(d, {{.1f, 1.0f, 4.0f - .4f * t / e[2]}, {0, .65f, 0}, 2.9f, 14, {0, .9f, 0}});
    } else if (t < e[5]) { // mother with joey
      float r = t - e[2];
      q.joey = smooth((t - e[3]) / .6f); q.smile = .85f; q.tilt = -.1f; q.yaw = -.1f + .1f * sinf(r);
      MOOD = GOLD_HR;
      beach(d, d.frame); quokka(d, q);
      shoot(d, {{.3f, .95f, 2.7f - .3f * r / 4}, {0, .72f, 0}, 1.9f - .2f * r / 4, 22, {0, .6f, .3f}});
    } else if (t < e[7]) { // under 5 kg, a bit clumsy: wobble and tumble-hop
      float r = t - e[5];
      q.hop = .3f * arc(.3f, .8f, r) + .15f * arc(1.4f, 1.8f, r); q.squash = -.1f * pulse(.75f, .82f, .9f, 1.0f, r);
      q.tilt = .25f * sinf(r * 5) * pulse(.8f, .9f, 1.3f, 1.5f, r); q.brow = .4f * pulse(.8f, .9f, 1.4f, 1.6f, r);
      q.pos = {-.6f + .5f * smooth(r / 2.5f), 0, 0}; q.yaw = .3f;
      beach(d, d.frame); quokka(d, q);
      shoot(d, {{.2f, .9f, 3.6f}, {-.2f, .75f, 0}, 2.8f, 14, q.pos + V{0, 1, 0}});
    } else if (t < e[9]) { // climbs a tree for leaves
      float r = t - e[7];
      tree(d, {.6f, 0, -.6f}, 3.5f);
      beach(d, d.frame);
      q.pos = {mix(1.15f, 1.4f, smooth(r / 2)), 2.34f, -.38f}; q.face = .7f; q.yaw = -.3f + .3f * sinf(r); q.scale = .65f; q.armUp = .7f; q.open = .4f * pulse(1.3f, 1.5f, 1.8f, 2.0f, r);
      d.ell(LEAF, V{1.05f, 2.95f, -.1f}, {.12f, .05f, .08f}, leaf, rz(.4f), 12);
      quokka(d, q);
      shoot(d, {{2.3f, 2.5f, 2.0f}, {1.2f, 2.75f, -.4f}, 1.7f - .2f * r / 2, 18, {1.3f, 3.0f, -.4f}});
    } else if (t < e[11]) { // map of Australia diorama
      float r = t - e[9];
      MOOD = DAY; studio(d, rgb(0xbfe3ee));
      d.grid(WATER, 60, 60, [&](float u, float v) { V p = {(u - .5f) * 8, -.03f, (v - .5f) * 6}; return Vertex{p, rgb(0x5fc8e0), {p.x, p.z, GT * 30}}; });
      australia(d, {0, 0, 0}, 2.2f, r);
      d.sun({.4f, .9f, .5f}, {0, 0, 0}, 7);
      shoot(d, {{-.8f, 4.6f - .8f * smooth(r / 2.5f), 3.0f - .6f * smooth(r / 2.5f)}, {-.4f - .6f * smooth(r / 2.5f), 0, .1f}, 5.2f - 1.4f * smooth(r / 2.5f), 0, {-1.8f, .3f, .6f}});
    } else { // Rottnest island diorama with lots of quokkas
      float r = t - e[11];
      studio(d, rgb(0xbfe3ee));
      island(d, {0, 0, 0}, 1.6f, GT, 60, 1);
      d.sun({.5f, .85f, .45f}, {0, 0, 0}, 6);
      float o = .4f * r;
      shoot(d, {{3.2f * sinf(o), 2.5f - .3f * r / 5, 3.2f * cosf(o)}, {0, .2f, 0}, 4.2f - .6f * r / 5, 0, {0, .2f, 0}});
    }
  } else if (si == S_NOMBRE) {
    if (t < e[4]) { // 1696: ship arrives
      MOOD = GOLD_HR; d.sun({-.4f, .6f, .7f}, {0, 0, -6}, 24);
      beach(d, d.frame, false);
      ship(d, {-3.5f + 1.2f * t / e[4], -.1f, -11}, .9f, GT);
      for (int i = 0; i < 3; i++) { QP m; m.t = GT; m.seed = i + 3; m.pos = {-.9f + .9f * i, 0, .6f - .4f * (i == 1)}; m.face = pi + .3f * bipolar(i); m.scale = .55f; m.detail = 0; quokka(d, m); }
      shoot(d, {{0, .7f, 4.2f}, {-1.2f, 1.2f, -8}, 5.5f - .8f * t / e[4], 10, {-2.8f, 1.5f, -11}});
    } else if (t < e[8]) { // explorer meets the quokka; then the quokka is offended
      float r = t - e[4];
      MOOD = GOLD_HR;
      beach(d, d.frame, false);
      if (t < e[6]) {
        explorer(d, {.9f, 0, -.3f}, -.6f, GT, smooth((r - .4f) / .4f));
        q.pos = {-.6f, 0, .4f}; q.face = .5f; q.yaw = .4f; q.smile = .8f;
        quokka(d, q);
        shoot(d, {{-.1f, 1.2f, 3.9f}, {.15f, 1.15f, 0}, 2.9f, 12, {.6f, 1.6f, -.3f}});
      } else {
        q.brow = -.9f; q.smile = .3f; q.lid = .3f; q.tilt = .1f; q.yaw = .1f;
        quokka(d, q);
        shoot(d, face(1.9f, .1f, 0, 1.3f, 26), kick(t - e[7], .0f));
      }
    } else { // name sign: island diorama "nest of rats"
      float r = t - e[8];
      studio(d, rgb(0xf1d9b0));
      island(d, {0, 0, 0}, 1.6f, GT, 40, 1);
      d.sun({.5f, .85f, .45f}, {0, 0, 0}, 6);
      shoot(d, {{-2.4f, 2.0f, 3.0f - .4f * r / 3}, {0, .3f, 0}, 3.8f - .5f * r / 3, 0, {0, .3f, 0}});
    }
  } else if (si == S_SONRISA) {
    if (t < e[2]) { // why the smile? slow push in
      q.smile = .9f; q.tilt = .18f * smooth((t - .3f) / .6f);
      beach(d, d.frame); quokka(d, q); shoot(d, face(2.3f - .5f * t / e[2], .1f, .2f, 1.35f - .2f * t / e[2], 26));
    } else if (t < e[5]) { // it's just the shape of its face: deadpan
      q.smile = .7f; q.lid = .35f; q.brow = 0; q.yaw = 0;
      beach(d, d.frame); quokka(d, q); shoot(d, face(1.6f, .05f, 0, 1.0f, 30));
    } else { // heat: panting looks like laughing
      float r = t - e[5];
      MOOD = HOT; d.sun({.35f, .75f, .6f}, {0, .5f, 0}, 7.5f);
      q.open = smooth((t - e[6]) / .3f) * (.6f + .4f * sinf(GT * 14)); q.smile = 1; q.nod = .04f * sinf(GT * 14) * q.open; q.lid = .15f;
      beach(d, d.frame); quokka(d, q);
      shoot(d, face(2.0f - .3f * r / 5, .25f, -.3f + .2f * r / 5, 1.4f, 20));
    }
  } else if (si == S_COLA) {
    if (t < e[4]) { // tail stores fat: glowing tail
      float r = t - e[2];
      q.face = pi * .85f; q.yaw = -.8f; q.glow = smooth(r / .6f) * (t > e[2]);
      beach(d, d.frame); quokka(d, q);
      shoot(d, {{1.6f, 1.0f, 2.4f}, {.1f, .45f, 0}, 2.2f - .3f * t / e[4], 18, {.3f, .3f, .5f}});
    } else if (t < e[7]) { // water from the plants it eats
      float r = t - e[4];
      succulent(d, {.32f, .02f, .45f}, 1, r > 1.6f);
      q.face = -.25f; q.yaw = .35f; q.nod = .25f + .05f * sinf(GT * 9); q.open = .4f + .3f * sinf(GT * 9); q.smile = .8f; q.armUp = 0;
      beach(d, d.frame); quokka(d, q);
      shoot(d, {{1.2f, .9f, 2.2f}, {.2f, .6f, .2f}, 1.7f, 22, {.3f, .5f, .45f}});
    } else if (t < e[10]) { // long time without drinking: sits happily in the sun
      float r = t - e[7];
      MOOD = HOT; d.sun({.35f, .75f, .6f}, {0, .5f, 0}, 7.5f);
      q.smile = .85f; q.yaw = .2f * sinf(r * .8f);
      beach(d, d.frame); quokka(d, q);
      shoot(d, {{-1.5f + .6f * r / 3, .8f, 3.6f}, {0, .7f, 0}, 2.8f, 14, {0, 1, 0}});
    } else if (t < e[12]) { // naps in the shade by day
      float r = t - e[10];
      q.pos = {-1.9f, .02f, -.6f}; q.lid = .95f; q.blink = 0; q.nod = .25f; q.smile = .7f; q.face = .4f;
      beach(d, d.frame); quokka(d, q);
      shoot(d, {{-1.0f, .7f, 2.3f - .3f * r / 2}, {-1.8f, .6f, -.6f}, 2.6f, 18, {-1.8f, .9f, -.5f}});
    } else if (t < e[13]) { // comes out at night to eat
      MOOD = NIGHT; d.sun({-.35f, .6f, .7f}, {0, .5f, 0}, 9); d.exposure = 1.7f;
      q.yaw = .3f; q.open = .3f + .3f * sinf(GT * 9); q.nod = .15f;
      beach(d, d.frame); succulent(d, {.32f, .02f, .45f}, 1, 1); quokka(d, q);
      shoot(d, face(2.6f, .2f, .3f, 1.9f, 18));
    } else { // ominous: the tourists...
      float r = t - e[13];
      MOOD = DUSK; d.sun({-.6f, .4f, .6f}, {0, .5f, 0}, 9); d.exposure = 1.1f;
      q.brow = .9f; q.lid = 0; q.smile = .35f; q.eyeL = sinf(r * 3);
      beach(d, d.frame); quokka(d, q);
      shoot(d, face(2.6f - 1.0f * smooth(r / 3.5f), -.1f, 0, 1.6f - .5f * smooth(r / 3.5f), 24));
    }
  } else if (si == S_PELIGRO) {
    if (t < e[2]) { // "it all starts with that face"
      q.smile = 1; q.tilt = .2f; q.yaw = .1f;
      beach(d, d.frame); quokka(d, q); shoot(d, face(1.5f, .05f, .1f, 1.05f, 30));
    } else if (t < e[6]) { // surrounded by phones, flashes; then bread
      float r = t - e[2];
      q.brow = .8f; q.open = .3f; q.eyeL = sinf(r * 4); q.yaw = .3f * sinf(r * 2);
      beach(d, d.frame); quokka(d, q);
      static const float PX[] = {-1.05f, -.6f, .65f, 1.1f, .95f, -1.4f, 1.45f};
      static const float PY[] = {.75f, 1.45f, 1.5f, .7f, 1.95f, 1.15f, 1.05f};
      for (int i = 0; i < 7; i++) { float in = smooth((r - .12f * i) / .35f);
        V c = {PX[i], PY[i] - 1.2f * (1 - in), 1.4f + .5f * rnd(i)};
        phoneBack(d, c, {0, 1.0f, 0}, .75f, i); }
      if (t > e[5]) hand(d, V{1.5f - .5f * smooth((t - e[5]) / .5f), .75f, .9f}, ry(-2.2f) * rx(.3f), .8f, skin, 2);
      shoot(d, {{0, 1.25f, 3.5f}, {0, 1.05f, 0}, 3.0f, 10, {0, 1.1f, 0}});
    } else if (t < e[8]) { // the famous quokka selfie: posing, tilted head
      q.smile = 1; q.tilt = .3f; q.yaw = .2f; q.armUp = smooth((t - e[6] - .5f) / .4f);
      beach(d, d.frame); quokka(d, q);
      shoot(d, face(1.4f, .3f, .25f, 1.15f, 26));
    } else if (t < e[10]) { // human food makes them sick
      float r = t - e[8];
      q.sick = smooth((r - .3f) / .8f); q.lid = .45f * q.sick; q.brow = .7f * q.sick; q.smile = .5f - .3f * q.sick; q.nod = .15f * q.sick; q.squash = -.05f * q.sick;
      beach(d, d.frame); quokka(d, q);
      d.ell(MATTE, V{.5f, .05f, .5f}, {.12f, .05f, .09f}, rgb(0xd89a52), {}, 14, .3f);
      shoot(d, face(1.9f, .2f, -.2f, 1.35f, 22));
    } else if (t < e[12]) { // claws and bites
      float r = t - e[10];
      q.claw = smooth(r / .3f); q.brow = -1; q.smile = .2f; q.open = .35f * (t > e[11]); q.lid = .2f;
      beach(d, d.frame); quokka(d, q);
      shoot(d, face(1.7f - .3f * r / 2, .0f, 0, 1.25f, 26), kick(t, e[11]));
    } else if (t < e[15]) { // dozens of people treat bites: bandaged hand
      float r = t - e[12];
      MOOD = GOLD_HR;
      beach(d, d.frame); q.pos = {.5f, 0, -.4f}; q.brow = -.5f; q.smile = .4f; q.yaw = -.4f; quokka(d, q);
      hand(d, V{-.9f, 1.0f, .9f}, ry(.9f) * rx(-.5f + .1f * sinf(r * 2)), 1.0f, skin, 0, 1);
      shoot(d, {{-.4f, 1.25f, 3.1f}, {-.2f, .9f, 0}, 2.6f, 14, {-.7f, 1.0f, .8f}});
    } else { // forbidden: keep your hands off
      float r = t - e[15];
      q.smile = .9f; q.armUp = 0; q.yaw = .1f;
      beach(d, d.frame); quokka(d, q);
      shoot(d, face(2.6f - .4f * r / 3, .3f, -.1f, 1.8f, 18));
    }
  } else if (si == S_ZORROS) {
    if (t < e[4]) { // dusk: a fox stalks, the quokka hides
      float r = t - e[0];
      MOOD = DUSK; d.sun({-.5f, .45f, .75f}, {0, .5f, -1}, 12); d.exposure = 1.15f;
      bushland(d, d.frame);
      q.pos = {-.55f, 0, 1.25f}; q.face = .5f; q.yaw = .6f; q.brow = 1; q.smile = .2f; q.open = .15f; q.eyeL = -1; q.squash = -.08f; q.earPerk = 1;
      quokka(d, q);
      fox(d, {1.25f - .45f * smooth(r / 4), 0, -.7f}, -.85f, GT, .35f);
      shoot(d, {{.6f, .8f, 4.0f}, {.3f, .65f, -.2f}, 3.3f - .4f * r / 4, 12, {-.55f, .9f, 1.25f}});
    } else { // vulnerable: island diorama with fewer quokkas, dimming
      float r = t - e[4];
      MOOD = DUSK;
      studio(d, rgb(0xb8a0c8));
      island(d, {0, 0, 0}, 1.6f, GT, int(40 * (1 - .6f * smooth(r / 2.5f))), 1);
      d.sun({-.6f, .5f, .4f}, {0, 0, 0}, 6);
      shoot(d, {{2.6f, 2.4f, 2.6f}, {0, .2f, 0}, 4.0f - .6f * r / 3, 0, {0, .2f, 0}});
    }
  } else { // final + outro: sunset goodbye
    float r = GT - SC_START[S_FINAL];
    MOOD = SUNSET; d.sun({-.4f, .45f, .8f}, {0, .5f, 0}, 9); d.exposure = 1.05f;
    q.smile = 1; q.tilt = .15f * sinf(r * .8f); q.armUp = smooth((r - 4.6f) / .4f); q.yaw = .05f;
    beach(d, d.frame); quokka(d, q);
    shoot(d, face(3.0f - .6f * smooth(r / 8), .35f, -.15f, 2.2f - .5f * smooth(r / 8), 16));
  }
}
