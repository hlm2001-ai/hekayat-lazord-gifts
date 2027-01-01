import {loadFont} from './font';
import {AbsoluteFill, Audio, Img, Easing, interpolate, OffthreadVideo, random, Sequence, staticFile, useCurrentFrame} from 'remotion';
import reel from './reel.json';

loadFont();

export const FPS = 24;
const f = (seconds: number) => Math.round(seconds * FPS);

type Line = {ar: string; en: string; start: number; end: number};
type Shot = {id: string; clip: string; from: number; dur: number; volume?: number; silent?: boolean; fx?: string[]; zoom?: number[]; origin?: string; image?: string; card?: string; lines?: Line[]};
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
// Present-day Nizwa, the 1980 market, and the present again.
const AMBIENCE: [string, number, number, number][] = [
  ['audio/amb.mp3', 0, startOf('15'), 1],
  ['audio/amb80.mp3', startOf('15'), startOf('23a'), 0.8],
  ['audio/amb.mp3', startOf('23a'), TOTAL_FRAMES, 1],
];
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
          // Outline and soft shadow only: no dark box behind the words.
          WebkitTextStroke: '7px rgba(24,10,22,0.92)',
          paintOrder: 'stroke fill',
          textShadow: '0 3px 10px rgba(8,4,14,0.75)',
        }}
      >
        <div style={{fontFamily: 'Amiri, serif', fontSize: 70, lineHeight: 1.38, direction: 'rtl'}}>{line.ar}</div>
        <div style={{fontFamily: 'Montserrat, sans-serif', fontSize: 43, fontWeight: 600, lineHeight: 1.3, direction: 'ltr'}}>{line.en}</div>
      </div>
    </AbsoluteFill>
  );
};

const edge = (frames: number) => (x: number) => interpolate(x, [0, 2, frames - 2, frames], [0, 1, 1, 0], clamp);

// Lower in the opening, clear of the flag and the fort.
// Title over the opening view and over the 1980 landing: where and when.
const Card: React.FC<{year: string; until: number}> = ({year, until}) => {
  const frame = useCurrentFrame();
  const show = (at: number) => interpolate(frame, [at, at + 12], [0, 1], clamp);
  const line = (at: number) => ({opacity: show(at), translate: `0 ${(1 - show(at)) * 20}px`});
  return (
    <AbsoluteFill style={{opacity: interpolate(frame, [until - 9, until - 1], [1, 0], clamp), alignItems: 'center', paddingTop: year === '2027' ? 850 : 330, color: '#fff', textAlign: 'center', textShadow: '0 2px 6px rgba(20,8,20,0.75), 0 4px 34px rgba(20,8,20,0.85)'}}>
      <div style={{...line(6), fontFamily: 'Montserrat, sans-serif', fontSize: 58, letterSpacing: 12}}>NIZWA, OMAN</div>
      <div style={{...line(12), fontFamily: 'Montserrat, sans-serif', fontSize: 230, lineHeight: 1.08, letterSpacing: 6}}>{year}</div>
      <div style={{...line(18), fontFamily: 'Amiri, serif', fontSize: 92, lineHeight: 1.4, direction: 'rtl'}}>نزوى، عُمان</div>
    </AbsoluteFill>
  );
};

