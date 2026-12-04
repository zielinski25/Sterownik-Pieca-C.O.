// Symulator poglądowy: prosty model kotła + regulator zdarzeniowy 1:1 z centralą 3.58.30–3.58.33
// (regulatorZdarzeniowy(): Tkor = surowa + poprawka(tau, D); Tf = EMA 0.2; v = regresja z 31 min × 60 [K/h];
//  pred = Tf + v·W/60; ruch gdy |pred − zad| > histereza i minęło ≥ odstęp min od ostatniego ruchu).
// Model kotła jest umowny — chodzi o kształt wykresu, nie o fizykę.
(function (root) {
  const ZD_OKNO_MIN = 30, ZD_ALPHA = 0.2, ZD_TAU_ART = 8.0;

  function poprawka(tauMin, D) {
    if (tauMin <= 1) return 0;
    return D * (1 - Math.exp(-(tauMin - 1) / ZD_TAU_ART));
  }

  function nachylenie(hist) {
    const n = hist.length;
    if (n < 3) return 0;
    let sx = 0, sy = 0, sxx = 0, sxy = 0;
    for (let i = 0; i < n; i++) { const x = i, y = hist[i]; sx += x; sy += y; sxx += x * x; sxy += x * y; }
    const mian = n * sxx - sx * sx;
    if (mian <= 0) return 0;
    return (n * sxy - sx * sy) / mian * 60;
  }

  // opts: { minut, zad, hist, odstep, odchyl, mnoznik, skok, W, Wzmiana:{minuta, W} | null,
  //         D (poprawka regulatora), Dreal (prawdziwy artefakt czujnika), pompaOn, pompaOff, seed }
  function symuluj(o) {
    const minut = o.minut ?? 180;
    let T = o.T0 ?? 55.5;            // prawdziwa temperatura wody w kotle
    let u = o.u0 ?? 0.45;            // otwarcie powietrza 0..1 (syberek+klapa uproszczone)
    let P = 0;                       // moc paleniska [K/min]
    const tauP = o.tauP ?? 14;       // bezwładność paleniska [min]
    const Pmax = o.Pmax ?? 0.55, Pmin = o.Pmin ?? 0.03;
    const kStrat = o.kStrat ?? 0.0065;
    const pompaOn = o.pompaOn ?? 1, pompaOff = o.pompaOff ?? 20;
    const Dreal = o.Dreal ?? 2.6;
    const D = o.D ?? 3.0;
    let seed = o.seed ?? 7;
    const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff - 0.5; };
    let paliwo = 1.0;                // powolny ubytek paliwa → wymusza pracę regulatora

    // stan regulatora
    let Tf = NaN, histBuf = [], ostRuch = -1e9, swiezy = false, swiezyMs = -1e9, tauMin = 0;
    const out = [];
    P = Pmin + (Pmax - Pmin) * u;    // start w równowadze mocy
    for (let m = 0; m < minut; m++) {
      const W = (o.Wzmiana && m >= o.Wzmiana.minuta) ? o.Wzmiana.W : o.W;
      const pompa = (m % (pompaOn + pompaOff)) < pompaOn;

      // --- kocioł (1 min)
      paliwo = Math.max(0.55, paliwo - (o.ubytekPaliwa ?? 0.0012));
      const Pcel = (Pmin + (Pmax - Pmin) * u) * paliwo;
      P += (Pcel - P) / tauP;
      let dT = P - kStrat * (T - 20) + 0.02 * rnd();
      if (pompa) dT -= (o.pompaChlodzi ?? 0.5);
      T += dT;

      // --- czujnik: po postoju pompy zaniża (artefakt), pompa odświeża
      if (pompa) { swiezy = true; swiezyMs = m; tauMin = 0; }
      else if (swiezy) swiezy = false;
      if (!swiezy && swiezyMs > -1e8) tauMin = m - swiezyMs;
      const Tsur = T - (swiezy ? 0 : Dreal * (1 - Math.exp(-Math.max(0, tauMin - 1) / ZD_TAU_ART))) + 0.05 * rnd();

      // --- regulator (krok co minutę)
      const Tk = Tsur + (swiezy ? 0 : poprawka(tauMin, D));
      Tf = isNaN(Tf) ? Tk : (ZD_ALPHA * Tk + (1 - ZD_ALPHA) * Tf);
      histBuf.push(Tf); if (histBuf.length > ZD_OKNO_MIN + 1) histBuf.shift();
      const v = nachylenie(histBuf);
      const pred = Tf + v * W / 60;
      let ruch = 0;
      const e = pred - o.zad;
      const zam = e > o.hist, otw = e < -o.hist;
      if ((zam || otw) && (m - ostRuch) >= o.odstep) {
        const mn = Math.abs(e) > o.odchyl ? o.mnoznik : 1;
        const krok = (o.skok ?? 0.10) * mn;
        const u2 = Math.min(1, Math.max(0, u + (zam ? -krok : krok)));
        if (u2 !== u) { u = u2; ostRuch = m; ruch = zam ? -1 : 1; }
      }
      out.push({ m, T, Tsur, Tk, Tf, v, pred, W, ruch, pompa, u, tau: tauMin, pop: Tk - Tsur });
    }
    return out;
  }

  root.SymRegulator = { symuluj, poprawka, nachylenie };
})(typeof window !== 'undefined' ? window : globalThis);
