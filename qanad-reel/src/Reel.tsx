import {loadFont} from './font';
import {AbsoluteFill, Audio, Easing, Img, interpolate, random, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import reel from './reel.json';

loadFont();

export const FPS = 24;
const f = (seconds: number) => Math.round(seconds * FPS);

type Line = {ar: string; en: string; start: number; end: number};
type Move = {scale: [number, number]; x?: [number, number]; y?: [number, number]; rotate?: [number, number]; shake?: number; origin?: string; fast?: boolean};
type Shot = {id: string; clip?: string; still?: string; from?: number; dur: number; volume?: number; move?: Move; fx?: string[]; lines?: Line[]};
type Sfx = {src: string; shot: string; at: number; dur: number; trim?: number; volume: number; fade?: number};

let cursor = 0;
const shots = (reel.shots as unknown as Shot[]).map((shot) => {
  const at = cursor;
  cursor += f(shot.dur);
  return {...shot, at, frames: f(shot.dur)};
});
export const TOTAL_FRAMES = cursor;
const startOf = (id: string) => shots.find((s) => s.id === id)!.at;

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const Subtitle: React.FC<{line: Line}> = ({line}) => {
  const frame = useCurrentFrame();
  return (
    // Bottom 420px stays clear of Instagram's own buttons and caption.
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', padding: '0 20px 394px'}}>
      <div
        style={{
          opacity: interpolate(frame, [0, 3], [0, 1], clamp),
          color: '#fff',
          textAlign: 'center',
          textWrap: 'balance',
          padding: '26px 70px',
          // Soft shade so white text stays readable over the white dishdasha.
          background: 'radial-gradient(closest-side, rgba(14,6,10,0.62), rgba(14,6,10,0.42) 60%, rgba(14,6,10,0))',
          textShadow: '0 0 3px rgba(20,4,10,1), 0 0 6px rgba(20,4,10,1), 0 2px 10px rgba(20,4,10,1), 0 0 26px rgba(20,4,10,0.9)',
        }}
      >
        <div style={{fontFamily: 'Amiri, serif', fontSize: 72, lineHeight: 1.4, direction: 'rtl'}}>{line.ar}</div>
        <div style={{fontFamily: 'Montserrat, sans-serif', fontSize: 37, lineHeight: 1.3, direction: 'ltr'}}>{line.en}</div>
      </div>
    </AbsoluteFill>
  );
};

const Still: React.FC<{src: string; move: Move}> = ({src, move}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const p = interpolate(frame, [0, durationInFrames - 1], [0, 1], {...clamp, easing: move.fast ? Easing.out(Easing.cubic) : Easing.inOut(Easing.sin)});
  const at = (r: [number, number] = [0, 0]) => r[0] + (r[1] - r[0]) * p;
  // Shake on twos, like hand-drawn animation.
  const step = Math.floor(frame / 2);
  const shake = (k: string) => (random(`${src}${k}${step}`) - 0.5) * 2 * (move.shake ?? 0);
  return (
    <Img
      src={staticFile(`stills/${src}.png`)}
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
        transformOrigin: move.origin ?? '50% 50%',
        transform: `translate(${at(move.x) + shake('x')}px, ${at(move.y) + shake('y')}px) scale(${at(move.scale)}) rotate(${at(move.rotate)}deg)`,
      }}
    />
  );
};

// Radial speed lines, redrawn every second frame.
const SpeedLines: React.FC = () => {
  const step = Math.floor(useCurrentFrame() / 2);
  return (
    <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0, mixBlendMode: 'screen'}}>
      {new Array(46).fill(0).map((_, i) => {
        const a = random(`a${i}-${step}`) * Math.PI * 2;
        const r = 760 + random(`r${i}-${step}`) * 260;
        const w = 0.004 + random(`w${i}-${step}`) * 0.009;
        const pt = (ang: number, rad: number) => `${540 + Math.cos(ang) * rad * 0.8},${960 + Math.sin(ang) * rad * 1.25}`;
        return <polygon key={i} points={`${pt(a, r)} ${pt(a - w, 1700)} ${pt(a + w, 1700)}`} fill="rgba(255,244,220,0.5)" />;
      })}
    </svg>
  );
};

// Road streaks rushing toward the camera.
const Streaks: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0, mixBlendMode: 'screen'}}>
      {new Array(16).fill(0).map((_, i) => {
        const side = i % 2 ? 1 : -1;
        const p = ((frame / 9 + random(`p${i}`)) % 1) ** 2;
        const x = 540 + side * (330 + p * 700 + random(`x${i}`) * 160);
        const y = 880 + (random(`y${i}`) - 0.25) * 1300 * p;
        const len = 60 + p * 420;
        return <line key={i} x1={x} y1={y} x2={x + side * len} y2={y + (y - 880) * 0.35 * (len / 420)} stroke="rgba(255,214,160,0.55)" strokeWidth={1.5 + p * 5} strokeLinecap="round" />;
      })}
    </svg>
  );
};

// Soft floating lights for the garden shots.
const Glow: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{mixBlendMode: 'screen'}}>
      {new Array(18).fill(0).map((_, i) => {
        const size = 8 + random(`s${i}`) * 16;
        const x = random(`x${i}`) * 1080 + Math.sin(frame / 40 + i) * 26;
        const y = 1900 * random(`y${i}`) - frame * (0.4 + random(`v${i}`) * 0.7);
        const o = 0.25 + 0.4 * (0.5 + 0.5 * Math.sin(frame / (9 + random(`t${i}`) * 9) + i * 2));
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: size, height: size, borderRadius: '50%', opacity: o, background: 'radial-gradient(circle, rgba(255,226,160,1), rgba(255,180,80,0) 70%)'}} />;
      })}
    </AbsoluteFill>
  );
};

