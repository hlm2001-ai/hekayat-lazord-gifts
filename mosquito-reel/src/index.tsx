import {Composition, registerRoot} from 'remotion';
import {FPS, Reel, TOTAL_FRAMES} from './Reel';

registerRoot(() => (
  <Composition id="Reel" component={Reel} width={1080} height={1920} fps={FPS} durationInFrames={TOTAL_FRAMES} />
));
