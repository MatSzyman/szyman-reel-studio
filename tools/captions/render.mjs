// Burns word-by-word captions onto a video with HyperFrames. Fills tools/captions/captions.html into a HyperFrames
// project (temp/captions/<name>/: the video, the fonts, GSAP and one paused timeline with every caption chunk), then
// snapshots or renders it with the HyperFrames CLI (H.264 yuv420p, CRF 16, 1080x1920, the source's fps and audio).
//   node tools/captions/render.mjs --video in.mp4 --words captions.json --out out.mp4
//   node tools/captions/render.mjs --video in.mp4 --words captions.json --sheet sheet.png   one frame per caption chunk
//   node tools/captions/render.mjs --video in.mp4 --words captions.json --at 2.5,9.2 --sheet sheet.png
//   --project <dir>  where the HyperFrames project goes (default temp/captions/<video name>); open it with
//                    `npx hyperframes preview <dir>` to watch it in the browser
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..', '..');
const HF = 'hyperframes@0.10.46';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
if (!opt('video') || !opt('words') || !(opt('out') || opt('sheet'))) {
  console.error('usage: node tools/captions/render.mjs --video in.mp4 --words captions.json (--out out.mp4 | --sheet sheet.png [--at t1,t2])');
  process.exit(1);
}
const VIDEO = path.resolve(opt('video')), WORDS = path.resolve(opt('words'));
const name = path.basename(VIDEO, path.extname(VIDEO)).replace(/[^\w.-]+/g, '_');
const PROJ = path.resolve(opt('project', path.join(ROOT, 'temp', 'captions', name)));

const q = s => (process.platform === 'win32' ? `"${s}"` : s);   // spawn goes through cmd.exe on Windows (npx.cmd)
const run = (cmd, a, o = {}) => {
  const io = { stdio: o.capture ? ['ignore', 'pipe', 'inherit'] : 'inherit', encoding: 'utf8', maxBuffer: 1 << 26 };
  const r = process.platform === 'win32' ? spawnSync([cmd, ...a].join(' '), { ...io, shell: true }) : spawnSync(cmd, a, io);
  if (r.status !== 0) { console.error(`${cmd} ${a.join(' ')} failed (${r.status})`); process.exit(r.status || 1); }
  return r.stdout;
};

const probe = JSON.parse(run('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate:format=duration', '-of', 'json', q(VIDEO)], { capture: true }));
const [fn, fd] = probe.streams[0].r_frame_rate.split('/').map(Number);
const FPS_ARG = fd === 1 ? String(fn) : `${fn}/${fd}`, DUR = Math.floor(+probe.format.duration * 1000) / 1000;

// chunk timing: a chunk shows 40 ms before its first word and leaves 0.6 s after its last word (at least 0.5 s on
// screen), unless the next chunk takes over sooner; a chunk followed by a pause fades out on its own
const data = JSON.parse(fs.readFileSync(WORDS, 'utf8'));
const style = data.style || {};
const chunks = data.chunks.map(c => ({ words: c.words, show: +(c.words[0].t0 - 0.04).toFixed(3), top: c.top }));
chunks.forEach((c, i) => {
  const next = chunks[i + 1], end = c.words[c.words.length - 1].t1;
  c.hide = +(next ? Math.min(next.show, Math.max(end + 0.6, c.show + 0.5)) : end + 0.8).toFixed(3);
  c.gapAfter = !next || next.show - c.hide > 0.02;
  c.emoji = c.words.find(w => w.emoji);
});

const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const markup = chunks.map((c, i) => {
  const words = c.words.map(w => `<span class="w">${esc(w.w.replace(/[.,!;:]+$/, ''))}</span>`).join('');
  const emoji = c.emoji ? `<div class="emoji">${esc(c.emoji.emoji)}</div>` : '';
  const top = c.top != null ? c.top : (style.top != null ? style.top : 1270);
  return `    <div id="c${i}" class="clip cg" data-start="${c.show}" data-duration="${+(c.hide - c.show).toFixed(3)}" data-track-index="1" data-track-kind="captions"` +
    ` data-layout-allow-overflow><div class="box" style="top: ${top}px;"><div class="line">${words}</div>${emoji}</div></div>`;
}).join('\n');
const timing = {
  accent: data.accent || '#11F431', mode: data.mode || 'fill',
  chunks: chunks.map(c => ({ show: c.show, hide: c.hide, gapAfter: c.gapAfter, emoji: c.emoji ? c.emoji.t0 : null, words: c.words.map(w => ({ t0: w.t0 })) })),
};

// the project: video, fonts and GSAP under assets/ (the only folder HyperFrames serves in a render)
fs.rmSync(PROJ, { recursive: true, force: true });
fs.mkdirSync(path.join(PROJ, 'assets', 'fonts'), { recursive: true });
fs.mkdirSync(path.join(PROJ, 'assets', 'lib'), { recursive: true });
const vid = 'source' + path.extname(VIDEO).toLowerCase();
try { fs.linkSync(VIDEO, path.join(PROJ, 'assets', vid)); } catch { fs.copyFileSync(VIDEO, path.join(PROJ, 'assets', vid)); }
for (const f of ['Montserrat-VF.ttf', 'InterTight-VF.ttf']) fs.copyFileSync(path.join(HERE, 'fonts', f), path.join(PROJ, 'assets', 'fonts', f));
for (const f of ['preview-storage.js', 'gsap.min.js']) {
  fs.copyFileSync(path.join(ROOT, 'tools', 'lib', f), path.join(PROJ, 'assets', 'lib', f));
}
const fill = {
  FPS: +(fn / fd).toFixed(3), DUR, VIDEO: vid, CHUNKS: markup, DATA: JSON.stringify(timing).replace(/</g, '\\u003c'),
  FONT: style.font || 'Caption', SIZE: style.size || 80, WIDTH: style.width || 980,
  STROKE: style.stroke || '3px rgba(0, 0, 0, 0.55)',   // e.g. "5px rgba(0,0,0,.8)" over a white shirt
};
const html = fs.readFileSync(path.join(HERE, 'captions.html'), 'utf8').replace(/\{\{(\w+)\}\}/g, (m, k) => (k in fill ? fill[k] : m));
fs.writeFileSync(path.join(PROJ, 'index.html'), html);
fs.writeFileSync(path.join(PROJ, 'hyperframes.json'), JSON.stringify({ paths: { assets: 'assets' } }, null, 2) + '\n');
console.log(`project -> ${PROJ} (${chunks.length} chunks, ${DUR} s at ${FPS_ARG} fps)`);

if (opt('sheet')) {
  // each chunk at 70% of its time on screen (words have coloured, the pop has settled), over the real video frame
  const ts = opt('at') ? opt('at').split(',').map(Number) : chunks.map(c => +(c.show + 0.7 * (c.hide - c.show)).toFixed(2));
  const snaps = path.join(PROJ, 'snaps');
  run('npx', ['--yes', HF, 'snapshot', q(PROJ), '--at', ts.join(','), '--no-end', '-o', q(snaps)]);
  run('python', [q(path.join(ROOT, 'tools', 'sheet.py')), q(snaps), q(path.resolve(opt('sheet'))), '--scale', '0.25', '--cols', '6']);
  process.exit(0);
}

const out = path.resolve(opt('out'));
fs.mkdirSync(path.dirname(out), { recursive: true });
run('npx', ['--yes', HF, 'render', q(PROJ), '--quality', 'delivery', '--crf', '16', '--fps', FPS_ARG, '-o', q(out), '--skill=szyman-karaoke-captions']);
console.log('wrote', out);
