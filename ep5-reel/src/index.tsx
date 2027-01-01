import {Composition, registerRoot, Still} from 'remotion';
import {Cliffhanger, Cover, END_FRAMES, OPEN_FRAMES, Opening} from './Parts';
import {FPS, Reel, TOTAL_FRAMES} from './Reel';

const size = {width: 1080, height: 1920};
registerRoot(() => (
  <>
    <Composition id="Reel" component={Reel} {...size} fps={FPS} durationInFrames={TOTAL_FRAMES} />
    <Composition id="Cliffhanger" component={Cliffhanger} {...size} fps={30} durationInFrames={END_FRAMES} />
    <Composition id="Opening" component={Opening} {...size} fps={FPS} durationInFrames={OPEN_FRAMES} />
    <Still id="Cover1" component={Cover} {...size} defaultProps={{part: 1 as const}} />
    <Still id="Cover2" component={Cover} {...size} defaultProps={{part: 2 as const}} />
  </>
));
