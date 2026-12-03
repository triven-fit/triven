// Flyby video for the Instagram dialog: the route traces itself over the map at a chosen speed (5x to 100x real time),
// with live time, distance, pace or speed and heart rate, then settles on the finished post image.
// Drawn on a canvas and encoded on the device with WebCodecs (H.264), packed into an MP4; nothing is uploaded.
import { drawRouteMap, projector } from './mapcanvas.js?v=1796278403';
import { rows } from './process.js?v=1796278403';
import { mainDevice } from './garmin.js?v=1796278403';
import * as U from './units.js?v=1796278403';

const FPS = 30, INTRO = 0.6, OUTRO = 3, FADE = 0.5, MAX_LEN = 180;
const SIZES = { post: [1080, 1350], story: [1080, 1920] };
const SPORTCOL = { run: '#22a05a', bike: '#3987e5', swim: '#9085e9', transition: '#8d959a', other: '#4fd081' };
const fmtDur = s => { s = Math.max(0, Math.round(s)); const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60; return h ? `${h}:${String(m).padStart(2, '0')}:${String(x).padStart(2, '0')}` : `${m}:${String(x).padStart(2, '0')}`; };

// the GPS points we can animate: [{t, lat, lon, dist, hr, seg}]
export function flybyPoints(a, streams) {
  if (!streams || !streams.fields?.includes('lat')) return [];
  const secs = (a.sections || []).map(s => ({ start: +s.start_offset_s, sport: s.sport })).sort((x, y) => x.start - y.start);
  const segOf = t => { for (let i = secs.length - 1; i >= 0; i--) if (t >= secs[i].start - 0.5) return i; return 0; };
  return rows(streams).filter(r => r.lat != null && r.lon != null && r.t != null).map(r => ({ t: +r.t, lat: r.lat, lon: r.lon, dist: r.dist, hr: r.hr, seg: segOf(r.t), sport: secs[segOf(r.t)]?.sport || a.sport }));
}
export const flybySupported = () => typeof VideoEncoder === 'function' && typeof VideoFrame === 'function';
// how long the video is at this speed, in seconds
export const flybyLength = (pts, speed) => pts.length < 2 ? 0 : (pts[pts.length - 1].t - pts[0].t) / speed + INTRO + OUTRO;
export const FLYBY_MAX = MAX_LEN;

async function pickCodec(W, H) {
  for (const codec of ['avc1.640033', 'avc1.4d0033', 'avc1.640028', 'avc1.42003e']) {
    const cfg = { codec, width: W, height: H, bitrate: 8_000_000, framerate: FPS, avc: { format: 'avc' } };
    try { if ((await VideoEncoder.isConfigSupported(cfg)).supported) return cfg; } catch { /* try the next */ }
  }
  return null;
}

