import {loadFont} from './font';
import {AbsoluteFill, Audio, Easing, Img, interpolate, OffthreadVideo, random, Sequence, staticFile, useCurrentFrame} from 'remotion';
import reel from './reel.json';

loadFont();

export const FPS = 30;
const f = (seconds: number) => Math.round(seconds * FPS);

type Line = {ar: string; en: string; start: number; end: number; top?: boolean; low?: boolean; drop?: boolean};
type Shot = {id: string; clip: string; audio?: string; from: number; dur: number; volume?: number; fx?: string[]; lines?: Line[]};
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
    // Bottom 380px and top 220px stay clear of Instagram's own buttons and caption.
    <AbsoluteFill style={{justifyContent: line.top ? 'flex-start' : 'flex-end', alignItems: 'center', padding: line.top ? '215px 30px 0' : `0 30px ${line.drop ? 130 : line.low ? 275 : 380}px`}}>
      <div
        style={{
          opacity: line.start > 1 ? 1 : interpolate(frame, [0, 3], [0, 1], clamp),
          color: '#fff',
          textAlign: 'center',
          textWrap: 'balance',
          padding: '26px 60px',
          background: 'radial-gradient(closest-side, rgba(8,6,18,0.72), rgba(8,6,18,0.55) 65%, rgba(8,6,18,0))',
          textShadow: '0 0 3px rgba(8,4,14,1), 0 0 6px rgba(8,4,14,1), 0 2px 10px rgba(8,4,14,1), 0 0 26px rgba(8,4,14,0.9)',
        }}
      >
        <div style={{fontFamily: 'Amiri, serif', fontSize: 70, lineHeight: 1.38, direction: 'rtl'}}>{line.ar}</div>
        <div style={{fontFamily: 'Montserrat, sans-serif', fontSize: 37, fontWeight: 500, lineHeight: 1.3, direction: 'ltr'}}>{line.en}</div>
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
  // The goat shot whips in from the right.
  const whip = fx.includes('whip') ? interpolate(frame, [0, 6], [100, 0], {...clamp, easing: Easing.out(Easing.back(1.1))}) : 0;
  const volume = (x: number) => 0.8 * (shot.volume ?? 1) * edge(shot.frames)(x);
  const src = staticFile(`clips/clip-${shot.clip}.mp4`);
  return (
    <>
      <OffthreadVideo
        src={src}
        trimBefore={f(shot.from)}
        muted={Boolean(shot.audio)}
        volume={volume}
        style={{width: '100%', height: '100%', objectFit: 'cover', transform: `translate(calc(${Math.max(0, whip)}% + ${move('x')}px), ${move('y')}px) scale(${1 + power / 420})`}}
      />
      {shot.audio ? <Audio src={staticFile(`audio/${shot.audio}.wav`)} trimBefore={f(shot.from)} volume={volume} /> : null}
    </>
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

const vo = reel.voiceOver;

export const Reel: React.FC = () => (
  <AbsoluteFill style={{background: 'black'}}>
    {shots.map((shot, i) => {
      const whip = shot.fx?.includes('whip');
      const prev = shots[i - 1];
      return (
        <Sequence key={shot.id} name={shot.id} from={shot.at} durationInFrames={shot.frames}>
          {whip ? (
            <Sequence durationInFrames={7}>
              <OffthreadVideo src={staticFile(`clips/clip-${prev.clip}.mp4`)} trimBefore={f(prev.from + prev.dur) - 8} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
            </Sequence>
          ) : null}
          <AbsoluteFill style={{overflow: 'hidden'}}>
            <Clip shot={shot} />
          </AbsoluteFill>
        </Sequence>
      );
    })}
    {/* The wife keeps talking over the embroidery close-up. */}
    <Sequence from={startOf(vo.fromShot)} durationInFrames={f(vo.dur)} layout="none">
      <Audio src={staticFile(`clips/clip-${vo.clip}.mp4`)} trimBefore={f(vo.from)} volume={0.8} />
    </Sequence>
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
