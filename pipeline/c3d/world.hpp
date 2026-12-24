// Animalario 3D library: moods, sky + shading, the quokka rig (reusable template for new animals), props and worlds.
// Built on the 3d-animator skill engine (loom.hpp/light.hpp, MIT, see LICENSE_*.txt). y up, z toward camera, 30 fps.
// Add every new animal/prop/world here so later episodes can reuse it.
enum { DAY = 0, GOLD_HR, HOT, DUSK, NIGHT, SUNSET };
int MOOD = DAY;
float GT = 0; // global time (s)

namespace qk {
V fur = rgb(0x93694a), furDark = rgb(0x5e4430), belly = rgb(0xd2b28e), muzzle = rgb(0xe6cdaa), coal = rgb(0x1d1512),
  pink = rgb(0xdb8f88), sand = rgb(0xe3c99a), sandWet = rgb(0xc8ab7c), leaf = rgb(0x5d8a3a), leafDark = rgb(0x355e2c),
  rock = rgb(0xb9a68c), skin = rgb(0xf0c09a), red = rgb(0xd63b32);

float s_(float y) { return smooth((.4f - y) / 1.1f); }
float blinkAt(float t, float seed) { // periodic blinks
  float p = 3.1f + 1.3f * rnd(uint32_t(seed * 7 + 3));
  float ph = fmodf(t + seed, p);
  return pulse(0, .05f, .08f, .14f, ph);
}

struct QP {
  V pos{0, 0, 0};
  float face = 0, scale = 1, t = 0, seed = 0;
  float yaw = 0, tilt = 0, nod = 0;
  float smile = .65f, open = 0, brow = 0, lid = 0, blink = -1; // blink<0 => automatic
  float hop = 0, squash = 0, armUp = 0, armR = 0, claw = 0;
  float sick = 0, glow = 0, joey = 0, eyeL = 0, earPerk = 0, detail = 1;
};

struct Rig {
  QP p; M R; V base;
  float sx, sy;
  Rig(const QP& q) : p(q) {
    R = ry(q.face);
    float br = sinf(q.t * tau * .9f + q.seed);
    sy = 1 + q.squash + .012f * br; sx = 1 - .5f * q.squash;
    base = q.pos + V{0, q.hop, 0};
  }
  V Q(V l) const { return base + R * (V{l.x * sx, l.y * sy, l.z * sx} * p.scale); }
};

void quokka(Stage& d, const QP& q) {
  Rig r(q);
  float s = q.scale;
  int hi = q.detail > .5f ? 1 : 0;
  V furC = mix(fur, rgb(0x8f8a52), .45f * q.sick), bellyC = mix(belly, rgb(0xc6c08a), .4f * q.sick);
  // body
  d.globe(HIDE, hi ? 56 : 18, hi ? 36 : 12, [&](V u, float, float) {
    float y = u.y;
    float wide = .31f + .07f * s_(y) - .07f * smooth((y - .2f) / .7f);
    V p = {u.x * wide, .46f + .46f * y, u.z * (wide - .01f)};
    float rr = noise(u * 7);
    p = p * (1 + .02f * rr);
    float bel = smooth((u.z - .12f * fabsf(u.x) - .35f) / .45f) * smooth((.75f - y) / .55f);
    V col = mix(furC, furDark, .35f * smooth((-u.z + .3f * y - .2f) / .7f));
    col = mix(col, bellyC, .85f * bel);
    return Vertex{r.Q(p), col, p * 3};
  });
  // fur tufts on the body sides and back
  if (hi) for (int i = 0; i < 46; i++) {
    float a = tau * rnd(i * 13 + 1), y = -.2f + .9f * rnd(i * 13 + 2);
    if (cosf(a) > .55f) continue; // keep the belly clean
    float wide = .31f + .07f * s_(y) - .07f * smooth((y - .2f) / .7f);
    V n = {sinf(a), 0, cosf(a)};
    V p0 = {n.x * wide * .97f, .46f + .46f * y, n.z * wide * .97f};
    V tip = p0 + n * (.018f + .01f * rnd(i)) + V{0, -.06f, 0};
    d.path(HIDE, r.Q(p0 - n * .01f), r.Q(p0 + n * .01f), r.Q(mix(p0, tip, .7f)), r.Q(tip), .03f * s, .004f * s, mix(furC, furDark, .2f * rnd(i * 5)), 5, 5);
  }
  // head
  V neck = {0, .96f, .06f};
  M HB = r.R * ry(q.yaw) * rz(-q.tilt) * rx(q.nod - .05f);
  auto H = [&](V l) { V w = neck + ry(q.yaw) * rz(-q.tilt) * rx(q.nod - .05f) * (l * 1.28f); return r.Q(w); };
  d.globe(HIDE, hi ? 52 : 16, hi ? 34 : 10, [&](V u, float, float) {
    V p = {u.x * .27f, u.y * .235f + .02f, u.z * .25f};
    p.x *= 1 + .08f * smooth((-u.y + .1f) / .6f); // chubby cheeks
    float rr = noise(u * 9);
    p = p * (1 + .015f * rr);
    V col = mix(furC, furDark, .25f * smooth((u.y - .3f) / .7f));
    return Vertex{H(p), col, p * 3};
  });
  if (hi) { // cheek and crown tufts
    for (int i = 0; i < 26; i++) {
      float a = (rnd(i * 3 + 9) - .5f) * 2.4f, side = i % 2 ? 1.f : -1.f;
      V p0, dir;
      if (i < 14) { p0 = {side * .24f, -.06f + .05f * a, .06f + .04f * a}; dir = {side * .04f, -.035f, 0}; }
      else { p0 = {.12f * a, .225f, -.02f + .05f * rnd(i)}; dir = {.01f * a, .025f, -.05f}; }
      d.path(HIDE, H(p0), H(p0 + dir * .4f), H(p0 + dir * .8f), H(p0 + dir), .022f * s, .004f * s, mix(furC, rgb(0xa47e5e), .6f * rnd(i)), 5, 5);
    }
  }
  // muzzle, nose
  d.ell(HIDE, H({0, -.075f, .19f}), V{.135f, .1f, .12f} * 1.28f * s, mix(muzzle, bellyC, .3f * q.sick), HB, hi ? 30 : 10);
  d.ell(HIDE, H({0, -.02f, .16f}), V{.15f, .09f, .1f} * 1.28f * s, mix(furC, muzzle, .45f), HB, hi ? 26 : 10);
  d.ell(GLAZE, H({0, -.035f, .305f}), V{.042f, .03f, .03f} * 1.28f * s, coal, HB, 16);
  // mouth
  float op = (.035f * q.open) * 1.0f;
  float sm = .02f * (q.smile - .3f);
  float lw = .0055f * 1.28f * s;
  d.path(MATTE, H({0, -.07f, .31f}), H({0, -.09f, .312f}), H({0, -.1f, .31f}), H({0, -.105f, .305f}), lw, lw * .9f, coal, 8, 6);
  for (float a : {-1.f, 1.f})
    d.path(MATTE, H({0, -.105f, .305f}), H({a * .03f, -.118f - op, .3f}), H({a * .062f, -.112f - op * .5f, .285f}), H({a * .082f, -.09f + sm, .262f}), lw, lw * .7f, coal, 10, 6);
  if (op > .004f) {
    d.ell(MATTE, H({0, -.122f - op * .6f, .288f}), V{.05f, .012f + op * .9f, .02f} * 1.28f * s, rgb(0x5a1f22), HB, 16);
    d.ell(GLAZE, H({0, -.13f - op * .9f, .29f}), V{.03f, .008f + op * .4f, .016f} * 1.28f * s, pink, HB, 12);
  }
  if (q.claw > .01f) { // bared little teeth
    for (float a : {-1.f, 1.f}) d.ell(BRIGHT, H({a * .012f, -.112f, .302f}), V{.007f, .012f * q.claw, .004f} * 1.28f * s, gray(235), HB, 8);
  }
  // eyes, brows, ears, whiskers, arms, feet
  float bl = q.blink >= 0 ? q.blink : blinkAt(q.t, q.seed);
  float lid = 1 - .93f * max(bl, q.lid);
  for (float a : {-1.f, 1.f}) {
    V ec = H({a * .112f, .05f, .205f});
    M E = HB * ry(a * .38f);
    d.ell(MATTE, ec + E * V{0, 0, -.006f} * s, V{.088f, .097f * max(lid, .12f), .05f} * s, rgb(0x4a3322), E, hi ? 26 : 10);
    d.ell(EYE, ec, V{.075f, .088f * lid, .052f} * s, rgb(0x120c0a), E, hi ? 28 : 10);
    if (lid > .3f) {
      V look = E * V{q.eyeL * .01f, 0, 0} * s;
      d.ell(BRIGHT, ec + look + E * V{a * .014f, .032f * lid, .045f} * s, V{.022f, .022f * lid, .01f} * s, white, E, 12);
      d.ell(BRIGHT, ec + look + E * V{-a * .018f, -.03f * lid, .047f} * s, gray(.009f * s), gray(210), E, 8);
    }
    // upper lid shading when the lid lowers
    if (q.lid > .05f) d.ell(HIDE, ec + E * V{0, .095f * (1 - q.lid * .55f), .01f} * s, V{.092f, .05f + .045f * q.lid, .055f} * s, furC, E, 18);
    // brows: brow<0 angry (inner down), brow>0 worried (inner up)
    float in = .035f * q.brow, outer = -.012f * q.brow;
    V b0 = H({a * .055f, .14f + in, .225f}), b1 = H({a * .1f, .155f, .225f}), b2 = H({a * .15f, .15f + outer, .2f});
    d.path(MATTE, b0, mix(b0, b1, .5f), b1, b2, .011f * s, .008f * s, furDark, 8, 6);
    float ear = .05f * sinf(q.t * 1.3f + a + q.seed) + .2f * ringdown(q.t - 1.5f - .3f * a, .12f, .9f) * q.detail - .25f * q.earPerk;
    M Rr = HB * rz(-a * (.38f + ear)) * rx(-.15f);
    V base = H({a * .16f, .17f, -.02f});
    float es = 1.28f * s;
    d.grid(HIDE, hi ? 24 : 10, hi ? 14 : 6, [&](float u, float v) {
      float b = tau * u, rr = v;
      V p = V{.105f * rr * cosf(b), .095f + .1f * rr * sinf(b), -.03f * (1 - rr * rr) + .012f} * es;
      return Vertex{base + Rr * p, mix(pink, furC, smooth((rr - .55f) / .35f)), p * 4};
    });
    d.grid(HIDE, hi ? 24 : 10, hi ? 10 : 5, [&](float u, float v) {
      float b = tau * u, rr = .3f + .75f * v;
      V p = V{.108f * rr * cosf(b), .095f + .102f * rr * sinf(b), -.05f * (1 - rr * rr) - .008f} * es;
      return Vertex{base + Rr * p, furC, p * 4};
    });
    if (hi) for (int w = 0; w < 3; w++) {
      V s0 = H({a * .08f, -.05f + w * .015f, .27f});
      d.path(BRIGHT, s0, s0 + HB * V{a * .06f, .005f - w * .01f, 0} * s, s0 + HB * V{a * .12f, -.005f - w * .02f, -.03f} * s,
             s0 + HB * V{a * .16f, -.02f - w * .03f, -.06f} * s, .0022f * s, .001f * s, gray(60), 6, 4);
    }
    // arms (a>0 is the quokka's left on screen-right). armUp waves the right-hand one; claw raises both paws
    float up = (a > 0 ? q.armUp : 0) + q.claw * .8f;
    float wave = up * .12f * sinf(q.t * 9);
    V sh = r.Q({a * .17f, .7f, .2f});
    V paw = r.Q(mix(V{a * .1f, .56f + .1f * q.squash, .33f}, V{a * (.36f + wave), .98f, .3f}, up));
    d.path(HIDE, sh, sh + r.R * V{0, -.05f + .1f * up, .06f} * s, paw + r.R * V{a * .02f, .04f - .08f * up, -.03f} * s, paw, .07f * s, .05f * s,
           mix(furC, bellyC, .25f), hi ? 12 : 6, hi ? 12 : 6);
    d.ell(HIDE, paw, V{.05f, .04f, .045f} * s, furDark, r.R, hi ? 14 : 8);
    if (q.claw > .01f) for (int c = -1; c <= 1; c++) {
      V tip = paw + r.R * V{c * .025f, .06f + .02f * q.claw, .02f} * s;
      d.path(BRIGHT, paw + r.R * V{c * .022f, .03f, .02f} * s, mix(paw, tip, .5f) + r.R * V{0, 0, .01f} * s, tip, tip + r.R * V{0, .01f, .015f} * s,
             .009f * s, .0015f * s, gray(230), 6, 5);
    }
    // feet
    float tuck = smooth(q.hop / .2f);
    V heel = q.pos + V{0, q.hop * .97f, 0} + r.R * V{a * .19f, .06f, -.02f} * s;
    M F = r.R * rx(.22f * tuck) * ry(a * .12f);
    d.ell(HIDE, heel + F * V{0, .02f, .16f} * s, V{.075f, .055f, .2f} * s, mix(furDark, furC, .3f), F, hi ? 20 : 8);
    d.ell(HIDE, heel + V{0, .1f * s, 0} + r.R * V{0, 0, -.02f} * s, V{.11f, .13f, .14f} * s, furC, r.R, hi ? 18 : 8);
    d.ell(HIDE, heel + F * V{0, 0, .34f} * s, V{.055f, .035f, .04f} * s, coal, F, 10);
  }
  // joey peeking from the pouch
  if (q.joey > .01f) {
    float js = .42f * s, pk = q.joey;
    V jc = r.Q({0, .5f + .1f * pk, .3f + .02f * pk});
    M J = r.R * ry(.25f * sinf(q.t * 1.5f));
    d.ell(HIDE, jc, V{.27f, .24f, .25f} * js, furC, J, 30);
    d.ell(HIDE, jc + J * V{0, -.06f, .2f} * js, V{.14f, .1f, .12f} * js, muzzle, J, 18);
    d.ell(GLAZE, jc + J * V{0, -.03f, .32f} * js, V{.045f, .032f, .03f} * js, coal, J, 12);
    for (float a : {-1.f, 1.f}) {
      V ec = jc + J * V{a * .12f, .05f, .2f} * js;
      float jl = 1 - .93f * blinkAt(q.t, q.seed + 5);
      d.ell(EYE, ec, V{.085f, .095f * jl, .05f} * js, rgb(0x120c0a), J, 18);
      if (jl > .3f) d.ell(BRIGHT, ec + J * V{a * .02f, .035f, .045f} * js, V{.025f, .025f, .01f} * js, white, J, 8);
      d.ell(HIDE, jc + J * V{a * .2f, .25f, -.02f} * js, V{.1f, .11f, .04f} * js, mix(pink, furC, .4f), J * rz(-a * .4f), 14);
    }
    // pouch lip in front
    d.grid(HIDE, 30, 4, [&](float u, float v) {
      float b = pi * (u - .5f) * 1.3f;
      V p = {.2f * sinf(b), .47f - .02f * v + .04f * cosf(b * 2), .31f + .03f * cosf(b) + .02f * v};
      return Vertex{r.Q(p), bellyC, p * 3};
    });
  }
  // tail, with an optional energy glow (fat storage)
  d.loft(HIDE, 20, hi ? 12 : 6, [&](float u) {
    V p = r.Q({.06f * sinf(q.t * 1.7f) * u * u, .16f - .1f * u, -.3f - .5f * u});
    p.y = max(p.y, q.pos.y + .045f * s + .03f * s * (1 - u));
    float rr = (.1f + .03f * q.glow) * (1 - .75f * u) * s;
    V col = mix(mix(furC, furDark, u), rgb(0xffd25a), q.glow * (.6f + .4f * sinf(q.t * 6 - u * 8)));
    return Vertex{p, col, V{rr, rr * .85f, 0}};
  });
  if (q.glow > .05f) for (int i = 0; i < 10; i++) { // sparkles drifting up from the tail
    float ph = fmodf(q.t * .7f + i * .1f, 1.f);
    V p = r.Q({.15f * bipolar(i * 7), .1f + .5f * ph, -.4f - .35f * rnd(i * 3)});
    d.ell(BRIGHT, p, gray(.018f * s * (1 - ph) * q.glow), rgb(0xffe08a), {}, 6);
  }
}

// ---------------------------------------------------------------- props
void bush(Stage& d, V p, float r, int seed, V tint = {1, 1, 1}) {
  for (int i = 0; i < 9; i++) {
    V o = {bipolar(seed * 31 + i) * r * .9f, r * (.35f + .45f * rnd(seed * 31 + i + 7)), bipolar(seed * 17 + i) * r * .6f};
    float rr = r * (.42f + .25f * rnd(seed * 7 + i));
    o.x += .03f * r * sinf(GT * 1.3f + i); // breeze
    d.ell(LEAF, p + o, {rr, rr * .8f, rr}, mix(leafDark, leaf, rnd(seed * 3 + i)) * tint, {}, 22, .45f);
  }
}
void succulent(Stage& d, V p, float s, float bite) {
  for (int i = 0; i < 14; i++) {
    float a = tau * i / 14 + .3f * rnd(i), el = .5f + .7f * rnd(i * 5);
    if (i < 3 && bite > .5f) continue;
    M R = ry(a) * rx(-el);
    V tip = p + R * V{0, 0, .28f * s};
    d.ell(LEAF, p + R * V{0, 0, .14f * s}, V{.045f, .03f, .15f} * s, mix(rgb(0x6aa04a), rgb(0x9ccd68), rnd(i * 9)), R, 12);
    d.ell(BRIGHT, tip, gray(.008f * s), rgb(0xe8a070), {}, 4);
  }
}
void hand(Stage& d, V wrist, M R, float s, V col, int hold, float band = 0) { // hand points along R.z, palm down (-R.y)
  auto P = [&](V l) { return wrist + R * (l * s); };
  d.loft(HIDE, 8, 16, [&](float u) { V p = P({0, 0, -.9f + .9f * u}); float rr = .16f * s; return Vertex{p, col, V{rr, rr * .85f, 0}}; }, R.y);
  d.ell(HIDE, P({0, 0, .2f}), V{.26f, .1f, .24f} * s, col, R, 26);
  for (int f = 0; f < 4; f++) {
    float x = -.16f + f * .107f, len = .3f - .03f * fabsf(f - 1.5f);
    float curl = hold ? .9f : .15f;
    V a = P({x, 0, .38f}), b = P({x, -.03f, .38f + len * .5f}), c = P({x, -len * curl * .6f, .38f + len * (1 - curl * .4f)}), e = P({x, -len * curl, .38f + len * (1 - curl * .7f)});
    d.path(HIDE, a, b, c, e, .048f * s, .04f * s, col, 10, 10);
  }
  d.path(HIDE, P({.2f, -.02f, .1f}), P({.32f, -.02f, .22f}), P({.34f, -.04f, .34f}), P({.3f, -.08f, .42f}), .05f * s, .042f * s, col, 10, 10);
  if (band > 0) d.ring(CLOTH, P({0, 0, -.25f}), R * rx(pi / 2), .17f * s, .05f * s, gray(245), 24, 6);
  if (hold == 1) { // phone held upright: screen faces the holder, camera + flash face forward
    M PR = R * rx(-.2f);
    V c = P({0, .25f, .52f});
    d.box(LACQUER, c, V{.24f, .46f, .025f} * s, rgb(0x2a2a33), PR);
    d.box(BRIGHT, c - PR * V{0, 0, .028f} * s, V{.215f, .42f, .003f} * s, mix(rgb(0x7fc8ff), white, .35f), PR);
    d.ell(GLAZE, c + PR * V{-.12f, .33f, .03f} * s, V{.045f, .045f, .01f} * s, rgb(0x111111), PR, 12);
    float fl = pulse(0, .02f, .06f, .14f, fmodf(GT + rnd(uint32_t(s * 1000)) * 1.7f, .9f));
    if (fl > .05f) d.ell(BRIGHT, c + PR * V{-.02f, .33f, .04f} * s, V{.09f, .09f, .02f} * s * (1 + fl), gray(255 * fl + 120), PR, 12);
  }
  if (hold == 2) d.ell(MATTE, P({0, -.12f, .52f}), V{.18f, .1f, .13f} * s, rgb(0xd89a52), R, 18, .25f); // bread
}
void phoneBack(Stage& d, V c, V target, float s, int seed) {
  M PR = orient(target - c, Y); // z toward the quokka: we see the back
  d.box(LACQUER, c, V{.24f, .46f, .03f} * s, mix(rgb(0x2b2d36), rgb(0x8a6fb0), rnd(seed) > .6f ? .6f : 0), PR);
  d.box(BRIGHT, c + PR * V{0, 0, .033f} * s, V{.215f, .42f, .003f} * s, rgb(0x9fd8ff), PR);
  V lens = c + PR * V{-.12f, .32f, -.04f} * s;
  d.box(LACQUER, lens, V{.09f, .09f, .015f} * s, rgb(0x15151a), PR);
  d.ell(GLAZE, lens + PR * V{0, .03f, -.016f} * s, V{.032f, .032f, .01f} * s, rgb(0x050505), PR, 12);
  float fl = pulse(0, .02f, .06f, .16f, fmodf(GT * 1.3f + rnd(seed * 7) * 3, 1.1f));
  d.ell(BRIGHT, lens + PR * V{0, -.035f, -.016f} * s, V{.02f, .02f, .006f} * s * (1 + 3 * fl), gray(150 + 105 * fl), PR, 10);
  // fingers gripping the sides
  for (float a : {-1.f, 1.f}) for (int k = 0; k < 2; k++)
    d.ell(HIDE, c + PR * V{a * .25f, -.1f - .14f * k, -.01f} * s, V{.05f, .06f, .05f} * s, skin, PR, 10);
}
void cat(Stage& d, V p, float face, float t) {
  M R = ry(face);
  auto P = [&](V l) { return p + R * l; };
  V org = rgb(0xe8954a), cream = rgb(0xffe2bd);
  d.globe(HIDE, 40, 24, [&](V u, float, float) { V q = {u.x * .3f, .4f + .4f * u.y, u.z * .32f}; float st = .5f + .5f * sinf(u.y * 14 + u.x * 3);
    V col = mix(org, rgb(0xc8682c), .35f * st); col = mix(col, cream, smooth((u.z - .3f) / .5f) * smooth((.6f - u.y) / .6f)); return Vertex{P(q), col, q * 3}; });
  V hc = P({0, .95f, .06f});
  M HR = R * ry(-.35f + .15f * sinf(t * .8f)) * rz(.08f * sinf(t * .6f));
  d.ell(HIDE, hc, {.3f, .26f, .27f}, org, HR, 34);
  d.ell(HIDE, hc + HR * V{0, -.08f, .2f}, {.13f, .09f, .1f}, cream, HR, 18);
  d.ell(GLAZE, hc + HR * V{0, -.03f, .3f}, {.03f, .022f, .02f}, rgb(0xd77a7a), HR, 10);
  for (float a : {-1.f, 1.f}) {
    V ec = hc + HR * V{a * .11f, .05f, .21f};
    float bl = 1 - .93f * blinkAt(t, 9 + a);
    d.ell(EYE, ec, V{.06f, .07f * bl, .04f}, rgb(0x3d6b2a), HR * ry(a * .35f), 18);
    d.ell(EYE, ec + HR * V{0, 0, .012f}, V{.025f, .06f * bl, .035f}, rgb(0x0f0f0f), HR * ry(a * .35f), 12);
    if (bl > .3f) d.ell(BRIGHT, ec + HR * V{a * .01f, .03f, .04f}, gray(.013f), white, {}, 8);
    V eb = hc + HR * V{a * .17f, .2f, -.02f};
    M ER = HR * rz(-a * .35f);
    d.grid(HIDE, 3, 12, [&](float u, float v) { float w = (1 - v) * .1f; V q = {(u - .5f) * 2 * w, .2f * v, .02f * (1 - v)}; return Vertex{eb + ER * q, mix(org, rgb(0xf3b3a8), (1 - fabsf(u - .5f) * 2) * .6f), q}; });
    for (int w = 0; w < 2; w++) { V s0 = hc + HR * V{a * .08f, -.06f + w * .02f, .27f};
      d.path(BRIGHT, s0, s0 + HR * V{a * .08f, 0, 0}, s0 + HR * V{a * .15f, -.01f - w * .02f, -.03f}, s0 + HR * V{a * .2f, -.03f - w * .03f, -.06f}, .002f, .001f, gray(240), 6, 4); }
    d.ell(HIDE, P({a * .13f, .06f, .22f}), {.07f, .06f, .1f}, cream, R, 12);
  }
  d.loft(HIDE, 24, 10, [&](float u) { V q = P({.1f * u + .05f * sinf(t * 2 + u * 3), .1f + .6f * u * u, -.3f - .2f * u}); float rr = .055f * (1 - .4f * u); return Vertex{q, mix(org, rgb(0xc8682c), u), V{rr, rr, 0}}; });
}
void tree(Stage& d, V p, float h) {
  d.path(WOOD, p, p + V{.05f, h * .4f, 0}, p + V{-.05f, h * .7f, .05f}, p + V{0, h, 0}, .16f, .1f, rgb(0x7a5a3e), 16, 12);
  d.path(WOOD, p + V{0, h * .62f, 0}, p + V{.4f, h * .66f, .15f}, p + V{.9f, h * .7f, .2f}, p + V{1.3f, h * .68f, .25f}, .07f, .04f, rgb(0x7a5a3e), 14, 10);
  for (int i = 0; i < 12; i++) {
    V o = {bipolar(i * 3) * 1.1f + .3f, h + .35f * rnd(i * 7) - .1f, bipolar(i * 5) * .7f};
    float rr = .35f + .25f * rnd(i * 11);
    d.ell(LEAF, p + o, {rr, rr * .75f, rr}, mix(leafDark, leaf, rnd(i * 13)), {}, 20, .45f);
  }
}
void explorer(Stage& d, V p, float face, float t, float shock) {
  M R = ry(face);
  auto P = [&](V l) { return p + R * l; };
  V coat = rgb(0x7c2230), sk = skin, dark = rgb(0x2a1d1a);
  for (float a : {-1.f, 1.f}) { d.bar(CLOTH, P({a * .16f, 0, 0}), P({a * .14f, .8f, 0}), .09f, rgb(0x3a2f2a), 10); d.ell(MATTE, P({a * .16f, .04f, .1f}), {.11f, .06f, .2f}, dark, R, 12); }
  d.loft(CLOTH, 14, 24, [&](float u) { V q = P({0, .7f + .9f * u, 0}); float rr = mix(.42f, .3f, u) + .05f * sinf(u * pi); return Vertex{q, coat, V{rr, rr * .8f, 0}}; }, R.z);
  d.ring(CLOTH, P({0, 1.58f, 0}), R * rx(pi / 2), .2f, .07f, gray(240), 24, 6); // ruff collar
  V hc = P({0, 1.95f, .02f});
  M HR = R * rx(-.1f * shock) * ry(.15f * sinf(t * .7f));
  d.ell(HIDE, hc, {.3f, .34f, .3f}, sk, HR, 34);
  d.ell(HIDE, hc + HR * V{0, -.02f, .3f}, {.08f, .1f, .08f}, rgb(0xe8a888), HR, 16);
  for (float a : {-1.f, 1.f}) {
    V ec = hc + HR * V{a * .11f, .09f, .25f};
    float pop = 1 + .35f * shock;
    d.ell(GLAZE, ec, V{.07f, .085f, .04f} * pop, white, HR, 18);
    d.ell(EYE, ec + HR * V{0, 0, .03f}, V{.03f, .035f, .02f}, rgb(0x1a1210), HR, 12);
    d.path(MATTE, hc + HR * V{0, -.09f, .31f}, hc + HR * V{a * .08f, -.1f, .3f}, hc + HR * V{a * .17f, -.06f, .26f}, hc + HR * V{a * .2f, .0f, .22f}, .028f, .01f, dark, 10, 8); // mustache
    d.path(MATTE, hc + HR * V{a * .05f, .2f + .05f * shock, .27f}, hc + HR * V{a * .1f, .23f + .06f * shock, .26f}, hc + HR * V{a * .15f, .22f + .05f * shock, .24f}, hc + HR * V{a * .18f, .19f, .22f}, .016f, .01f, dark, 8, 6);
  }
  d.ell(MATTE, hc + HR * V{0, -.2f, .27f}, V{.05f, .04f + .04f * shock, .02f}, rgb(0x4a1c1c), HR, 12); // "O" mouth
  d.ell(HIDE, hc + HR * V{0, -.25f, .12f}, {.13f, .12f, .12f}, dark, HR, 16); // goatee
  // hat
  d.ell(MATTE, hc + HR * V{0, .27f, 0}, {.62f, .05f, .55f}, dark, HR * rz(.12f), 36);
  d.ell(MATTE, hc + HR * V{0, .42f, -.03f}, {.3f, .2f, .28f}, dark, HR, 28);
  d.path(HIDE, hc + HR * V{-.25f, .45f, -.05f}, hc + HR * V{-.5f, .75f, -.1f}, hc + HR * V{-.75f, .7f, -.2f}, hc + HR * V{-.9f, .45f, -.25f}, .07f, .01f, gray(240), 14, 10);
  // arm with spyglass toward the quokka (to -x locally)
  V sh = P({-.32f, 1.45f, .05f}), hd = P({-.62f, 1.25f, .35f});
  d.path(CLOTH, sh, sh + R * V{-.1f, -.1f, .1f}, hd + R * V{.05f, .05f, -.05f}, hd, .1f, .08f, coat, 12, 10);
  d.ell(HIDE, hd, {.08f, .08f, .08f}, sk, R, 12);
  d.bar(GOLD, hd + R * V{.05f, .1f, -.1f}, hd + R * V{-.25f, -.2f, .35f}, .045f, rgb(0xc9a040), 14, .06f);
}
void ship(Stage& d, V p, float s, float t) {
  M R = ry(.5f) * rz(.03f * sinf(t * 1.1f)) * rx(.02f * sinf(t * .9f));
  auto P = [&](V l) { return p + R * (l * s); };
  d.grid(WOOD, 40, 16, [&](float u, float v) { float a = pi * (u - .5f), z = (v - .5f) * 2;
    float w = .9f * (1 - .55f * z * z), hgt = .7f;
    V q = {sinf(a) * w, -cosf(a) * hgt * (1 - .2f * z * z) + .25f * z * z + .15f * (z > .6f), z * 3.2f};
    return Vertex{P(q), mix(rgb(0x6b4226), rgb(0x3f2716), smooth(-q.y / .5f)), q}; });
  d.box(WOOD, P({0, .05f, 0}), V{.85f, .05f, 3.0f} * s, rgb(0x8a5a36), R);
  d.box(WOOD, P({0, .35f, -2.6f}), V{.8f, .35f, .5f} * s, rgb(0x5a3420), R);
  for (int m = 0; m < 3; m++) {
    float z = -1.4f + 1.5f * m, hgt = 4.6f - .8f * fabsf(m - 1);
    d.bar(WOOD, P({0, 0, z}), P({0, hgt, z}), .07f * s, rgb(0x5a3a24), 10);
    for (int k = 0; k < 2; k++) {
      float y0 = 1 + k * 1.6f, y1 = y0 + 1.4f, wd = 1.3f - .3f * k;
      d.grid(CLOTH, 16, 10, [&](float u, float v) { float x = (u - .5f) * 2 * wd * (1 - .1f * v); float y = mix(y0, y1, v);
        float bil = .35f * (1 - x * x / (wd * wd)) * sinf(pi * v) * (1 + .1f * sinf(t * 2 + v * 3));
        V q = {x, y, z + bil}; return Vertex{P(q), rgb(0xf7efdc), q}; });
    }
  }
}
void miniQuokka(Stage& d, V p, float s, float face, float t, int i) {
  float hop = .5f * s * fmaxf(0, sinf(t * 3 + i * 1.7f)) * (rnd(i * 3) > .5f);
  M R = ry(face);
  V b = p + V{0, hop, 0};
  d.ell(HIDE, b + V{0, .45f * s, 0}, V{.3f, .45f, .3f} * s, fur, R, 10);
  d.ell(HIDE, b + V{0, 1.02f * s, .05f * s}, V{.32f, .3f, .3f} * s, fur, R, 10);
  for (float a : {-1.f, 1.f}) d.ell(HIDE, b + R * V{a * .2f, 1.3f, 0} * s, V{.1f, .1f, .05f} * s, fur, R, 6);
  d.ell(MATTE, b + R * V{0, .98f, .32f} * s, V{.12f, .1f, .06f} * s, muzzle, R, 6);
}
void island(Stage& d, V c, float R, float t, int n, int light) {
  // diorama block: soil sides, sand rim, green interior, sea ring inside the block
  float top = 0;
  auto rad = [&](float a) { return R * (1 + .12f * sinf(a * 3 + 1) + .08f * sinf(a * 5)); };
  d.grid(MATTE, 90, 6, [&](float u, float v) { float a = tau * u; float r = R * 1.45f; V q = {r * cosf(a), -.6f * v - .05f, r * sinf(a)};
    return Vertex{c + q, mix(rgb(0x6d4a32), rgb(0x4a3020), v), q}; }, true);
  d.grid(WATER, 90, 10, [&](float u, float v) { float a = tau * u; float r = mix(rad(a) * .95f, R * 1.45f, v);
    return Vertex{c + V{r * cosf(a), -.06f + .01f * sinf(t * 2 + a * 9), r * sinf(a)}, mix(rgb(0x7fe6dc), rgb(0x2a90c8), v), V{a * 3, v * 4, t * 20}}; }, true);
  d.grid(MATTE, 90, 22, [&](float u, float v) { float a = tau * u; float r = rad(a) * (1 - v);
    float hgt = .12f + .3f * smooth((v - .2f) / .5f) * (1 + .4f * noise2(cosf(a) * 3, sinf(a) * 3 + v * 2));
    V col = mix(sand, rgb(0x7aa44c), smooth((v - .14f) / .1f)); col = mix(col, rgb(0x5f8a3c), .4f * noise2(a * 4, v * 6));
    return Vertex{c + V{r * cosf(a), top + hgt * v * 2.2f - .05f, r * sinf(a)}, col, V{a, v, 0}}; }, true);
  for (int i = 0; i < 9; i++) { float a = tau * rnd(i * 5 + 1), rr = R * (.25f + .45f * rnd(i * 5 + 2));
    bush(d, c + V{rr * cosf(a), .25f, rr * sinf(a)}, .18f + .1f * rnd(i), 40 + i); }
  if (light) { V lh = c + V{-R * .55f, .3f, -R * .35f};
    d.bar(MATTE, lh, lh + V{0, .9f, 0}, .12f, gray(245), 16, .09f);
    d.bar(MATTE, lh + V{0, .9f, 0}, lh + V{0, 1.05f, 0}, .1f, red, 16);
    d.ell(MATTE, lh + V{0, 1.12f, 0}, {.1f, .08f, .1f}, red, {}, 12); }
  for (int i = 0; i < n; i++) { float a = tau * rnd(i * 7 + 3), rr = R * (.15f + .7f * sqrtf(rnd(i * 7 + 4)));
    V p = c + V{rr * cosf(a), .12f + .3f * smooth(((1 - rr / R) - .2f) / .5f) * .9f, rr * sinf(a)};
    miniQuokka(d, p, .085f, a + pi + .4f * bipolar(i), t, i); }
}
void australia(Stage& d, V c, float s, float t) {
  static const float pts[][2] = {{-.95f,.05f},{-.8f,.35f},{-.55f,.5f},{-.35f,.62f},{-.15f,.85f},{.0f,.7f},{.12f,.88f},{.3f,.6f},{.4f,.95f},{.5f,.55f},{.62f,.42f},
    {.8f,.2f},{.92f,-.05f},{.85f,-.35f},{.7f,-.55f},{.55f,-.78f},{.35f,-.72f},{.2f,-.5f},{.05f,-.42f},{-.15f,-.38f},{-.4f,-.45f},{-.65f,-.52f},{-.88f,-.4f},{-.98f,-.15f}};
  const int N = 24;
  auto P = [&](float u) { float x = u * N; int i = int(x) % N; float f = x - floorf(x); int j = (i + 1) % N;
    return V{mix(pts[i][0], pts[j][0], f), 0, -mix(pts[i][1], pts[j][1], f)} * s; };
  d.grid(MATTE, 240, 14, [&](float u, float v) { V e = P(u); V q = e * (1 - v); float hgt = .12f * s * smooth(v / .1f) + .03f * s * noise2(q.x * 3, q.z * 3);
    V col = mix(rgb(0x7fb04e), rgb(0xd49a5a), smooth((v - .12f) / .3f)); col = mix(col, rgb(0xc46f3a), .5f * smooth((v - .5f) / .4f) * (.5f + .5f * noise2(q.x * 2, q.z * 2)));
    return Vertex{c + q + V{0, hgt, 0}, col, q}; }, true);
  d.grid(MATTE, 240, 2, [&](float u, float v) { V e = P(u); return Vertex{c + e + V{0, .0f - .08f * s * v, 0}, rgb(0x6d4a32), e}; }, true);
  // pin on the south-west corner (Perth / Rottnest)
  float bounce = .1f * s * fabsf(sinf(t * 4)) * smooth((t - .2f) / .3f);
  V pin = c + V{-.86f, 0, .3f} * s;
  d.ell(MATTE, pin + V{0, .35f * s + bounce, 0}, V{.09f, .09f, .09f} * s, red, {}, 20);
  d.bar(METAL, pin + V{0, .05f * s, 0}, pin + V{0, .3f * s + bounce, 0}, .015f * s, gray(220), 8);
  d.ell(BRIGHT, pin + V{0, .38f * s + bounce, .05f * s}, gray(.025f * s), white, {}, 8);
}
void fox(Stage& d, V p, float face, float t, float crouch) {
  M R = ry(face);
  auto P = [&](V l) { return p + R * l; };
  V org = rgb(0xd4602a), wht = rgb(0xf2e4d0), blk = rgb(0x2a1c16);
  float cr = crouch;
  d.globe(HIDE, 40, 24, [&](V u, float, float) { V q = {u.x * .3f, .55f - .12f * cr + u.y * .28f, u.z * .65f};
    V col = mix(org, wht, smooth((-u.y + .2f) / .5f) * smooth((u.z + .2f) / .6f)); return Vertex{P(q), col, q * 3}; });
  V hc = P({0, .78f - .2f * cr, .72f});
  M HR = R * rx(.15f * cr);
  d.ell(HIDE, hc, {.22f, .2f, .22f}, org, HR, 30);
  d.ell(HIDE, hc + HR * V{0, -.06f, .26f}, {.08f, .07f, .22f}, wht, HR, 18);
  d.ell(GLAZE, hc + HR * V{0, -.03f, .48f}, {.04f, .03f, .03f}, blk, HR, 10);
  for (float a : {-1.f, 1.f}) {
    d.ell(BRIGHT, hc + HR * V{a * .1f, .05f, .18f}, {.04f, .025f, .02f}, rgb(0xffe27a), HR * rz(a * .3f), 12); // glowing eyes
    V eb = hc + HR * V{a * .12f, .15f, -.02f};
    M ER = HR * rz(-a * .25f);
    d.grid(HIDE, 3, 12, [&](float u, float v) { float w = (1 - v) * .1f; V q = {(u - .5f) * 2 * w, .25f * v, .02f * (1 - v)}; return Vertex{eb + ER * q, mix(org, blk, smooth((v - .6f) / .3f)), q}; });
    for (int l = 0; l < 2; l++) { V hip = P({a * .15f, .45f - .1f * cr, l ? .4f : -.4f}); float sw = .1f * sinf(t * 3 + a + l * 2) * (1 - cr);
      d.bar(HIDE, hip, P({a * .15f, 0, (l ? .45f : -.45f) + sw}), .05f, blk, 8); }
  }
  d.loft(HIDE, 24, 12, [&](float u) { V q = P({.15f * sinf(t * 1.5f + u * 2) * u, .55f - .1f * u - .1f * cr, -.6f - .7f * u}); float rr = .09f + .1f * sinf(pi * u * .9f);
    return Vertex{q, mix(org, wht, smooth((u - .82f) / .08f)), V{rr, rr, 0}}; });
}
void grass(Stage& d, V c, float w, float dpt, int n, V col) {
  for (int i = 0; i < n; i++) { V b = c + V{bipolar(i * 3 + 1) * w, 0, bipolar(i * 3 + 2) * dpt}; float h = .4f + .6f * rnd(i * 3 + 3);
    float sw = .08f * sinf(GT * 1.6f + b.x * 2);
    d.path(LEAF, b, b + V{0, h * .4f, 0}, b + V{sw * .5f, h * .8f, 0}, b + V{sw + .05f * bipolar(i), h, 0}, .018f, .002f, col * (.8f + .3f * rnd(i)), 5, 4); }
}

// ---------------------------------------------------------------- worlds
void beach(Stage& d, float f, bool far = true) {
  d.grid(MATTE, 150, 80, [&](float u, float v) {
    float x = (u - .5f) * 26, z = 5 - v * 13;
    float y = .18f * noise2(x * .35f, z * .35f) + .05f * noise2(x * 2.1f, z * 2.3f) + .45f * smooth((fabsf(x) - 2.5f) / 5.5f) * smooth((z + 8) / 8);
    y -= .2f * smooth((-z - 5) / 3);
    V col = mix(sand, sandWet, smooth((-z - 5.5f) / 2.1f)) * (.95f + .08f * noise2(x * 4, z * 4));
    return Vertex{{x, y, z}, col, {x, z, 0}};
  });
  d.grid(WATER, 110, 36, [&](float u, float v) {
    float x = (u - .5f) * 60, z = -7.2f - v * 40;
    float y = -.1f + .03f * sinf(x * .8f + f * .06f) * smooth((-z - 7) / 7) + .02f * sinf(z * 1.3f + f * .05f);
    return Vertex{{x, y, z}, mix(rgb(0x6fe0d8), rgb(0x1d7fb8), smooth((-z - 8) / 17)), {x, z, f}};
  });
  d.grid(BRIGHT, 140, 3, [&](float u, float v) {
    float x = (u - .5f) * 30, z = -7.15f - .1f * v + .12f * sinf(x * .9f + f * .04f) + .18f * sinf(f * .035f);
    return Vertex{{x, -.06f, z}, MOOD == NIGHT ? gray(120) : gray(245), {x, z, 0}};
  });
  if (far) d.grid(MATTE, 60, 12, [&](float u, float v) {
    float x = -22 + 16 * u, z = -30 - 6 * v;
    float y = 2.6f * sinf(pi * u) * (1 - v * .3f) + .5f * noise2(u * 8, v * 3);
    return Vertex{{x, y - .5f, z}, mix(rgb(0x7f9a63), rgb(0xc8b48a), smooth((y - .5f) / 1.5f)), {x, z, 0}};
  });
  bush(d, {-1.9f, .05f, -1.4f}, .75f, 1); bush(d, {2.3f, .1f, -2.2f}, .95f, 2); bush(d, {-3.4f, .2f, -3.6f}, 1.2f, 3);
  bush(d, {3.6f, .3f, -0.4f}, 1.0f, 4); bush(d, {-2.6f, .05f, 1.4f}, .5f, 5);
  for (int i = 0; i < 7; i++) {
    V p = {bipolar(i * 9 + 1) * 4.5f, .02f, -1.2f - 3.5f * rnd(i * 9 + 2)};
    float r = .15f + .3f * rnd(i * 9 + 3);
    d.ell(MATTE, p, {r * 1.3f, r * .7f, r}, rock * (.85f + .2f * rnd(i)), ry(i), 14, .3f);
  }
}
void bushland(Stage& d, float f) { // mainland scrub: red earth, tall grass
  d.grid(MATTE, 120, 70, [&](float u, float v) { float x = (u - .5f) * 30, z = 6 - v * 30;
    float y = .25f * noise2(x * .3f, z * .3f) + .6f * smooth((-z - 6) / 14) * (.5f + .5f * noise2(x * .15f, 3));
    return Vertex{{x, y, z}, mix(rgb(0xa86a40), rgb(0x8a7a48), .5f + .5f * noise2(x * .7f, z * .7f)), {x, z, 0}}; });
  grass(d, {-.5f, 0, -2.6f}, 4, .8f, 140, rgb(0xb7a35a));
  grass(d, {0, 0, 1.2f}, 3, .6f, 40, rgb(0xa08f4c));
  bush(d, {-1.2f, .05f, .1f}, .8f, 7, {.8f, .85f, .9f}); bush(d, {2.6f, .1f, -2.5f}, 1.1f, 8, {.8f, .85f, .9f});
  bush(d, {-3.5f, .2f, -4.f}, 1.4f, 9, {.8f, .85f, .9f});
  for (int i = 0; i < 6; i++) { V p = {-8 + 3.2f * i, .5f, -12 - 4 * rnd(i)}; tree(d, p, 3 + 2 * rnd(i * 3)); }
}
void studio(Stage& d, V col) { // soft seamless backdrop for diorama shots
  d.grid(WALL, 40, 30, [&](float u, float v) { float x = (u - .5f) * 30, a = v * pi * .5f;
    V q = {x, -1.f + (1 - cosf(a)) * 0 + 10 * v * v, 4 - 18 * sinf(a) - 2 * v};
    return Vertex{q, col, q}; });
}
} // namespace qk