// Draws the flyby. Opaque: over its own dark map (the flyby video). Transparent: route, numbers and brand only,
// with dark fades top and bottom for legibility, laid over someone's own video.
// paint(ctx, t) draws the moment t (seconds into the activity); speedLabel goes in the corner.
export async function makePainter(a, pts, { size = 'post', withLine = '', transparent = false, speedLabel = '' }) {
  const [W, H] = SIZES[size];
  await Promise.all([document.fonts.load('700 80px "Barlow Semi Condensed"'), document.fonts.load('600 40px "Barlow Semi Condensed"'), document.fonts.load('500 30px Inter')]).catch(() => {});
  const panelH = size === 'story' ? 560 : 470, mapH = H - panelH + 80;
  const step = Math.max(1, Math.floor(pts.length / 4000));
  const trk = pts.filter((p, i) => i % step === 0 || i === pts.length - 1).map(p => [p.lat, p.lon, p.seg]);
  const pad = 110;
  const P = projector(trk, 0, 0, W, mapH, pad);
  const xy = pts.map(p => P(p.lat, p.lon));
  const bg = Object.assign(document.createElement('canvas'), { width: W, height: H }), bx = bg.getContext('2d');
  let g;
  if (!transparent) {
    bx.fillStyle = '#121416'; bx.fillRect(0, 0, W, H);
    // the whole route faint underneath, so you can see where it's heading
    await drawRouteMap(bx, trk, 0, 0, W, mapH, { dark: true, pad, colour: 'rgba(255,255,255,.26)', width: 7, glow: false, dim: 0.12 });
    g = bx.createLinearGradient(0, 0, 0, 280); g.addColorStop(0, 'rgba(10,12,13,.8)'); g.addColorStop(1, 'rgba(10,12,13,0)'); bx.fillStyle = g; bx.fillRect(0, 0, W, 280);
    g = bx.createLinearGradient(0, mapH - 220, 0, mapH); g.addColorStop(0, 'rgba(18,20,22,0)'); g.addColorStop(1, 'rgba(18,20,22,1)'); bx.fillStyle = g; bx.fillRect(0, mapH - 220, W, 220);
    bx.fillStyle = '#121416'; bx.fillRect(0, mapH, W, H - mapH);
  } else {
    // fades so white text reads over any footage
    g = bx.createLinearGradient(0, 0, 0, 260); g.addColorStop(0, 'rgba(0,0,0,.55)'); g.addColorStop(1, 'rgba(0,0,0,0)'); bx.fillStyle = g; bx.fillRect(0, 0, W, 260);
    const fy = H - panelH - 120; g = bx.createLinearGradient(0, fy, 0, H); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.35, 'rgba(0,0,0,.55)'); g.addColorStop(1, 'rgba(0,0,0,.8)'); bx.fillStyle = g; bx.fillRect(0, fy, W, H - fy);
    // the whole route, faint, on its own (no map)
    bx.lineJoin = bx.lineCap = 'round';
    for (const [w, col] of [[13, 'rgba(0,0,0,.35)'], [7, 'rgba(255,255,255,.45)']]) {
      bx.beginPath(); bx.lineWidth = w; bx.strokeStyle = col;
      xy.forEach((p, i) => { if (i && pts[i].t - pts[i - 1].t <= 120) bx.lineTo(...p); else bx.moveTo(...p); }); bx.stroke();
    }
  }
  bx.save(); if (transparent) { bx.shadowColor = 'rgba(0,0,0,.6)'; bx.shadowBlur = 10; }
  // brand, top left
  bx.font = '700 46px "Barlow Semi Condensed"'; let x = 70;
  for (const ch of 'TRIVEN') { bx.fillStyle = ch === 'V' ? '#4fd081' : '#f3f5f4'; bx.fillText(ch, x, 112); x += bx.measureText(ch).width + 6; }
  bx.fillStyle = '#4fd081'; bx.font = '600 46px "Barlow Semi Condensed"'; bx.fillText('.fit', x - 2, 112);
  bx.restore();
  // speed, top right
  if (speedLabel) {
    bx.font = '600 28px Inter'; const sw = bx.measureText(speedLabel).width + 40;
    bx.fillStyle = transparent ? 'rgba(0,0,0,.45)' : 'rgba(79,208,129,.18)'; bx.strokeStyle = '#4fd081'; bx.lineWidth = 2; bx.beginPath(); bx.roundRect(W - 70 - sw, 72, sw, 52, 26); bx.fill(); bx.stroke();
    bx.fillStyle = '#4fd081'; bx.fillText(speedLabel, W - 70 - sw + 20, 108);
  }
  // title and date at the top of the panel
  bx.save(); if (transparent) { bx.shadowColor = 'rgba(0,0,0,.6)'; bx.shadowBlur = 10; }
  const py = H - panelH + 40;
  bx.fillStyle = '#f3f5f4'; bx.font = '700 66px "Barlow Semi Condensed"';
  let title = a.name; while (bx.measureText(title).width > W - 140 && title.length > 3) title = title.slice(0, -2).trimEnd() + '…';
  bx.fillText(title, 70, py + 56);
  const dt = new Date(Date.parse(a.start_time) + a.utc_offset_min * 60000);
  const day = dt.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }).replace(/,/g, '');
  bx.font = '500 30px Inter'; bx.fillStyle = 'rgba(243,245,244,.8)'; bx.fillText(day, 70, py + 104);
  if (withLine) { const dw = bx.measureText(day + '  ·  ').width; bx.fillText('·', 70 + bx.measureText(day + '  ').width, py + 104); bx.fillStyle = '#4fd081'; bx.font = '600 30px Inter'; bx.fillText(withLine, 70 + dw, py + 104); }
  const dev = mainDevice(a.device);
  if (dev) { bx.fillStyle = 'rgba(243,245,244,.65)'; bx.font = '500 24px Inter'; bx.textAlign = 'right'; bx.fillText(dev, W - 70, H - 36); }
  bx.restore();

  // the line drawn so far lives on its own canvases, added to as the clock runs
  const under = Object.assign(document.createElement('canvas'), { width: W, height: H }), ux = under.getContext('2d');
  const trail = Object.assign(document.createElement('canvas'), { width: W, height: H }), tx = trail.getContext('2d');
  for (const c of [ux, tx]) { c.lineJoin = 'round'; c.lineCap = 'round'; }
  ux.strokeStyle = 'rgba(0,0,0,.5)'; ux.lineWidth = 16; tx.lineWidth = 9;
  let drawn = 0;
  const extend = upto => {
    for (let i = Math.max(1, drawn); i <= upto; i++) {
      if (pts[i].t - pts[i - 1].t > 120) continue;   // a long GPS gap: don't draw a straight line across it
      for (const [c, col] of [[ux, null], [tx, SPORTCOL[pts[i].sport] || SPORTCOL.other]]) {
        c.beginPath(); c.moveTo(...xy[i - 1]); c.lineTo(...xy[i]); if (col) c.strokeStyle = col; c.stroke();
      }
    }
    drawn = Math.max(drawn, upto + 1);
  };

  const t0 = pts[0].t, t1 = pts[pts.length - 1].t;
  let ii = 0, back = 0;
  const idxAt = t => { if (t < pts[ii].t) ii = back = 0; while (ii < pts.length - 2 && pts[ii + 1].t <= t) ii++; return ii; };
  const distAt = (i, t) => { const a0 = pts[i], a1 = pts[i + 1] || a0; if (a0.dist == null) return null; const f = a1.t > a0.t ? Math.min(1, (t - a0.t) / (a1.t - a0.t)) : 0; return a0.dist + ((a1.dist ?? a0.dist) - a0.dist) * f; };
  const cols = (W - 140) / 4, sy = H - 92;
  const stat = (ctx, i, v, u) => { const sx = 70 + i * cols; ctx.fillStyle = '#f3f5f4'; ctx.font = '700 72px "Barlow Semi Condensed"'; ctx.fillText(v, sx, sy - 34); ctx.fillStyle = 'rgba(243,245,244,.8)'; ctx.font = '500 28px Inter'; ctx.fillText(u, sx, sy + 4); };

  const paint = (ctx, tAct) => {
    const t = Math.min(t1, Math.max(t0, tAct));
    const i = idxAt(t), p0 = pts[i], p1 = pts[i + 1] || p0;
    extend(i);
    ctx.drawImage(bg, 0, 0); ctx.drawImage(under, 0, 0); ctx.drawImage(trail, 0, 0);
    const f = p1.t > p0.t ? Math.min(1, Math.max(0, (t - p0.t) / (p1.t - p0.t))) : 0;
    const hx = xy[i][0] + ((xy[i + 1] || xy[i])[0] - xy[i][0]) * f, hy = xy[i][1] + ((xy[i + 1] || xy[i])[1] - xy[i][1]) * f;
    const col = SPORTCOL[p0.sport] || SPORTCOL.other;
    if (i > 0) { ctx.beginPath(); ctx.moveTo(...xy[i]); ctx.lineTo(hx, hy); ctx.strokeStyle = col; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.stroke(); }
    ctx.save(); ctx.shadowColor = 'rgba(79,208,129,.9)'; ctx.shadowBlur = 28;
    ctx.beginPath(); ctx.arc(hx, hy, 15, 0, 7); ctx.fillStyle = '#ffffff'; ctx.fill(); ctx.restore();
    ctx.beginPath(); ctx.arc(hx, hy, 15, 0, 7); ctx.lineWidth = 6; ctx.strokeStyle = col; ctx.stroke();
    const d = distAt(i, t);
    while (back < i && pts[back + 1].t <= t - 30) back++;
    const dBack = distAt(back, Math.max(t0, t - 30)), dtb = t - Math.max(t0, t - 30);
    const v = d != null && dBack != null && dtb > 5 ? (d - dBack) / dtb : null;   // m/s over the last 30 s
    ctx.save(); if (transparent) { ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 10; }
    stat(ctx, 0, fmtDur(t - t0), 'time');
    stat(ctx, 1, d != null ? U.toD(d).toFixed(2) : '–', U.dU());
    if (p0.sport === 'swim') stat(ctx, 2, v > 0.2 ? U.mmss(100 / v) : '–', '/100 m');
    else if (p0.sport === 'bike') stat(ctx, 2, v != null ? U.kmhTo(v * 3.6).toFixed(1) : '–', U.sU());
    else stat(ctx, 2, v > 0.5 ? U.mmss(U.paceMs(v)) : '–', U.pU());
    if (p0.hr) stat(ctx, 3, String(Math.round(p0.hr)), 'bpm');
    ctx.restore();
  };
  return { W, H, t0, t1, paint };
}

