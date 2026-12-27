// Everything the painter needs to know about one moment. Read by C++, by ISPC and (as text) by painter.py. Floats only.
#define NPAL 12
#define NRING 256
struct State {
  float W, H, f, cx, cy;                       // picture size, focal length and centre, in pixels
  float o[3], r[3], u[3], d[3];                // camera: where, right, up, ahead
  float focus, aperture;                       // sharp at this distance; blur in pixels*metres
  float t;                                     // seconds
  // sky
  float palA[36], palB[36];                    // colour by height above the horizon (NPAL x rgb): away from the sun, towards it
  float sun[3], sunCol[3], sunDisc, sunGlow;
  float cloud, cloudT, cloudLit[3], cloudDark[3];
  float stars, milky, milkyWide, milkyN[3], milkyA[3];
  float moon[3], moonGain;
  float mirror;                                // 1: we are through the water, everything is the sky in it
  // ground
  float gAmb[3], gBack[3], gMoon[3], gTint[3]; // light on the grass: from the whole sky, through the blades, from above; a tint
  float iris;                                  // how much the field shows its rings and colours
  float Rp, Ri;                                // the pool, and the edge of the clearing
  float height;                                // grass height
  float wind[2], windAmp, windT, gust, comb;
  float ring[256], ringC, ringAmp, ringFine;   // the last seconds of the song, travelling outwards from the pool
  float shake;
  // fog
  float fogD, fogH, fogT, fogCol[3], fogSun[3];
  float bankD, bankH, bankR, bankW, bankCol[3];// the white fog outside the clearing
  float veil, veilCol[3];                      // fog so thick that nothing has an edge
  float voidGlow;
  // water
  float rip, ripT, ripF;
  float mapScale, mapGain;                     // the map of firefly light on the ground
  float grain, seed;
  float spare[16];
};
