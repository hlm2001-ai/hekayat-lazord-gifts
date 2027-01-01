// Two-part release: cliffhanger for part 1, opening for part 2, and both covers.
import {AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, random, Sequence, staticFile, useCurrentFrame} from 'remotion';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const GOLD = 'linear-gradient(100deg,#f7e2a6,#fff6dc 45%,#e8bd62)';
const ar = {fontFamily: 'Amiri, serif', direction: 'rtl', color: '#fff'} as const;
const en = {fontFamily: 'Montserrat, sans-serif', direction: 'ltr', color: '#fff'} as const;
const foil = {background: GOLD, WebkitBackgroundClip: 'text', color: 'transparent'} as const;

// Gold and purple sparks circling slowly, like the portal closing.
const Sparks: React.FC<{t: number; count?: number; power?: number}> = ({t, count = 110, power = 1}) => (
  <AbsoluteFill style={{opacity: power}}>
    {Array.from({length: count}, (_, i) => {
      const r = (k: string) => random(`${k}${i}`);
      const age = (r('age') + t * (0.05 + r('v') * 0.06)) % 1;
      const radius = 180 + 900 * Math.pow(r('r'), 0.7) * (1 - age * 0.55);
      const angle = r('a') * Math.PI * 2 + t * (0.28 + 120 / radius) + age * 1.4;
      const size = 3 + r('s') * 6;
      const colour = r('c') < 0.58 ? '246,205,118' : '172,108,255';
      const life = Math.sin(age * Math.PI) * (0.35 + 0.65 * Math.abs(Math.sin(t * (1 + r('f') * 2) + r('p') * 6)));
      return (
        <div key={i} style={{position: 'absolute', left: 540 + Math.cos(angle) * radius * 0.78, top: 880 + Math.sin(angle) * radius, width: size, height: size, borderRadius: '50%', opacity: life, background: `rgb(${colour})`, boxShadow: `0 0 ${size * 2.2}px ${size * 0.8}px rgba(${colour},0.5)`}} />
      );
    })}
  </AbsoluteFill>
);

// 30 fps, starts on the exact frame after the last scream. Same lettering as the "NIZWA, OMAN 2027" card.
export const END_FRAMES = 210;
const SHADOW = '0 2px 6px rgba(20,8,20,0.75), 0 4px 34px rgba(20,8,20,0.85)';
export const Cliffhanger: React.FC = () => {
  const frame = useCurrentFrame();
  const show = (a: number) => interpolate(frame, [a, a + 15], [0, 1], clamp);
  const line = (a: number) => ({opacity: show(a), translate: `0 ${(1 - show(a)) * 20}px`});
  const block = (b: number) => ({position: 'absolute', left: 50, right: 50, textAlign: 'center', color: '#fff', textShadow: SHADOW, opacity: interpolate(frame, [b - 9, b], [1, 0], clamp)}) as const;
  return (
    <AbsoluteFill style={{background: '#06121c', overflow: 'hidden'}}>
      <AbsoluteFill style={{opacity: interpolate(frame, [7, 30, 196, 209], [0, 0.74, 0.74, 0], clamp)}}>
        <OffthreadVideo muted src={staticFile('clips/portal-plate.mp4')} style={{width: '100%', height: '100%'}} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 85% 42% at 50% 48%, rgba(6,22,34,0.4), transparent)', opacity: show(14)}} />
      <div style={{...block(80), top: 640}}>
        <div style={{...line(18), fontFamily: 'Amiri, serif', direction: 'rtl', fontSize: 230, lineHeight: 1.5}}>يتبع…</div>
        <div style={{...line(25), fontFamily: 'Montserrat, sans-serif', fontSize: 58, letterSpacing: 9, marginTop: 44}}>TO BE CONTINUED…</div>
      </div>
      <div style={{...block(208), top: 560}}>
        <div style={{...line(82), fontFamily: 'Amiri, serif', direction: 'rtl', fontSize: 138, lineHeight: 1.5}}>وين تتوقعوا وصلوا؟</div>
        <div style={{...line(89), fontFamily: 'Montserrat, sans-serif', fontSize: 46}}>Where do you think they ended up?</div>
        <div style={{...line(122), fontFamily: 'Amiri, serif', direction: 'rtl', fontSize: 84, lineHeight: 1.5, marginTop: 90}}>تابعونا عشان تعرفوا<br />وش بيصير في الجزء الثاني!</div>
        <div style={{...line(129), fontFamily: 'Montserrat, sans-serif', fontSize: 46, letterSpacing: 4, marginTop: 16}}>Follow for Part 02!</div>
      </div>
      {/* The flash itself, then dark. */}
      <AbsoluteFill style={{background: '#fffaf0', opacity: interpolate(frame, [0, 2, 9], [1, 1, 0], clamp)}} />
    </AbsoluteFill>
  );
};