// The flyby video: a: the activity (with sections), pts from flybyPoints, outro: the finished post image (same size)
export async function renderFlyby(a, pts, { size = 'post', speed = 20, withLine = '' } = {}, outro, onProgress = () => {}, signal = null) {
  const [W0, H0] = SIZES[size];
  const cfg = await pickCodec(W0, H0);
  if (!cfg) throw new Error('This browser can’t make videos. Try the latest Safari or Chrome.');
  const { Muxer, ArrayBufferTarget } = await import('./vendor/mp4-muxer.mjs');
  const { W, H, t0, t1, paint } = await makePainter(a, pts, { size, withLine, speedLabel: `${speed}× speed` });
  const c = Object.assign(document.createElement('canvas'), { width: W, height: H }), ctx = c.getContext('2d');
  const frameAt = vt => { paint(ctx, t0 + Math.max(0, vt - INTRO) * speed); return c; };

  const runLen = (t1 - t0) / speed, total = Math.ceil((INTRO + runLen + OUTRO) * FPS);
  const target = new ArrayBufferTarget();
  const muxer = new Muxer({ target, video: { codec: 'avc', width: W, height: H, frameRate: FPS }, fastStart: 'in-memory' });
  let err = null;
  const enc = new VideoEncoder({ output: (chunk, meta) => muxer.addVideoChunk(chunk, meta), error: e => { err = e; } });
  enc.configure(cfg);
  const endAt = INTRO + runLen;
  let last = null;
  for (let n = 0; n < total; n++) {
    if (signal?.aborted) { try { enc.close(); } catch { /* closed */ } throw new DOMException('Stopped', 'AbortError'); }
    if (err) throw err;
    const vt = n / FPS;
    let src;
    if (vt <= endAt) { src = frameAt(vt); }
    else {
      // hold the finished route, then fade to the post image
      if (!last) { last = Object.assign(document.createElement('canvas'), { width: W, height: H }); last.getContext('2d').drawImage(frameAt(endAt), 0, 0); }
      const k = Math.min(1, Math.max(0, (vt - endAt - 0.6) / FADE));
      ctx.globalAlpha = 1; ctx.drawImage(last, 0, 0);
      if (outro && k > 0) { ctx.globalAlpha = k; ctx.drawImage(outro, 0, 0, W, H); ctx.globalAlpha = 1; }
      src = c;
    }
    const frame = new VideoFrame(src, { timestamp: Math.round(n * 1e6 / FPS), duration: Math.round(1e6 / FPS) });
    enc.encode(frame, { keyFrame: n % (FPS * 2) === 0 }); frame.close();
    if (enc.encodeQueueSize > 8) await new Promise(r => enc.addEventListener('dequeue', r, { once: true }));
    if (n % 15 === 0) { onProgress(n / total); await new Promise(r => setTimeout(r, 0)); }
  }
  await enc.flush(); enc.close();
  if (err) throw err;
  muxer.finalize(); onProgress(1);
  return new Blob([target.buffer], { type: 'video/mp4' });
}