const Clip: React.FC<{shot: Shot & {frames: number}}> = ({shot}) => {
  const frame = useCurrentFrame();
  const fx = shot.fx ?? [];
  // Shake strength in pixels: a short jolt or a fading rumble.
  const power = fx.includes('hit') ? interpolate(frame, [0, 10], [20, 0], clamp) : fx.includes('build') ? interpolate(frame, [0, shot.frames], [0, 9], clamp) : 0;
  const move = (k: string) => (random(`${k}${frame}`) - 0.5) * 2 * power;
  const [a, b] = shot.zoom ?? [1, 1];
  const zoom = fx.includes('pullout')
    ? interpolate(frame, [0, 24, 42], [2.7, 2.9, 1.04], {...clamp, easing: Easing.inOut(Easing.cubic)})
    : interpolate(frame, [0, shot.frames], [a, b], {...clamp, easing: Easing.inOut(Easing.quad)}) * (1 + power / 420);
  const style = {width: '100%', height: '100%', objectFit: 'cover', transformOrigin: shot.origin ?? 'center', transform: `translate(${move('x')}px, ${move('y')}px) scale(${zoom})`} as const;
  return (
    <AbsoluteFill>
      {shot.image ? (
        <Img src={staticFile(shot.image)} style={style} />
      ) : (
        <OffthreadVideo
          src={staticFile(`clips/clip-${shot.clip}.mp4`)}
          trimBefore={f(shot.from)}
          muted={Boolean(shot.silent)}
          volume={(x) => (shot.volume ?? 1) * edge(shot.frames)(x)}
          style={style}
        />
      )}
      {shot.card ? <Card year={shot.card} until={shot.card === '1980' ? shot.frames : 9999} /> : null}
      {fx.includes('dawn') ? <AbsoluteFill style={{background: '#fff7df', opacity: interpolate(frame, [0, 16], [1, 0], clamp)}} /> : null}
      {fx.includes('dark') ? <AbsoluteFill style={{background: '#14081e', opacity: interpolate(frame, [shot.frames - 12, shot.frames - 1], [0, 1], clamp)}} /> : null}
      {fx.includes('glow') ? <AbsoluteFill style={{background: '#fff7df', opacity: interpolate(frame, [shot.frames - 14, shot.frames - 1], [0, 1], clamp)}} /> : null}
    </AbsoluteFill>
  );
};

const Effect: React.FC<{sfx: Sfx}> = ({sfx}) => {
  const n = f(sfx.dur);
  const fade = Math.max(1, f(sfx.fade ?? 0.15));
  return (
    <Sequence from={startOf(sfx.shot) + f(sfx.at)} durationInFrames={n} layout="none">
      <Audio src={staticFile(sfx.src)} trimBefore={f(sfx.trim ?? 0)} volume={(x) => sfx.volume * interpolate(x, [0, fade, n - 6, n], [0, 1, 1, 0], clamp)} />
    </Sequence>
  );
};

// Closing logo and handle over the Nizwa view, with no music.
const Outro: React.FC = () => {
  const frame = useCurrentFrame();
  const show = interpolate(frame, [2, 12], [0, 1], clamp);
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <OffthreadVideo muted src={staticFile('clips/clip-v01.mp4')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      <AbsoluteFill style={{background: 'linear-gradient(rgba(20,8,30,0.05) 30%, rgba(20,8,30,0.68) 44%, rgba(20,8,30,0.68) 80%, rgba(20,8,30,0.35))', opacity: show}} />
      <AbsoluteFill style={{background: '#14081e', opacity: interpolate(frame, [0, 14], [1, 0], clamp)}} />
      <AbsoluteFill style={{alignItems: 'center', paddingTop: 760, opacity: show, translate: `0 ${(1 - show) * 18}px`, filter: 'drop-shadow(0 3px 18px rgba(4,6,20,0.8))'}}>
        <Img src={staticFile('logo.svg')} style={{width: 520}} />
        <div dir="ltr" style={{fontFamily: 'Montserrat, sans-serif', fontSize: 44, color: '#fff', marginTop: 20, letterSpacing: 1}}>@thehlmverse</div>
      </AbsoluteFill>
      {/* Partner logos, untouched and equal in size, under the fixed logo and handle. */}
      <div dir="ltr" style={{position: 'absolute', top: 1235, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 70, opacity: show, translate: `0 ${(1 - show) * 18}px`, filter: 'drop-shadow(0 3px 14px rgba(4,6,20,0.6))'}}>
        <Img src={staticFile('partners/abaya.png')} style={{width: 210}} />
        <Img src={staticFile('partners/tatoon.png')} style={{width: 210}} />
      </div>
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
    {AMBIENCE.map(([src, from, to, volume]) => (
      <Sequence key={from} from={from} durationInFrames={to - from} layout="none">
        <Audio loop src={staticFile(src)} volume={(x) => volume * interpolate(x, [0, 12, to - from - 12, to - from], [0, 1, 1, 0], clamp)} />
      </Sequence>
    ))}
  </AbsoluteFill>
);
