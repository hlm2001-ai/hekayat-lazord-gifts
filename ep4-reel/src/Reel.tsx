import {loadFont} from './font';
import {AbsoluteFill, Audio, Img, Easing, interpolate, OffthreadVideo, random, Sequence, staticFile, useCurrentFrame} from 'remotion';
import reel from './reel.json';

loadFont();

export const FPS = 30;
const f = (seconds: number) => Math.round(seconds * FPS);

type Line = {ar: string; en: string; start: number; end: number};
type Insert = {clip: string; at: number; dur: number; zoom?: number; origin?: string};
type Shot = {rate?: number; punch?: number; face?: number[]; marks?: number[]; sparkle?: number; inserts?: Insert[]; id: string; clip: string; audio?: string; from: number; dur: number; volume?: number; fx?: string[]; lift?: boolean; lines?: Line[]};
type Sfx = {src: string; shot: string; at: number; dur: number; trim?: number; volume: number; fade?: number};

let cursor = 0;
const shots = (reel.shots as Shot[]).map((shot) => {
  const at = cursor;
  cursor += f(shot.dur);
  return {...shot, at, frames: f(shot.dur)};
});
const OUTRO_AT = cursor;
export const TOTAL_FRAMES = cursor + f(reel.outro);
const startOf = (id: string) => shots.find((s) => s.id === id)!.at;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const Subtitle: React.FC<{line: Line}> = ({line}) => {
  const frame = useCurrentFrame();
  return (
    // One fixed position for every line, clear of Instagram's own caption.
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', padding: '0 30px 300px'}}>
      <div
        style={{
          opacity: interpolate(frame, [0, 3], [0, 1], clamp),
          color: '#fff',
          textAlign: 'center',
          textWrap: 'balance',
          padding: '26px 24px',
          background: 'radial-gradient(closest-side, rgba(8,6,18,0.72), rgba(8,6,18,0.55) 65%, rgba(8,6,18,0))',
          textShadow: '0 0 3px rgba(8,4,14,1), 0 0 6px rgba(8,4,14,1), 0 2px 10px rgba(8,4,14,1), 0 0 26px rgba(8,4,14,0.9)',
        }}
      >
        <div style={{fontFamily: 'Amiri, serif', fontSize: 70, lineHeight: 1.38, direction: 'rtl'}}>{line.ar}</div>
        <div style={{fontFamily: 'Montserrat, sans-serif', fontSize: 43, fontWeight: 600, lineHeight: 1.3, direction: 'ltr'}}>{line.en}</div>
      </div>
    </AbsoluteFill>
  );
};

const edge = (frames: number) => (x: number) => interpolate(x, [0, 2, frames - 2, frames], [0, 1, 1, 0], clamp);

const Clip: React.FC<{shot: Shot & {frames: number}}> = ({shot}) => {
  const frame = useCurrentFrame();
  const fx = shot.fx ?? [];
  // Shake strength in pixels: a short jolt, a constant scream shake, or a fading rumble.
  const power = fx.includes('shake') ? 13 : fx.includes('hit') ? interpolate(frame, [0, 10], [20, 0], clamp) : fx.includes('rumble') ? interpolate(frame, [0, 40], [16, 0], clamp) : 0;
  const move = (k: string) => (random(`${k}${frame}`) - 0.5) * 2 * power;
  const volume = (x: number) => 0.8 * (shot.volume ?? 1) * edge(shot.frames)(x);
  // Quick push into the husband's face when he hears the goat, then back out.
  const [a, b] = (shot.face ?? [1e4, 2e4]).map(f);
  const face = interpolate(frame, [a, a + 4, b, b + 4], [0, 1, 1, 0], {...clamp, easing: Easing.inOut(Easing.quad)});
  const src = staticFile(`clips/clip-${shot.clip}.mp4`);
  return (
    <>
      <OffthreadVideo
        src={src}
        trimBefore={f(shot.from)}
        playbackRate={shot.rate ?? 1}
        muted={Boolean(shot.audio)}
        volume={volume}
        style={{width: '100%', height: '100%', objectFit: 'cover', transformOrigin: shot.lift ? 'top' : shot.face ? '41% 17%' : shot.punch ? '50% 28%' : 'center', transform: shot.lift ? 'translateY(-190px) scale(1.1)' : `translate(${move('x')}px, ${move('y')}px) scale(${(1 + power / 420) * (shot.punch ?? 1) * (1 + 1.15 * face)})`}}
      />
      {shot.audio ? <Audio src={staticFile(`audio/${shot.audio}.wav`)} trimBefore={f(shot.from)} playbackRate={shot.rate ?? 1} volume={volume} /> : null}
    </>
  );
};

// Fast silent cutaway to an earlier episode, with a small flash on the cut.
const Cutaway: React.FC<{cut: Insert}> = ({cut}) => {
  const frame = useCurrentFrame();
  const z = (cut.zoom ?? 1) * interpolate(frame, [0, f(cut.dur)], [1, 1.07]);
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <OffthreadVideo muted src={staticFile(`clips/clip-${cut.clip}.mp4`)} style={{width: '100%', height: '100%', objectFit: 'cover', transformOrigin: cut.origin ?? 'center', transform: `scale(${z})`}} />
      <AbsoluteFill style={{background: '#fff3dc', opacity: interpolate(frame, [0, 4], [0.6, 0], clamp)}} />
    </AbsoluteFill>
  );
};