// How long a video file is, in seconds (null if it can't be read)
export async function clipLength(file) {
  try {
    const MB = await import('./vendor/mediabunny.min.mjs');
    const input = new MB.Input({ source: new MB.BlobSource(file), formats: MB.ALL_FORMATS });
    return await input.computeDuration();
  } catch { return null; }
}

// Your own video with the route laid over it, sound kept. overlay: 'flyby' (drawn across the whole clip) or 'map' (sticker: a still image)
export async function overlayVideo(file, a, pts, { size = 'post', withLine = '', overlay = 'flyby' } = {}, sticker = null, onProgress = () => {}, signal = null) {
  const [W, H] = SIZES[size];
  const MB = await import('./vendor/mediabunny.min.mjs');
  const input = new MB.Input({ source: new MB.BlobSource(file), formats: MB.ALL_FORMATS });
  const clip = await input.computeDuration();
  if (!(clip > 0)) throw new Error('Couldn’t read that video.');
  let paint = null, t0 = 0, t1 = 0;
  if (overlay === 'flyby') {
    const span = pts[pts.length - 1].t - pts[0].t;
    ({ paint, t0, t1 } = await makePainter(a, pts, { size, withLine, transparent: true, speedLabel: `${Math.max(1, Math.round(span / clip))}× speed` }));
  }
  // map and stats: the sticker over the same dark fades as the flyby, so white text reads over bright footage
  let over = null;
  if (!paint && sticker) {
    over = Object.assign(document.createElement('canvas'), { width: W, height: H }); const ox = over.getContext('2d');
    let g = ox.createLinearGradient(0, 0, 0, 260); g.addColorStop(0, 'rgba(0,0,0,.5)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ox.fillStyle = g; ox.fillRect(0, 0, W, 260);
    const fy = H * 0.55; g = ox.createLinearGradient(0, fy, 0, H); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.45, 'rgba(0,0,0,.5)'); g.addColorStop(1, 'rgba(0,0,0,.75)'); ox.fillStyle = g; ox.fillRect(0, fy, W, H - fy);
    ox.drawImage(sticker, 0, 0, W, H);
  }
  const c = Object.assign(document.createElement('canvas'), { width: W, height: H }), ctx = c.getContext('2d');
  const output = new MB.Output({ format: new MB.Mp4OutputFormat({ fastStart: 'in-memory' }), target: new MB.BufferTarget() });
  const conv = await MB.Conversion.init({
    input, output,
    video: {
      width: W, height: H, fit: 'cover', frameRate: 30, codec: 'avc', quality: MB.QUALITY_HIGH, forceTranscode: true,
      process: sample => {
        ctx.clearRect(0, 0, W, H); sample.draw(ctx, 0, 0, W, H);
        if (paint) paint(ctx, t0 + Math.min(1, sample.timestamp / clip) * (t1 - t0));
        else if (over) ctx.drawImage(over, 0, 0);
        return c;
      },
    },
    // no codec named: the sound is copied as it is when MP4 can hold it (phone videos: AAC), converted only if not
    audio: {},
  });
  if (!conv.isValid) throw new Error('This video can’t be converted in this browser' + (conv.discardedTracks?.[0]?.reason ? ` (${conv.discardedTracks[0].reason})` : '') + '.');
  const lostSound = (conv.discardedTracks || []).some(d => d.track?.type === 'audio' || d.track?.isAudioTrack?.());
  conv.onProgress = p => onProgress(p);
  signal?.addEventListener('abort', () => conv.cancel(), { once: true });
  try { await conv.execute(); }
  catch (e) { if (signal?.aborted) throw new DOMException('Stopped', 'AbortError'); throw e; }
  const blob = new Blob([output.target.buffer], { type: 'video/mp4' });
  blob.lostSound = lostSound;
  return blob;
}
