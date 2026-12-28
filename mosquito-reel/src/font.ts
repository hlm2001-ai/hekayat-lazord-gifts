import {continueRender, delayRender, staticFile} from 'remotion';

export const loadFont = () => {
  const handle = delayRender('Loading Arabic font');
  const face = new FontFace('Baloo Bhaijaan 2', `url(${staticFile('fonts/baloo-bhaijaan-2-arabic-700.woff2')})`, {weight: '700'});
  face.load().then((loaded) => {
    (document.fonts as unknown as Set<FontFace>).add(loaded);
    continueRender(handle);
  });
};
