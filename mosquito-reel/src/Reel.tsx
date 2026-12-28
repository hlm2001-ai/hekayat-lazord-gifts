import {getStaticFiles} from '@remotion/studio';
import {loadFont} from './font';
import {AbsoluteFill, Audio, interpolate, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame} from 'remotion';
import reel from './reel.json';

loadFont();

export const FPS = 30;
const f = (seconds: number) => Math.round(seconds * FPS);
const END_BLACK = 8;

type Line = {who: string; ja: string; ar: string; start: number; end: number};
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

const COLORS: Record<string, string> = {wife: '#FFD9E6', husband: '#FFFFFF', mosquito: '#FF6B5E'};

const text: React.CSSProperties = {
  fontFamily: '"Baloo Bhaijaan 2", sans-serif',
  fontWeight: 700,
  direction: 'rtl',
  textAlign: 'center',
  WebkitTextStroke: '14px #1c0610',
  paintOrder: 'stroke fill',
};

const Subtitle: React.FC<{line: Line}> = ({line}) => {
  const frame = useCurrentFrame();
  const pop = spring({frame, fps: FPS, config: {damping: 14, stiffness: 220}});
  return (
    // Bottom 420px stays clear of Instagram's own buttons and caption.
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', padding: '0 90px 420px'}}>
      <div style={{...text, fontSize: 82, lineHeight: 1.3, color: COLORS[line.who], scale: String(0.8 + 0.2 * pop)}}>
        {line.ar}
      </div>
    </AbsoluteFill>
  );
};

const Title: React.FC = () => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 6, f(2.4), f(2.8)], [0, 1, 1, 0], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{alignItems: 'center', padding: '250px 90px 0', opacity}}>
      <div style={{...text, fontSize: 88, lineHeight: 1.25, color: '#F6C453'}}>{reel.title}</div>
    </AbsoluteFill>
  );
};

const MissingClip: React.FC<{clip: Clip}> = ({clip}) => (
  <AbsoluteFill style={{background: '#4a0f26', alignItems: 'center', justifyContent: 'center'}}>
    <div style={{...text, WebkitTextStroke: undefined, fontSize: 60, color: '#d9a9b9'}}>
      {clip.title}
      <div style={{fontSize: 40, direction: 'ltr'}}>public/clips/clip-{clip.id}.mp4</div>
    </div>
  </AbsoluteFill>
);

// Quiet bed; cut from the shoe strike to her line, and again when the door slams.
const musicVolume = (frame: number) => {
  const strike = startOf('5') + f(1.5);
  const silent = (frame >= strike && frame < startOf('6a')) || frame >= startOf('6b') + f(2);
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
    <Sequence durationInFrames={f(2.8)}>
      <Title />
    </Sequence>
    {exists('audio/music.mp3') ? <Audio src={staticFile('audio/music.mp3')} volume={musicVolume} loop /> : null}
  </AbsoluteFill>
);
