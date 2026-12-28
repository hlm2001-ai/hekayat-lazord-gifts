import {continueRender, delayRender, staticFile} from 'remotion';

const FACES = [
  ['Naskh', 'noto-naskh-arabic-arabic-400-normal', 'U+0600-06FF, U+0750-077F, U+FB50-FDFF, U+FE70-FEFF'],
  ['Naskh', 'noto-naskh-arabic-latin-400-normal', 'U+0000-00FF'],
  ['Montserrat', 'montserrat-latin-400-normal', 'U+0000-00FF, U+2010-2026'],
];

export const loadFont = () => {
  const handle = delayRender('Loading subtitle fonts');
  const faces = FACES.map(
    ([family, file, unicodeRange]) =>
      new FontFace(family, `url(${staticFile(`fonts/${file}.woff2`)})`, {weight: '400', unicodeRange}),
  );
  Promise.all(faces.map((face) => face.load())).then((loaded) => {
    loaded.forEach((face) => (document.fonts as unknown as Set<FontFace>).add(face));
    continueRender(handle);
  });
};
