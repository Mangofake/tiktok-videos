// ep19 — El wómbat: shot list. qScene(d) picks the scene from GT and draws it.
void qScene(Stage& d) {
  using namespace qk;
  GT = d.frame / 30.f;
  int si = 0; for (int i = 0; i < NS; i++) if (GT >= SC_START[i]) si = i;
  float t = GT - SC_START[si];
  const float* e = EVT[si];
  d.softness = .06f; d.bloom = .08f; d.grain = 1.2f; d.vignette = .25f; d.exposure = .9f;
  MOOD = DAY;
  d.sun({.55f, .8f, .6f}, {0, .5f, 0}, 7.5f);
  WP w; w.t = GT; w.seed = 1;
  auto headOf = [&](const WP& q) { return q.pos + ry(q.face) * V{0, .5f + q.hop, .62f} * q.scale; };
  auto face = [&](float dist, float hgt, float orbit, float width, float ap) { // camera in front of the wombat's head
    V h = headOf(w);
    V eye = h + ry(w.face + orbit) * V{0, hgt, dist};
    return Cam{eye, h - V{0, .06f, 0}, width, ap, h};
  };
  auto rear = [&](float dist, float hgt, float orbit, float width, float ap) { // camera behind, looking at the rump
    V r = w.pos + ry(w.face) * V{0, .32f, -.5f} * w.scale;
    V eye = r + ry(w.face + pi + orbit) * V{0, hgt, dist};
    return Cam{eye, r, width, ap, r};
  };
  auto night = [&]() { MOOD = NIGHT; d.sun({-.35f, .6f, .7f}, {0, .5f, 0}, 9); d.exposure = 1.7f; };

  if (si == S_HOOK) {
    if (t < e[1]) { // waddles toward camera
      w.walk = 1; w.pos = {0, 0, -1.2f + .35f * t};
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, face(2.4f - .3f * t, .05f, .25f, 1.9f, 16));
    } else if (t < e[3]) { // turns: the armoured rump
      float r = t - e[1];
      w.face = mix(0.f, pi * .85f, smooth(r / .9f)); w.shield = smooth((r - .7f) / .4f);
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, {{.5f, .9f, 2.4f}, {0, .4f, 0}, 1.9f - .3f * smooth(r / 2), 18, {0, .4f, -.3f}}, kick(t, e[2]));
    } else if (t < e[5]) { // backward pouch: joey peeks out between the hind legs
      float r = t - e[3];
      w.face = pi; w.joey = smooth((r - .3f) / .6f);
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, rear(1.7f - .2f * r / 2, -.12f, .35f, 1.25f, 22));
    } else if (t < e[9]) { // mystery: a single cube on a rock
      float r = t - e[5];
      MOOD = GOLD_HR;
      bushland(d, d.frame, false);
      d.ell(MATTE, {.35f, .1f, .5f}, {.35f, .2f, .3f}, rgb(0x8a7c6c), ry(.4f), 20, .2f);
      poopCube(d, {.3f, .26f, .5f}, .06f, .3f);
      w.pos = {-.5f, 0, -.6f}; w.face = .6f; w.yaw = .2f; w.nod = .1f;
      wombat(d, w);
      shoot(d, {{.7f + .2f * r / 4, .6f, 2.2f - .4f * smooth(r / 4)}, {.1f, .3f, .2f}, 1.5f - .3f * smooth(r / 4), 22, {.3f, .32f, .5f}}, kick(t, e[8]));
    } else { // hero: hello, wombat
      float r = t - e[9];
      w.tilt = .12f * sinf(r * 1.3f); w.yaw = .15f * sinf(r * .7f);
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, face(1.9f - .4f * smooth(r / 5), .1f, -.3f + .15f * r / 5, 1.35f - .25f * smooth(r / 5), 22));
    }
  } else if (si == S_DATO1) {
    if (t < e[2]) { // looks slow: side view, lazy waddle
      w.walk = .7f; w.face = pi / 2; w.pos = {-.6f + .18f * t, 0, 0}; w.lid = .3f;
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, {{w.pos.x + .2f, .6f, 2.8f}, {w.pos.x + .1f, .38f, 0}, 2.2f, 14, w.pos + V{0, .4f, 0}});
    } else if (t < e[5]) { // map: south-east Australia
      float r = t - e[2];
      studio(d, rgb(0xbfe3ee));
      d.grid(WATER, 60, 60, [&](float u, float v) { V p = {(u - .5f) * 8, -.03f, (v - .5f) * 6}; return Vertex{p, rgb(0x5fc8e0), {p.x, p.z, GT * 30}}; });
      australia(d, {0, 0, 0}, 2.2f, r, .55f, .55f);
      d.sun({.4f, .9f, .5f}, {0, 0, 0}, 7);
      float k = smooth(r / 2.5f);
      shoot(d, {{.4f, 4.6f - 1.2f * k, 3.0f - .4f * k}, {.3f + .6f * k, 0, .3f + .6f * k}, 5.2f - 1.8f * k, 0, {1.2f, .3f, 1.2f}});
    } else if (t < e[9]) { // about 1 metre: next to a ruler
      float r = t - e[5];
      w.face = pi / 2; w.pos = {0, 0, 0}; w.yaw = .5f * smooth((r - 1) / .5f);
      bushland(d, d.frame, false); wombat(d, w);
      ruler(d, {-.55f, .03f, .45f}, {.75f, .03f, .45f}, .035f);
      shoot(d, {{.1f, .75f, 2.6f - .2f * r / 4}, {.1f, .3f, 0}, 2.0f, 14, {.1f, .4f, 0}});
    } else if (t < e[12]) { // a furry barrel with short legs: chubby wobble
      float r = t - e[9];
      w.face = .5f; w.squash = .05f * sinf(r * 6) * pulse(0, .3f, 1.6f, 2.2f, r); w.yaw = -.3f;
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, face(2.0f, .45f, .5f, 1.6f, 18));
    } else if (t < e[13]) { // startle!
      float r = t - e[12];
      w.startle = smooth(r / .15f); w.hop = .1f * arc(0, .35f, r); w.open = .5f;
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, face(1.5f, .05f, .1f, 1.1f, 26), kick(r, 0));
    } else if (t < e[18]) { // runs: 40 km/h, camera tracking
      float r = t - e[13];
      w.run = 1; w.face = pi / 2; w.pos = {-2 + 2.2f * r, 0, 0};
      bushland(d, d.frame, false); wombat(d, w);
      for (int i = 0; i < 8; i++) { // dust puffs
        float pp = fmodf(r * 2.5f + i / 8.f, 1.f);
        V p = w.pos + V{-.5f - 1.2f * pp, .05f + .2f * pp, .2f * bipolar(i)};
        d.ell(FOG, p, gray(.06f + .15f * pp), rgb(0xc8a27a), {}, 10);
      }
      shoot(d, {{w.pos.x - .2f, .45f, 2.4f}, {w.pos.x + .2f, .35f, 0}, 2.0f, 12, w.pos + V{0, .4f, 0}}, .004f);
    } else if (t < e[22]) { // heads into the burrow
      float r = t - e[18];
      MOOD = GOLD_HR;
      bushland(d, d.frame, false); burrow(d, {0, 0, -.3f}, 0, 1);
      float k = smooth(r / 2.6f);
      w.walk = 1; w.face = pi; w.pos = {0, -.25f * smooth((r - 1.8f) / .8f), 1.4f - 1.4f * k};
      wombat(d, w);
      shoot(d, {{1.4f, 1.1f, 2.9f}, {0, .25f, .2f}, 2.6f, 12, {0, .3f, .3f}});
    } else { // pops its head out of the burrow (follow line)
      float r = t - e[22];
      MOOD = GOLD_HR;
      bushland(d, d.frame, false); burrow(d, {0, 0, -.3f}, 0, 1);
      w.pos = {0, -.42f + .18f * smooth(r / .5f), -.38f}; w.face = 0; w.tilt = .15f * sinf(r * 1.5f);
      wombat(d, w);
      shoot(d, {{.15f, .45f, 2.0f}, {0, .12f, .2f}, 1.4f, 20, {0, .2f, .3f}});
    }
  } else if (si == S_DATO2) {
    if (t < e[2]) { // an excavator: digging, dirt flies
      w.dig = 1; w.face = pi / 2; w.pitch = .12f; w.nod = .2f;
      bushland(d, d.frame, false);
      shoot(d, {{.6f, .7f, 2.6f}, {0, .3f, 0}, 2.0f - .2f * t / e[2], 14, {.3f, .3f, 0}});
      wombat(d, w);
    } else if (t < e[7]) { // claws close-up, one metre a night
      float r = t - e[2];
      w.dig = 1; w.pitch = .12f; w.nod = .25f; w.face = -.4f;
      MOOD = GOLD_HR;
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, {{.9f, .45f, 2.3f}, {-.05f, .2f, .3f}, 1.6f - .2f * r / 4, 22, {-.1f, .15f, .5f}});
    } else if (t < e[12]) { // cutaway diorama: a 30 m tunnel longer than a basketball court
      float r = t - e[7];
      studio(d, rgb(0xcde8d8));
      d.box(MATTE, {0, -.6f, -.3f}, {4, .6f, .3f}, rgb(0x8a5a38));
      d.grid(MATTE, 40, 4, [&](float u, float v) { V p = {(u - .5f) * 8, .005f, -.6f * v}; return Vertex{p, rgb(0x6f9a48), p}; });
      d.loft(MATTE, 60, 16, [&](float u) { float x = -3.6f + 7.2f * u; V p = {x, -.55f + .15f * sinf(x * 1.3f), 0}; return Vertex{p, rgb(0x24160d), V{.17f, .17f, 0}}; });
      float ck = smooth((r - .6f) / .8f);
      d.box(MATTE, {0, .01f + .01f * ck, -.3f}, {3.35f, .01f * ck + .001f, .28f}, rgb(0xd9853b));
      if (ck > .5f) {
        for (float x : {-3.33f, 0.f, 3.33f}) d.box(BRIGHT, {x, .025f, -.3f}, {.03f, .004f, .27f}, white);
        for (float z : {-.03f, -.57f}) d.box(BRIGHT, {0, .025f, z}, {3.35f, .004f, .03f}, white);
      }
      WP m = w; m.scale = .3f; m.face = pi / 2; m.walk = 1; m.pos = {-3.4f + 6.6f * smooth(r / 4), 0, .22f};
      m.pos.y = -.55f + .15f * sinf(m.pos.x * 1.3f) - .1f; m.detail = 0;
      wombat(d, m);
      d.sun({.3f, .9f, .6f}, {0, 0, 0}, 9);
      float k = smooth(r / 4);
      shoot(d, {{-5.2f + 1.0f * k, 1.6f + .6f * k, 3.4f + .4f * k}, {.2f, -.3f, -.2f}, 3.6f + .4f * k, 0, {0, -.3f, 0}});
    } else { // front teeth never stop growing
      float r = t - e[12];
      w.teeth = smooth(r / .4f); w.open = .3f; w.yaw = .1f * sinf(r);
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, face(1.2f - .2f * r / 4, -.2f, .2f, .9f - .1f * r / 4, 30));
    }
  } else if (si == S_DATO3) {
    if (t < e[3]) { // the backward pouch
      w.face = pi * .7f; w.walk = .4f;
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, rear(2.2f - .3f * t / e[3], .2f, -.4f, 1.8f, 16));
    } else if (t < e[7]) { // mother carries the joey in the pouch
      float r = t - e[3];
      MOOD = GOLD_HR;
      w.face = pi; w.joey = smooth((r - .3f) / .5f);
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, rear(1.4f - .2f * r / 4, -.15f, -.3f, 1.0f, 26));
    } else if (t < e[10]) { // not upward...
      float r = t - e[7];
      w.face = pi / 2;
      bushland(d, d.frame, false); wombat(d, w);
      arrow3d(d, {-.15f, .75f, .1f}, {0, 1, 0}, .55f, red);
      d.bar(BRIGHT, {-.45f, .85f, .15f}, {.15f, 1.35f, .15f}, .035f * smooth((r - .8f) / .2f) + .001f, rgb(0xe02828), 8);
      shoot(d, {{0, .8f, 2.6f}, {0, .55f, 0}, 2.0f, 14, {0, .6f, 0}});
    } else if (t < e[13]) { // ...but backward
      float r = t - e[10];
      w.face = pi / 2; w.joey = 1;
      bushland(d, d.frame, false); wombat(d, w);
      arrow3d(d, {-.45f, .2f, .35f}, {-1, 0, 0}, .55f * smooth(r / .3f) + .01f, rgb(0x45c060));
      shoot(d, {{-.5f, .35f, 2.2f}, {-.35f, .3f, 0}, 1.7f, 18, {-.4f, .2f, 0}}, kick(r, 0));
    } else if (t < e[17]) { // digging: dirt flies backward
      float r = t - e[13];
      w.dig = 1; w.face = pi / 2; w.pitch = .12f; w.nod = .2f;
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, {{-.3f, .6f, 2.4f - .2f * r / 4}, {-.2f, .35f, 0}, 2.2f, 14, {0, .3f, 0}});
    } else if (t < e[20]) { // the joey stays clean
      float r = t - e[17];
      w.dig = 1; w.face = pi * .85f; w.pitch = .12f; w.nod = .2f; w.joey = 1;
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, rear(1.7f, .05f, -.75f, 1.3f, 22));
    } else { // tease: the rump turns to camera
      float r = t - e[20];
      w.face = pi; w.shield = smooth((r - .8f) / .5f);
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, rear(2.0f - .5f * smooth(r / 3), .25f, .1f, 1.5f - .3f * smooth(r / 3), 20));
    }
  } else if (si == S_DATO4) {
    if (t < e[7]) { // hard cartilage rump: glinting armour
      w.face = pi; w.shield = 1; w.yaw = .3f * sinf(t * .8f);
      MOOD = GOLD_HR;
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, rear(1.5f - .2f * t / e[7], .15f, .35f - .25f * t / e[7], 1.15f, 24));
    } else if (t < e[9]) { // a predator stalks at dusk
      float r = t - e[7];
      MOOD = DUSK; d.sun({-.5f, .45f, .75f}, {0, .5f, -1}, 12); d.exposure = 1.15f;
      bushland(d, d.frame, false);
      w.pos = {-.75f, 0, .4f}; w.face = 1.0f; w.startle = 1; w.yaw = .3f;
      wombat(d, w);
      fox(d, {1.1f - .3f * smooth(r / 2), 0, -.5f}, -2.0f, GT, .35f);
      shoot(d, {{0, .9f, 4.6f}, {.1f, .4f, 0}, 3.4f, 10, {0, .45f, 0}});
    } else if (t < e[13]) { // dives into the burrow and plugs it with the rump
      float r = t - e[9];
      MOOD = DUSK; d.sun({-.5f, .45f, .75f}, {0, .5f, -1}, 12); d.exposure = 1.15f;
      bushland(d, d.frame, false); burrow(d, {0, 0, -.3f}, 0, 1);
      float k = smooth(r / 1.6f);
      w.run = 1 - k; w.walk = 1; w.face = pi; w.pos = {0, -.22f * k, 1.2f - 1.15f * k}; w.shield = smooth((r - 1.6f) / .4f);
      wombat(d, w);
      shoot(d, {{.6f, .75f, 2.8f}, {0, .25f, .1f}, 2.1f, 14, {0, .3f, .2f}});
    } else if (t < e[16]) { // fluffy armoured door
      float r = t - e[13];
      MOOD = DUSK; d.sun({-.5f, .45f, .75f}, {0, .5f, -1}, 12); d.exposure = 1.15f;
      bushland(d, d.frame, false); burrow(d, {0, 0, -.3f}, 0, 1);
      w.face = pi; w.pos = {0, -.22f, .05f}; w.shield = 1;
      wombat(d, w);
      shoot(d, {{.25f, .4f, 1.7f - .2f * r / 3}, {0, .15f, .1f}, 1.15f, 24, {0, .15f, -.2f}});
    } else if (t < e[19]) { // the fox noses it and bounces off
      float r = t - e[16];
      MOOD = DUSK; d.sun({-.5f, .45f, .75f}, {0, .5f, -1}, 12); d.exposure = 1.15f;
      bushland(d, d.frame, false); burrow(d, {0, 0, -.3f}, 0, 1);
      w.face = pi; w.pos = {0, -.22f, .05f}; w.shield = 1; w.squash = .04f * pulse(.8f, .9f, 1.0f, 1.2f, r);
      wombat(d, w);
      float fz = 1.4f - .45f * arc(0, 1.0f, min(r, 1.0f)) * (r < 1) + .4f * smooth((r - 1) / .3f) * (r >= 1);
      if (r < 1) fz = 1.45f - .5f * smooth(r / .9f);
      fox(d, {.15f, 0, fz}, pi, GT, .2f);
      shoot(d, {{2.6f, 1.0f, 1.9f}, {0, .25f, .5f}, 2.5f, 12, {0, .3f, .5f}}, kick(r, .95f));
    } else { // ominous push in on the rump
      float r = t - e[19];
      MOOD = SUNSET; d.sun({-.4f, .45f, .8f}, {0, .5f, 0}, 9); d.exposure = 1.05f;
      w.face = pi; w.shield = .4f; w.yaw = .2f;
      bushland(d, d.frame, false); wombat(d, w);
      shoot(d, rear(2.2f - 1.0f * smooth(r / 3.5f), .1f, 0, 1.6f - .5f * smooth(r / 3.5f), 22));
    }
  } else if (si == S_DATO5) {
    if (t < e[5]) { // night: a cube drops onto the log
      night();
      bushland(d, d.frame, false);
      logProp(d, {-1.4f, .25f, 0}, {1.4f, .25f, 0}, .25f);
      w.face = pi / 2; w.pos = {.2f, .48f, 0}; w.scale = .8f;
      wombat(d, w);
      float drop = smooth((t - e[3] + .3f) / .35f);
      V cp = {-.32f, .5f + .25f * (1 - drop) + .06f * (1 - drop), 0};
      if (t > e[3] - .3f) poopCube(d, cp, .05f, .4f);
      if (t < e[4]) shoot(d, {{-.3f, 1.5f, 2.6f}, {-.1f, .55f, 0}, 2.0f, 14, {-.1f, .6f, 0}});
      else shoot(d, {{-.8f, .85f, .9f}, {-.32f, .57f, 0}, .6f, 28, {-.32f, .57f, 0}}, kick(t, e[4]));
    } else if (t < e[10]) { // 80 to 100 a night, about 2 cm
      float r = t - e[5];
      night();
      bushland(d, d.frame, false);
      d.ell(MATTE, {0, .05f, 0}, {1.1f, .3f, .7f}, rgb(0x6e655c), ry(.2f), 26, .15f);
      int n = int(24 * smooth(r / 3.5f));
      for (int i = 0; i < n; i++) poopCube(d, {-.75f + .15f * (i % 10) + .03f * bipolar(i), .3f + .02f * rnd(i), -.25f + .17f * (i / 10)}, .05f, rnd(i * 3) * 2);
      w.pos = {.9f, 0, -.9f}; w.face = -.6f; w.scale = .9f;
      wombat(d, w);
      shoot(d, {{.2f, 1.3f, 2.0f}, {0, .3f, 0}, 1.9f - .2f * r / 4, 18, {0, .35f, 0}});
    } else if (t < e[19]) { // digestion: up to 14 days through a long gut; the walls shape the cube
      float r = t - e[10];
      studio(d, rgb(0xf3d6d0));
      auto gut = [&](float u) { return V{-1.6f + 3.2f * u, .9f + .35f * sinf(u * tau * 1.5f), .2f * cosf(u * tau * 1.5f)}; };
      float pos = smooth(r / (e[19] - e[10]));
      d.loft(GLAZE, 80, 24, [&](float u) {
        float sqz = 1 - .25f * expf(-sq(u - pos) * 400);
        float rr = .2f * sqz;
        return Vertex{gut(u), mix(rgb(0xe89a9a), rgb(0xd06a70), .5f + .5f * sinf(u * 60)), V{rr, rr, 0}}; });
      V bp = gut(pos) + V{0, 0, .25f};
      float cube = smooth((pos - .35f) / .4f);
      V col = mix(rgb(0x7a5a3a), rgb(0x5b402b), cube);
      if (cube < .5f) d.ell(MATTE, bp, gray(.11f), col, {}, 20);
      else d.box(MATTE, bp, gray(.085f), col, ry(r * .5f) * rx(.3f));
      d.sun({.3f, .8f, .7f}, {0, .9f, 0}, 6);
      shoot(d, {{bp.x * .6f, .95f, 3.0f - .6f * smooth((r - 4) / 2)}, {bp.x * .8f, .9f, 0}, 2.6f - .8f * smooth((r - 4) / 2), 0, bp});
    } else if (t < e[24]) { // marks territory on rocks and logs
      float r = t - e[19];
      MOOD = GOLD_HR;
      bushland(d, d.frame, false);
      d.ell(MATTE, {0, .05f, 0}, {.9f, .35f, .6f}, rgb(0x857868), ry(.3f), 26, .15f);
      for (int i = 0; i < 5; i++) poopCube(d, {-.4f + .14f * i, .36f, .05f * bipolar(i)}, .05f, i);
      w.pos = {1.0f, 0, .4f}; w.face = -1.2f; w.yaw = .3f;
      wombat(d, w);
      shoot(d, {{-.6f + .3f * r / 4, 1.2f, 3.4f}, {.25f, .35f, 0}, 2.8f, 14, {-.2f, .4f, 0}});
    } else if (t < e[26]) { // cube stays, ball rolls off the slanted log
      float r = t - e[24];
      MOOD = GOLD_HR;
      bushland(d, d.frame, false);
      M tilt = rz(-.25f);
      logProp(d, tilt * V{-1.0f, 0, 0} + V{0, .5f, 0}, tilt * V{1.0f, 0, 0} + V{0, .5f, 0}, .2f);
      d.box(MATTE, tilt * V{.25f, .26f, .08f} + V{0, .5f, 0}, gray(.06f), rgb(0x5b402b), tilt);
      float roll = .5f * r * r;
      V bp = tilt * V{-.3f + roll * 1.4f, .2f, -.1f} + V{0, .5f, 0};
      if (roll > 1.0f) bp.y -= 2 * sq(roll - 1.0f);
      d.ell(GLAZE, bp, gray(.06f), rgb(0xd84040), {}, 16);
      shoot(d, {{.2f, 1.3f, 3.4f}, {.1f, .45f, 0}, 2.6f, 12, {0, .55f, 0}});
    } else { // Ig Nobel 2019: a golden trophy with a cube on top
      float r = t - e[26];
      MOOD = SUNSET; d.exposure = 1.05f;
      studio(d, rgb(0x2b2140));
      d.sun({.3f, .9f, .6f}, {0, .6f, 0}, 5);
      trophy(d, {0, 0, 0}, 1.f, r);
      w.pos = {.95f, 0, .35f}; w.face = -.6f; w.tilt = .12f * sinf(r * 1.5f);
      wombat(d, w);
      for (int i = 0; i < 18; i++) { // confetti
        float pp = fmodf(r * .4f + rnd(i), 1.f);
        d.ell(BRIGHT, {bipolar(i * 3) * 1.2f, 2.4f - 2.4f * pp, bipolar(i * 7) * .5f}, gray(.02f), i % 3 ? rgb(0xffd25a) : rgb(0x6ad0ff), ry(pp * 9), 6);
      }
      shoot(d, {{-.1f + .3f * r / 5, 1.3f, 3.8f - .4f * smooth(r / 4)}, {.45f, .65f, 0}, 3.0f - .3f * smooth(r / 4), 10, {0, .9f, 0}});
    }
  } else { // outro: sunset goodbye
    float r = t;
    MOOD = SUNSET; d.sun({-.4f, .45f, .8f}, {0, .5f, 0}, 9); d.exposure = 1.05f;
    w.tilt = .15f * sinf(r * .8f); w.nod = -.1f * pulse(4.2f, 4.5f, 4.8f, 5.1f, r);
    bushland(d, d.frame, false); wombat(d, w);
    shoot(d, face(2.6f - .5f * smooth(r / 6), .3f, -.2f, 1.9f - .4f * smooth(r / 6), 18));
  }
}