V qSky(Stage& d, float x, float y) {
  V v = d.ray(x, y);
  float c = noise2(v.x * 3 + GT * .02f, v.y * 9) + .5f * noise2(v.x * 11, v.y * 20);
  V lo, hi;
  switch (MOOD) {
    case NIGHT: lo = rgb(0x2b3e6b); hi = rgb(0x0b1430); break;
    case DUSK: lo = rgb(0xf0a07a); hi = rgb(0x4a3a7a); break;
    case SUNSET: lo = rgb(0xffb36b); hi = rgb(0x7b5ea8); break;
    case HOT: lo = rgb(0xfff2c8); hi = rgb(0x5fa8e8); break;
    case GOLD_HR: lo = rgb(0xffe2b0); hi = rgb(0x5a9ad8); break;
    default: lo = rgb(0xcfeaf6); hi = rgb(0x3b8fd8);
  }
  V sky = mix(lo, hi, smooth(v.y / .55f));
  float cl = (MOOD == NIGHT ? .1f : .45f) * smooth((c - .35f) / .5f) * smooth(v.y / .12f) * smooth((.5f - v.y) / .3f);
  sky = mix(sky, MOOD == SUNSET || MOOD == DUSK ? rgb(0xffd0b0) : white, cl);
  if (MOOD == NIGHT) { // moon + stars
    float st = noise2(v.x * 300, v.y * 300); if (st > .78f) sky += gray(160 * (st - .78f) * 5 * smooth(v.y / .2f));
    V m = norm(V{-.35f, .42f, -1}); float md = dot(v, m);
    if (md > .9993f) sky = rgb(0xfff6dc) * (.92f + .08f * noise2(v.x * 400, v.y * 400)); else sky += rgb(0x9fb8ff) * .5f * powf(sat((md - .995f) / .005f), 3);
  }
  if (MOOD == SUNSET || MOOD == HOT) { V sd = MOOD == HOT ? norm(V{.3f, .55f, -1}) : norm(V{.1f, .06f, -1}); float sdd = dot(v, sd);
    if (sdd > .9985f) sky = rgb(0xfff4d0) * 1.1f; else sky += rgb(0xffc070) * .6f * powf(sat((sdd - .97f) / .03f), 4); }
  return sky;
}

