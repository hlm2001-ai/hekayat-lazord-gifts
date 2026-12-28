import {getStaticFiles} from '@remotion/studio';
import {loadFont} from './font';
import {AbsoluteFill, Audio, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import reel from './reel.json';

loadFont();

export const FPS = 30;
const f = (seconds: number) => Math.round(seconds * FPS);
const END_BLACK = 8;

type Line = {who: string; ja: string; ar: string; en: string; start: number; end: number};
type Clip = {id: string; title: string; dur: number; trimStart: number; lines: Line[]};

let cursor = 0;
const clips = (reel.clips as Clip[]).map((clip) => {
  const from = cursor;
  cursor += f(clip.dur);
  return {...clip, from, frames: f(clip.dur)};
});
export const TOTAL_FRAMES = cursor + END_BLACK;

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
  </AbsoluteFill>
);