const Steam: React.FC<{at?: [number, number][]}> = ({at = [[540, 760]]}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{mixBlendMode: 'screen', filter: 'blur(16px)'}}>
      {at.flatMap(([x, y], k) =>
        new Array(5).fill(0).map((_, i) => {
          const p = (frame / 60 + i / 5 + k * 0.13) % 1;
          return <div key={`${k}-${i}`} style={{position: 'absolute', left: x - 40 + Math.sin(p * 5 + i + k) * 34, top: y - p * 330, width: 50 + p * 80, height: 90 + p * 110, borderRadius: '50%', background: 'white', opacity: 0.2 * Math.sin(p * Math.PI)}} />;
        }),
      )}
    </AbsoluteFill>
  );
};

const Flash: React.FC = () => {
  const frame = useCurrentFrame();
  return <AbsoluteFill style={{background: 'white', opacity: interpolate(frame, [0, 5], [0.85, 0], clamp)}} />;
};

const FX: Record<string, React.ReactNode> = {
  speed: <SpeedLines />,
  streaks: <Streaks />,
  glow: <Glow />,
  steam: <Steam />,
  tableSteam: <Steam at={[[850, 860], [660, 700]]} />,
  flash: <Flash />,
};

const Effect: React.FC<{sfx: Sfx}> = ({sfx}) => {
  const n = f(sfx.dur);
  const fade = f(sfx.fade ?? 0.15);
  return (
    <Sequence from={startOf(sfx.shot) + f(sfx.at)} durationInFrames={n} layout="none">
      <Audio src={staticFile(sfx.src)} trimBefore={f(sfx.trim ?? 0)} volume={(x) => sfx.volume * interpolate(x, [0, fade, n - fade, n], [0, 1, 1, 0], clamp)} />
    </Sequence>
  );
};

const musicStart = f(reel.music.start);
// The track is spliced inside a ducked shot, so its last phrase lands on the final shot.
const musicJoin = startOf(reel.music.joinShot) + f(reel.music.joinAt);
const musicTail = f(reel.music.endAt) - (TOTAL_FRAMES - musicJoin);
const musicVolume = (frame: number) => {
  let v = reel.music.volume;
  for (const [from, to] of reel.music.duck) {
    const a = startOf(from);
    const b = startOf(to);
    v *= interpolate(frame, [a - 6, a, b, b + 14], [1, 0.12, 0.12, 1], clamp);
  }
  // No music under the logo: only the garden at night.
  const end = startOf('20');
  return v * interpolate(frame, [musicStart, musicStart + 24, end, end + LOGO_IN + 8], [0, 1, 1, 0], clamp);
};

// Logo and handle in the night sky, above the garden sign.
const LOGO_IN = 20;
const Outro: React.FC = () => {
  const frame = useCurrentFrame();
  const show = interpolate(frame, [LOGO_IN, LOGO_IN + 16], [0, 1], clamp);
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 262, opacity: show, translate: `0 ${(1 - show) * 18}px`, filter: 'drop-shadow(0 0 4px rgba(8,8,24,0.7)) drop-shadow(0 3px 16px rgba(8,8,24,0.85))'}}>
      <Img src={staticFile('logo.svg')} style={{width: 600}} />
      <div dir="ltr" style={{fontFamily: 'Montserrat, sans-serif', fontSize: 46, color: '#fff', marginTop: 24, letterSpacing: 1}}>@thehlmverse</div>
    </AbsoluteFill>
  );
};

export const Reel: React.FC = () => (
  <AbsoluteFill style={{background: 'black'}}>
    {shots.map((shot) => (
      <Sequence key={shot.id} name={shot.id} from={shot.at} durationInFrames={shot.frames}>
        <AbsoluteFill style={{overflow: 'hidden'}}>
          {shot.clip ? (
            <OffthreadVideo src={staticFile(`clips/${shot.clip}.mp4`)} trimBefore={f(shot.from ?? 0)} volume={(x) => (shot.volume ?? 1) * interpolate(x, [0, 2, shot.frames - 3, shot.frames], [0, 1, 1, 0], clamp)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          ) : (
            <Still src={shot.still!} move={shot.move!} />
          )}
          {(shot.fx ?? []).map((name) => (
            <AbsoluteFill key={name}>{FX[name]}</AbsoluteFill>
          ))}
        </AbsoluteFill>
        {(shot.lines ?? []).map((line) => (
          <Sequence key={line.ar} from={f(line.start)} durationInFrames={f(line.end - line.start)}>
            <Subtitle line={line} />
          </Sequence>
        ))}
      </Sequence>
    ))}
    <Sequence name="Logo" from={startOf('20')}>
      <Outro />
    </Sequence>
    <Sequence from={musicStart} durationInFrames={musicJoin - musicStart} layout="none">
      <Audio src={staticFile('audio/music.mp3')} trimBefore={f(reel.music.trim)} volume={(x) => musicVolume(x + musicStart)} />
    </Sequence>
    <Sequence from={musicJoin} layout="none">
      <Audio src={staticFile('audio/music.mp3')} trimBefore={musicTail} volume={(x) => musicVolume(x + musicJoin)} />
    </Sequence>
    {(reel.sfx as Sfx[]).map((s, i) => (
      <Effect key={i} sfx={s} />
    ))}
  </AbsoluteFill>
);