V qShade(Stage& d, int m, V p, V n, V eye, V c, V uv, int x, int y, float z) {
  float sh = d.shade(p, n), ndl = dot(n, d.lamp);
  float diff = smooth((ndl + .35f) / 1.35f) * (.25f + .75f * sh);
  float ao = d.ao(x, y, n, z);
  float rim = pow4(1 - sat(dot(n, eye)));
  V H = norm(eye + d.lamp);
  float spec = powf(sat(dot(n, H)), 40.f);
  V sunC = {1.18f, 1.06f, .9f}, skyC = rgb(0x9cc8ec) / 255.f, rimC = {1, 1, 1};
  float amb = .42f;
  switch (MOOD) {
    case NIGHT: sunC = V{.35f, .45f, .8f}; skyC = rgb(0x3a4f8a) / 255.f; amb = .5f; rimC = {.6f, .75f, 1.2f}; break;
    case DUSK: sunC = V{1.25f, .7f, .55f}; skyC = rgb(0x7a68a8) / 255.f; amb = .45f; rimC = {1.3f, .8f, .6f}; break;
    case SUNSET: sunC = V{1.35f, .85f, .55f}; skyC = rgb(0x8a78b8) / 255.f; amb = .42f; rimC = {1.4f, .9f, .6f}; break;
    case HOT: sunC = V{1.4f, 1.2f, .9f}; skyC = rgb(0xb8d8f0) / 255.f; amb = .4f; break;
    case GOLD_HR: sunC = V{1.3f, 1.05f, .78f}; break;
  }
  V b = c * (sunC * diff * 1.05f + skyC * (amb + .2f * n.y) * ao);
  if (m == HIDE) {
    float fuzz = noise(uv * 14) * .5f + noise(uv * 37) * .35f;
    b = b * (.92f + .16f * fuzz);
    b += c * rimC * .55f * rim * (.4f + .6f * sh) * smooth((ndl + .7f) / .9f);
    b += V{255, 236, 210} * .04f * pow8(sat(dot(n, H))) * sh;
  }
  if (m == EYE || m == GLAZE) b += V{255, 250, 240} * (m == EYE ? .9f : .45f) * spec * sh + V{255, 255, 255} * .06f * rim;
  if (m == LEAF) b = b * (.9f + .25f * noise(p * 6));
  if (m == WALL) b = c * (.85f + .2f * n.y) * (MOOD == NIGHT ? .5f : 1.f);
  if (m == WATER) {
    float fres = .04f + .6f * pow4(1 - sat(dot(n, eye)));
    V refl = MOOD == NIGHT ? rgb(0x2a3a66) : MOOD == SUNSET || MOOD == DUSK ? rgb(0xf0a888) : rgb(0xbfe3f7);
    b = mix(c * (MOOD == NIGHT ? .25f : .55f + .5f * sh), refl, fres);
    b += sunC * 255 * 1.2f * powf(sat(dot(n, H)), 120.f);
  }
  float haze = smooth((z - 6) / 34);
  V hz = MOOD == NIGHT ? rgb(0x1e2a50) : MOOD == SUNSET || MOOD == DUSK ? rgb(0xe8a890) : rgb(0xcfe6f2);
  return mix(b, hz, .6f * haze);
}

// ---------------------------------------------------------------- direction
struct Cam { V eye, at; float width, ap; V hero; };
void shoot(Stage& d, Cam c, float shake = 0) {
  V j = {shake * bipolar(uint32_t(GT * 30) * 3), shake * bipolar(uint32_t(GT * 30) * 3 + 1), 0};
  d.view(c.eye + j, c.at + j, c.width, c.hero, c.ap, 0);
}
float kick(float t, float at) { float k = t - at; return k > 0 && k < .25f ? .03f * (1 - k / .25f) : 0; }

