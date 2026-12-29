import {loadFont} from './font';
import {AbsoluteFill, Audio, Img, interpolate, random, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import reel from './reel.json';

loadFont();

export const FPS = 24;
const f = (seconds: number) => Math.round(seconds * FPS);

type Line = {ar: string; en: string; start: number; end: number};
type Shot = {id: string; clip: string; audio?: string; from: number; dur: number; volume?: number; zoom?: [number, number]; origin?: string; fx?: string[]; lines?: Line[]};
type Sfx = {src: string; shot: string; at: number; dur: number; trim?: number; volume: number; fade?: number};
type Music = {src: string; fromShot: string; at: number; toShot: string; toAt: number; trim: number; volume: number; fadeOut: number; duck: [string, string, number][]};

let cursor = 0;
const shots = (reel.shots as unknown as Shot[]).map((shot) => {
  const at = cursor;
  cursor += f(shot.dur);
  return {...shot, at, frames: f(shot.dur)};
});
const FILM_FRAMES = cursor;
const OUTRO_FRAMES = f(reel.outro);
export const TOTAL_FRAMES = FILM_FRAMES + OUTRO_FRAMES;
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
          // Soft shade so white text stays readable over white clothes.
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

const Clip: React.FC<{shot: Shot & {frames: number}}> = ({shot}) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, shot.frames], shot.zoom ?? [1, 1], clamp);
  const volume = (x: number) => (shot.volume ?? 1) * interpolate(x, [0, 2, shot.frames - 2, shot.frames], [0, 1, 1, 0], clamp);
  return (
    <>
      <OffthreadVideo src={staticFile(`clips/clip-${shot.clip}.mp4`)} trimBefore={f(shot.from)} muted={Boolean(shot.audio)} volume={volume} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${scale})`, transformOrigin: shot.origin}} />
      {/* The goat's deeper voice replaces the clip's own sound. */}
      {shot.audio ? <Audio src={staticFile(`audio/${shot.audio}.wav`)} trimBefore={f(shot.from)} volume={volume} /> : null}
    </>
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

const Flash: React.FC = () => {
  const frame = useCurrentFrame();
  return <AbsoluteFill style={{background: 'white', opacity: interpolate(frame, [0, 5], [0.85, 0], clamp)}} />;
};

const FX: Record<string, React.ReactNode> = {speed: <SpeedLines />, flash: <Flash />};

const Effect: React.FC<{sfx: Sfx}> = ({sfx}) => {
  const n = f(sfx.dur);
  const fade = f(sfx.fade ?? 0.15);
  return (
    <Sequence from={startOf(sfx.shot) + f(sfx.at)} durationInFrames={n} layout="none">
      <Audio src={staticFile(sfx.src)} trimBefore={f(sfx.trim ?? 0)} volume={(x) => sfx.volume * interpolate(x, [0, fade, n - fade, n], [0, 1, 1, 0], clamp)} />
    </Sequence>
  );
};

const MusicTrack: React.FC<{track: Music}> = ({track}) => {
  const from = startOf(track.fromShot) + f(track.at);
  const n = startOf(track.toShot) + f(track.toAt) - from;
  const volume = (x: number) => {
    let v = track.volume;
    for (const [a, b, level] of track.duck) {
      const p = startOf(a) - from;
      const q = startOf(b) - from;
      v *= interpolate(x, [p - 5, p, q, q + 8], [1, level, level, 1], clamp);
    }
    return v * interpolate(x, [n - Math.max(1, f(track.fadeOut)), n], [1, 0], clamp);
  };
  return (
    <Sequence from={from} durationInFrames={n} layout="none">
      <Audio src={staticFile(track.src)} trimBefore={f(track.trim)} volume={volume} />
    </Sequence>
  );
};

// Closing logo and handle, with no music.
const Outro: React.FC = () => {
  const show = interpolate(useCurrentFrame(), [5, 17], [0, 1], clamp);
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', background: 'radial-gradient(circle at 50% 45%, #3a1a0c, #120704 75%)'}}>
      <div style={{opacity: show, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <Img src={staticFile('logo.svg')} style={{width: 640}} />
        <div dir="ltr" style={{fontFamily: 'Montserrat, sans-serif', fontSize: 48, color: '#fff', marginTop: 30, letterSpacing: 1}}>@thehlmverse</div>
      </div>
    </AbsoluteFill>
  );
};

export const Reel: React.FC = () => (
  <AbsoluteFill style={{background: 'black'}}>
    {shots.map((shot) => (
      <Sequence key={shot.id} name={shot.id} from={shot.at} durationInFrames={shot.frames}>
        <AbsoluteFill style={{overflow: 'hidden'}}>
          <Clip shot={shot} />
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
    <Sequence name="Logo" from={FILM_FRAMES}>
      <Outro />
    </Sequence>
    {(reel.music as unknown as Music[]).map((track) => (
      <MusicTrack key={track.src} track={track} />
    ))}
    {(reel.sfx as Sfx[]).map((s, i) => (
      <Effect key={i} sfx={s} />
    ))}
  </AbsoluteFill>
);
