// The fridge and its refrigerant loop, in metres (1 unit = 1 m). Front of the fridge is +z, floor is y = 0.
// One closed curve carries the refrigerant: inside coils (evaporator) -> suction line through the back wall ->
// compressor -> outside coils on the back (condenser) -> tiny tube (capillary) -> back to the inside coils.
import * as THREE from 'three';

export const FW = 0.45, FH = 1.72, FZ0 = -0.33, FZ1 = 0.32, WALL = 0.05;
export const EZ = FZ0 + WALL + 0.03;   // inside coils, on the inner back wall
export const CZ = -0.47;               // outside coils, behind the back wall
export const COMP = new THREE.Vector3(0.16, 0.17, -0.58);   // compressor centre
export const SHELF = 0.92;             // shelf the food stands on
export const MILK = new THREE.Vector3(-0.16, SHELF, 0.02), APPLE = new THREE.Vector3(0.16, SHELF, 0.06);

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
type Seg = 'evap' | 'suction' | 'comp' | 'cond' | 'cap';
const P: {p: THREE.Vector3; seg: Seg}[] = [];
const add = (seg: Seg, ...ps: THREE.Vector3[]) => ps.forEach((p) => P.push({p, seg}));

// inside coils: five rows, left to right then back, ending at the right
const EROWS = [1.58, 1.48, 1.38, 1.28, 1.18];
EROWS.forEach((y, i) => (i % 2 ? add('evap', V(0.33, y, EZ), V(-0.33, y, EZ)) : add('evap', V(-0.33, y, EZ), V(0.33, y, EZ))));
add('suction', V(0.38, 1.16, EZ), V(0.38, 1.16, -0.41), V(0.38, 0.32, -0.41), V(0.33, 0.2, -0.55));
add('comp', V(0.22, 0.17, -0.58), V(0.1, 0.17, -0.58));
// discharge line runs up the left side to the top of the outside coils
add('cond', V(-0.02, 0.22, -0.55), V(-0.42, 0.24, -0.5), V(-0.42, 1.6, CZ));
const CROWS = [1.6, 1.45, 1.3, 1.15, 1.0, 0.85, 0.7, 0.55];
CROWS.forEach((y, i) => (i % 2 ? add('cond', V(0.36, y, CZ), V(-0.36, y, CZ)) : add('cond', V(-0.36, y, CZ), V(0.36, y, CZ))));
add('cap', V(-0.3, 0.48, -0.4), V(-0.25, 0.52, -0.39), V(-0.25, 1.66, -0.39), V(-0.33, 1.66, EZ));

export const CURVE = new THREE.CatmullRomCurve3(P.map((x) => x.p), true, 'centripetal');
// arc-length position (0..1) of each control point, from the curve's own length table
const N = 4000, pts = CURVE.getSpacedPoints(N);
const sOf = (p: THREE.Vector3) => { let b = 0, bd = 1e9; pts.forEach((q, i) => { const d = q.distanceToSquared(p); if (d < bd) { bd = d; b = i; } }); return b / N; };
const first = (seg: Seg) => sOf(P.find((x) => x.seg === seg)!.p);
export const S = {evap: first('evap'), suction: first('suction'), comp: first('comp'), cond: first('cond'), cap: first('cap')};
export const S_COND_ROWS = sOf(V(-0.36, 1.6, CZ));   // where the outside coils proper start
export const S_CAP_TUBE = sOf(V(-0.25, 0.52, -0.39));
export const LENGTH = CURVE.getLength();

// A sub-range of the loop as its own curve (for tubes of different thickness)
export class Part extends THREE.Curve<THREE.Vector3> {
  constructor(public a: number, public b: number) { super(); }
  getPoint(u: number, out = new THREE.Vector3()) { const s = this.a + (this.b - this.a) * u; return out.copy(CURVE.getPointAt(((s % 1) + 1) % 1)); }
}

// temperature 0 (cold) .. 1 (hot) along the loop; liquid or gas
const sm = (x: number) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
export const tempAt = (s: number) => {
  s = ((s % 1) + 1) % 1;
  if (s < S.suction) return 0.05 * sm((s - S.evap) / (S.suction - S.evap));
  if (s < S.comp) return 0.08;
  if (s < S.cond + 0.01) return 0.08 + 0.92 * sm((s - S.comp) / (S.cond + 0.01 - S.comp));
  if (s < S.cap) return 1 - 0.62 * sm((s - S_COND_ROWS) / (S.cap - S_COND_ROWS));
  if (s < S_CAP_TUBE + 0.01) return 0.38;
  return 0.38 * (1 - sm((s - S_CAP_TUBE - 0.01) / 0.05));
};
export const liquidAt = (s: number) => { s = ((s % 1) + 1) % 1; return s > S.cap - 0.06 || s < S.evap + (S.suction - S.evap) * 0.45 ? 1 : 0; };
const COLD = new THREE.Color('#3ea6ff'), MID = new THREE.Color('#dfe6ee'), HOT = new THREE.Color('#ff6a14');
export const tempColor = (k: number, out = new THREE.Color()) => k < 0.38 ? out.copy(COLD).lerp(MID, k / 0.38) : out.copy(MID).lerp(HOT, (k - 0.38) / 0.62);
// how fast the refrigerant goes round (loop fractions per second)
export const FLOW = 0.045;