const STARS = [[455, 905, 0, 95], [690, 985, 4, 70], [560, 1120, 8, 110], [430, 1210, 12, 60], [665, 1255, 15, 85], [385, 1010, 18, 60], [600, 860, 21, 80], [720, 1400, 11, 60], [470, 1480, 6, 70]];
const Sparkles: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      {STARS.map(([x, y, at, size]) => {
        const k = interpolate(frame - at, [0, 5, 14], [0, 1, 0], clamp);
        return (
          <svg key={at} viewBox="-50 -50 100 100" style={{position: 'absolute', left: x - size / 2, top: y - size / 2, width: size, overflow: 'visible', scale: String(k), opacity: k, rotate: `${frame * 2}deg`, filter: 'drop-shadow(0 0 10px #ffe7a8)'}}>
            <path d="M0-50Q5-5 50 0Q5 5 0 50Q-5 5-50 0Q-5-5 0-50Z" fill="#fffaf0" />
          </svg>
        );
      })}
    </AbsoluteFill>
  );
};

const Marks: React.FC<{frames: number}> = ({frames}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      {[[185, 120, -14, 0], [800, 300, 13, 5]].map(([x, y, tilt, wait]) => {
        const k = interpolate(frame - wait, [0, 5, 8], [0, 1.2, 1], clamp) * interpolate(frame, [frames - 6, frames], [1, 0], clamp);
        return (
          <div key={x} style={{position: 'absolute', left: x - 100, top: y - 20, width: 200, textAlign: 'center', fontFamily: 'Montserrat, sans-serif', fontWeight: 600, fontSize: 210, lineHeight: 1, color: '#ffd35c', WebkitTextStroke: '14px #1a1024', paintOrder: 'stroke fill', scale: String(k), rotate: `${tilt + 5 * Math.sin(frame / 5 + wait)}deg`, filter: 'drop-shadow(0 6px 14px rgba(8,4,14,0.6))'}}>؟</div>
        );
      })}
    </AbsoluteFill>
  );
};

const Effect: React.FC<{sfx: Sfx}> = ({sfx}) => {
  const n = f(sfx.dur);
  const fade = f(sfx.fade ?? 0.15);
  return (
    <Sequence from={startOf(sfx.shot) + f(sfx.at)} durationInFrames={n} layout="none">
      <Audio src={staticFile(sfx.src)} trimBefore={f(sfx.trim ?? 0)} volume={(x) => sfx.volume * interpolate(x, [0, fade, n - 6, n], [0, 1, 1, 0], clamp)} />
    </Sequence>
  );
};

// Closing logo and handle in the night sky above the courtyard, with no music.
const Outro: React.FC = () => {
  const frame = useCurrentFrame();
  const show = interpolate(frame, [2, 12], [0, 1], clamp);
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <Img src={staticFile('end.png')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      <AbsoluteFill style={{background: 'linear-gradient(rgba(6,8,24,0.72), rgba(6,8,24,0.5) 38%, rgba(6,8,24,0.12) 60%)', opacity: show}} />
      <AbsoluteFill style={{alignItems: 'center', paddingTop: 330, opacity: show, translate: `0 ${(1 - show) * 18}px`, filter: 'drop-shadow(0 3px 18px rgba(4,6,20,0.8))'}}>
        <Img src={staticFile('logo.svg')} style={{width: 640}} />
        <div dir="ltr" style={{fontFamily: 'Montserrat, sans-serif', fontSize: 52, color: '#fff', marginTop: 26, letterSpacing: 1}}>@thehlmverse</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Reel: React.FC = () => (
  <AbsoluteFill style={{background: 'black'}}>
    {shots.map((shot) => (
      <Sequence key={shot.id} name={shot.id} from={shot.at} durationInFrames={shot.frames} style={{overflow: 'hidden'}}>
        <Clip shot={shot} />
      </Sequence>
    ))}
    {shots.flatMap((s) => (s.inserts ?? []).map((c) => (
      <Sequence key={c.clip} name={c.clip} from={s.at + f(c.at)} durationInFrames={f(c.at + c.dur) - f(c.at)}>
        <Cutaway cut={c} />
      </Sequence>
    )))}
    {shots.filter((s) => s.sparkle).map((s) => (
      <Sequence key={s.id} name="Sparkles" from={s.at + f(s.sparkle!)} durationInFrames={38}>
        <Sparkles />
      </Sequence>
    ))}
    {shots.filter((s) => s.marks).map((s) => (
      <Sequence key={s.id} name="Question marks" from={s.at + f(s.marks![0])} durationInFrames={f(s.marks![1] - s.marks![0])}>
        <Marks frames={f(s.marks![1] - s.marks![0])} />
      </Sequence>
    ))}
    <Sequence name="Logo" from={OUTRO_AT}>
      <Outro />
    </Sequence>
    {shots.flatMap((shot) =>
      (shot.lines ?? []).map((line) => (
        <Sequence key={line.ar + line.start} from={shot.at + f(line.start)} durationInFrames={f(line.end - line.start)}>
          <Subtitle line={line} />
        </Sequence>
      )),
    )}
    {(reel.sfx as Sfx[]).map((s, i) => (
      <Effect key={i} sfx={s} />
    ))}
    <Audio loop src={staticFile('audio/night.mp3')} volume={0.35} />
  </AbsoluteFill>
);
