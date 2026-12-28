import {getStaticFiles} from '@remotion/studio';
import {loadFont} from './font';
import {AbsoluteFill, Audio, Img, interpolate, random, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import reel from './reel.json';

loadFont();

export const FPS = 30;
const f = (seconds: number) => Math.round(seconds * FPS);
const OUTRO = 105;

type Line = {who: string; ja: string; ar: string; en: string; start: number; end: number};
type Clip = {id: string; title: string; dur: number; trimStart: number; lines: Line[]};

let cursor = 0;
const clips = (reel.clips as Clip[]).map((clip) => {
  const from = cursor;
  cursor += f(clip.dur);
  return {...clip, from, frames: f(clip.dur)};
});
export const TOTAL_FRAMES = cursor + OUTRO;

const exists = (name: string) => getStaticFiles().some((file) => file.name === name);
const startOf = (id: string) => clips.find((c) => c.id === id)!.from;

// Mosquito lines: white with a red glow, readable on dark and red scenes.
const MOSQUITO_GLOW = '0 0 3px rgba(20,4,10,1), 0 2px 8px rgba(20,4,10,0.95), 0 0 18px rgba(255,30,20,0.95), 0 0 36px rgba(200,0,0,0.9)';

const text: React.CSSProperties = {
  fontFamily: 'Amiri, serif',
  fontWeight: 400,
  direction: 'rtl',
  textAlign: 'center',
  textWrap: 'balance',
  textShadow: '0 0 4px rgba(20,4,10,1), 0 2px 8px rgba(20,4,10,0.95), 0 0 24px rgba(20,4,10,0.85)',
};

const Subtitle: React.FC<{line: Line}> = ({line}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 4], [0, 1], {extrapolateRight: 'clamp'});
  return (
    // Bottom 420px stays clear of Instagram's own buttons and caption.
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', padding: '0 90px 420px'}}>
      <div style={{...text, color: '#FFFFFF', opacity, ...(line.who === 'mosquito' ? {textShadow: MOSQUITO_GLOW} : {})}}>
        <div style={{fontSize: 84, lineHeight: 1.4}}>{line.ar}</div>
        <div style={{fontFamily: 'Montserrat, sans-serif', fontSize: 44, lineHeight: 1.3, direction: 'ltr'}}>{line.en}</div>
      </div>
    </AbsoluteFill>
  );
};

const MissingClip: React.FC<{clip: Clip}> = ({clip}) => (
  <AbsoluteFill style={{background: '#4a0f26', alignItems: 'center', justifyContent: 'center'}}>
    <div style={{...text, fontSize: 60, color: '#d9a9b9'}}>
      {clip.title}
      <div style={{fontSize: 40, direction: 'ltr'}}>public/clips/clip-{clip.id}.mp4</div>
    </div>
  </AbsoluteFill>
);

// Quiet bed; cut from the shoe strike to her line, and again when the door slams.
const musicVolume = (frame: number) => {
  const strike = startOf('5') + f(1.15);
  const silent = (frame >= strike && frame < startOf('6a')) || frame >= startOf('6b') + f(2.2);
  return silent ? 0 : 0.14;
};

// Instagram handle under the logo; empty shows the logo alone.
const HANDLE = '';

