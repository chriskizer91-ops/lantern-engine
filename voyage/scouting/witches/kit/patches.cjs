// the few extra handles, as [file, find, replace]; each must be found (count given)
module.exports=[
['jester_kit.js',"anchor, defAction, FP, hasAction:","anchor, defAction, defStance, FLOORK, FP, hasAction:",1],
['jester_kit.js',"if (y < 0.012) { y = 0.012; hit = true; }","if (y < FLOORK.y + 0.012) { y = FLOORK.y + 0.012; hit = true; }",2],
['jester_kit.js',"  const WIND = V3(0, 0, 0);                           // apparent wind","  const FLOORK = { y: 0 };\n  const WIND = V3(0, 0, 0);                           // apparent wind",1],
['io_plus.js',"  const BLOW = { k: 0,","  const direct = { fn: null, hang: null, floor: null };\n  const BLOW = { k: 0,",1],
['io_plus.js',"o.Y.setFromAxisAngle(AY, Math.atan2(_p.x, _p.z)); }","o.Y.setFromAxisAngle(AY, Math.atan2(_p.x, _p.z)); if (direct.hang) o.Y.premultiply(direct.hang); }",1],
['io_plus.js',"if (_n.y < FLOOR) { const dy = cl(FLOOR - _c.y, -L, L)","const FL = direct.floor == null ? FLOOR : direct.floor; if (_n.y < FL) { const dy = cl(FL - _c.y, -L, L)",1],
['io_plus.js',"    // her body is in place: plant her feet, then her hands\n","    if (direct.fn) { const r = direct.fn({ T, dt, clock, SK, add, reaches, aims, fingers, ank, ANK, footP, SOFT, BLOW, carried, V3, lerp, sm, plant }); if (r) { if (r.plant != null) plant = r.plant; if (r.eyes != null) eyes = r.eyes; if (r.mouth) mouth = r.mouth; if (r.emo) emo = r.emo; } }\n    // her body is in place: plant her feet, then her hands\n",1],
['io_plus.js',"    fly: FLYP,       // Altars: (glide) how far into the flying pose she is; set by the host\n","    fly: FLYP, direct,\n",1],
];