// 24 fps. [clip, first frame, frames]
const RECAP: [string, number, number][] = [['v13t', 2, 15], ['v12ct', 22, 13], ['v13bt', 40, 17], ['v14bt', 30, 27]];
const HOLD = 5;
const LAND = 72 + HOLD;
const WIDE = LAND + 36 + 52;
export const OPEN_FRAMES = WIDE + 92;
const Cut: React.FC<{clip: string; from: number}> = ({clip, from}) => (
  <OffthreadVideo muted src={staticFile(`clips/clip-${clip}.mp4`)} trimBefore={from} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
);
const Year: React.FC = () => {
  const frame = useCurrentFrame();
  const show = (a: number, n = 14) => interpolate(frame, [a, a + n], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const y = show(24, 20);
  return (
    <AbsoluteFill style={{opacity: interpolate(frame, [83, 91], [1, 0], clamp)}}>
      <AbsoluteFill style={{background: 'linear-gradient(rgba(22,10,34,0.5), rgba(22,10,34,0.34) 36%, transparent 56%)', opacity: show(6)}} />
      <AbsoluteFill style={{alignItems: 'center', paddingTop: 215, textAlign: 'center', filter: 'drop-shadow(0 3px 12px rgba(20,8,20,0.75))'}}>
        <div style={{...ar, fontSize: 84, lineHeight: 1.5, opacity: show(8)}}>نزوى، سلطنة عُمان</div>
        <div style={{...ar, ...foil, fontWeight: 700, fontSize: 300, lineHeight: 1.12, opacity: y, filter: `blur(${(1 - y) * 16}px)`, letterSpacing: 0}}>١٩٨٠</div>
        <div style={{...en, fontSize: 44, letterSpacing: 11, marginTop: 22, opacity: show(40)}}>NIZWA, OMAN</div>
        <div style={{...en, fontSize: 62, letterSpacing: 14, marginTop: 8, opacity: show(40)}}>1980</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
export const Opening: React.FC = () => {
  const frame = useCurrentFrame();
  let at = 0;
  const starts: number[] = [];
  const cuts = RECAP.map(([clip, from, n]) => {
    const s = at;
    starts.push(s);
    at += n;
    return (
      <Sequence key={clip} from={s} durationInFrames={n}>
        <Cut clip={clip} from={from} />
      </Sequence>
    );
  });
  const last = starts.filter((s) => s <= frame).pop()!;
  const spark = frame < 72 && last > 0 ? interpolate(frame - last, [0, 4], [0.7, 0], clamp) : 0;
  const white = interpolate(frame, [64, 71, LAND, LAND + 9], [0, 1, 1, 0], clamp);
  const label = interpolate(frame, [3, 11, 56, 64], [0, 1, 1, 0], clamp);
  return (
    <AbsoluteFill style={{background: '#fffaf0', overflow: 'hidden'}}>
      {cuts}
      <Sequence from={LAND} durationInFrames={36}><Cut clip="v15bf" from={0} /></Sequence>
      <Sequence from={LAND + 36} durationInFrames={52}><Cut clip="v15cf" from={0} /></Sequence>
      <Sequence from={WIDE} durationInFrames={92}>
        <Cut clip="v15" from={0} />
        <Year />
      </Sequence>
      {/* Recap look: darker edges and a small caption, gone with the scream. */}
      <AbsoluteFill style={{opacity: frame < 72 ? 1 : 0, background: 'radial-gradient(ellipse at 50% 46%, transparent 52%, rgba(14,5,24,0.62))'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 1440, textAlign: 'center', opacity: label, filter: 'drop-shadow(0 2px 8px rgba(8,4,14,0.95)) drop-shadow(0 0 22px rgba(8,4,14,0.8))'}}>
        <div style={{...ar, fontSize: 82, lineHeight: 1.4}}>في الجزء السابق…</div>
        <div style={{...en, fontSize: 40, letterSpacing: 5}}>Previously…</div>
      </div>
      <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 60%, #fff3c9, #8ff0df)', opacity: spark}} />
      <AbsoluteFill style={{background: '#fffaf0', opacity: white}} />
    </AbsoluteFill>
  );
};

export const Cover: React.FC<{part: 1 | 2}> = ({part}) => (
  <AbsoluteFill style={{background: '#14081e', overflow: 'hidden'}}>
    <Img src={staticFile(`cover-${part}.png`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    <AbsoluteFill style={{background: 'linear-gradient(rgba(20,8,30,0.25), transparent 24%, transparent 46%, rgba(20,8,30,0.72) 60%, rgba(20,8,30,0.72) 82%, rgba(20,8,30,0.2) 96%)'}} />
    <Sparks t={4.2} count={70} power={0.8} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 1540, textAlign: 'center', filter: 'drop-shadow(0 2px 10px rgba(8,4,14,0.8))'}}>
      <Img src={staticFile('logo.svg')} style={{width: 250}} />
      <div style={{...en, fontSize: 27, marginTop: 6, letterSpacing: 1}}>@thehlmverse</div>
    </div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 1060, textAlign: 'center', filter: 'drop-shadow(0 4px 14px rgba(8,4,14,0.85))'}}>
      <div style={{...ar, ...foil, fontWeight: 700, fontSize: 182, lineHeight: 1.4, whiteSpace: 'nowrap'}}>نزوى بين زمنين</div>
      <div style={{width: 190, height: 3, margin: '14px auto 20px', background: 'rgba(246,205,118,0.85)'}} />
      <div style={{display: 'flex', direction: 'rtl', justifyContent: 'center', alignItems: 'center', gap: 30}}>
        <span style={{...ar, fontSize: 82, lineHeight: 1.3}}>{part === 1 ? 'الجزء الأول' : 'الجزء الثاني'}</span>
        <span style={{width: 3, height: 62, background: 'rgba(246,205,118,0.85)'}} />
        <span style={{...en, fontSize: 56, letterSpacing: 4}}>{`PART 0${part}`}</span>
      </div>
    </div>
  </AbsoluteFill>
);