const Bug: React.FC<{i: number}> = ({i}) => {
  const frame = useCurrentFrame();
  const r = (k: string) => random(`${k}${i}`);
  // Circle in from the left and gather in front of the closed door.
  const start = r('t') * 45;
  const p = interpolate(frame, [start, start + 45 + r('d') * 30], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const ease = 1 - (1 - p) ** 2;
  const x = interpolate(ease, [0, 1], [-120 - r('x') * 200, i % 3 ? 850 + r('u') * 170 : 560 + r('u') * 440]) + Math.sin(frame / (5 + r('a') * 5) + i) * 26;
  const y = interpolate(ease, [0, 1], [300 + r('y') * 900, i % 3 ? 170 + r('v') * 820 : 1060 + r('v') * 300]) + Math.cos(frame / (4 + r('b') * 5) + i * 2) * 30;
  const size = 34 + r('s') * 46;
  const wing = 0.45 + 0.55 * Math.abs(Math.sin(frame * 1.9 + i));
  return (
    <svg viewBox="-50 -50 100 100" style={{position: 'absolute', left: x, top: y, width: size, height: size, overflow: 'visible', transform: `rotate(${Math.sin(frame / 7 + i) * 14}deg)`}}>
      <g fill="rgba(215,200,215,0.5)">
        <ellipse cx={-16} cy={-20} rx={26} ry={8 * wing} transform="rotate(28 -16 -20)" />
        <ellipse cx={8} cy={-24} rx={26} ry={8 * wing} transform="rotate(-50 8 -24)" />
      </g>
      <g stroke="#170a10" strokeWidth={2} fill="none">
        <path d="M-8 4 L-20 20 L-26 42 M0 5 L-4 24 L-10 44 M8 4 L14 22 L12 42 M26 0 L44 14" />
      </g>
      <ellipse cx={-16} cy={6} rx={24} ry={8} fill="#2a0d16" transform="rotate(-18 -16 6)" />
      <circle cx={8} cy={-3} r={10} fill="#1c0c13" />
      <circle cx={21} cy={-3} r={8} fill="#1c0c13" />
      <circle cx={23} cy={-5} r={4.5} fill="#ff2a1f" style={{filter: 'drop-shadow(0 0 5px #ff2a1f)'}} />
    </svg>
  );
};

const Outro: React.FC = () => {
  const frame = useCurrentFrame();
  const show = interpolate(frame, [18, 38], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill>
      <Img src={staticFile('outro.png')} style={{width: '100%', height: '100%', scale: String(1 + frame * 0.0003)}} />
      {new Array(26).fill(0).map((_, i) => (
        <Bug key={i} i={i} />
      ))}
      <AbsoluteFill style={{alignItems: 'center', paddingTop: 640, opacity: show, translate: `0 ${(1 - show) * 18}px`, filter: 'drop-shadow(0 3px 14px rgba(20,4,10,0.75))'}}>
        <Img src={staticFile('logo.svg')} style={{width: 640}} />
        {HANDLE ? (
          <div dir="ltr" style={{fontFamily: 'Montserrat, sans-serif', fontSize: 46, color: '#fff', marginTop: 26, letterSpacing: 1}}>{HANDLE}</div>
        ) : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// Music returns softly with the logo, then fades out.
const outroVolume = (frame: number) => interpolate(frame, [15, 40, OUTRO - 25, OUTRO], [0, 0.16, 0.16, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

export const Reel: React.FC = () => (
  <AbsoluteFill style={{background: 'black'}}>
    {clips.map((clip) => {
      const file = `clips/clip-${clip.id}.mp4`;
      return (
        <Sequence key={clip.id} name={`${clip.id} ${clip.title}`} from={clip.from} durationInFrames={clip.frames}>
          {exists(file) ? (
            <OffthreadVideo
              src={staticFile(file)}
              trimBefore={f(clip.trimStart)}
              style={{width: '100%', height: '100%', objectFit: 'cover'}}
            />
          ) : (
            <MissingClip clip={clip} />
          )}
          {clip.lines.map((line) => (
            <Sequence key={line.ja} from={f(line.start)} durationInFrames={f(line.end - line.start)}>
              <Subtitle line={line} />
            </Sequence>
          ))}
        </Sequence>
      );
    })}
    {exists('audio/music.mp3') ? <Audio src={staticFile('audio/music.mp3')} volume={musicVolume} loop /> : null}
    <Sequence name="Logo" from={TOTAL_FRAMES - OUTRO}>
      <Outro />
      <Audio src={staticFile('audio/music.mp3')} volume={outroVolume} />
    </Sequence>
  </AbsoluteFill>
);
