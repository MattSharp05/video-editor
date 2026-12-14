// Loads the brand's two typefaces from public/fonts (fetched by scripts/tokens.mts) before any frame is captured:
// the render browser can't reach Google Fonts here.
import {continueRender, delayRender, staticFile} from 'remotion';
import {fontFaces} from './tokens';

const handle = delayRender('brand fonts');
Promise.all(fontFaces.map((f) => {
  const face = new FontFace(f.family, `url(${staticFile('fonts/' + f.file)})`, {weight: f.weight});
  document.fonts.add(face);
  return face.load();
})).then(() => continueRender(handle), (e) => { console.error(e); continueRender(handle); });
