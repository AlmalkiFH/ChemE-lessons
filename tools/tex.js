// Render TeX to static KaTeX HTML. stdin: JSON array of TeX strings. stdout: JSON array of HTML.
// Throws (non-zero exit) on any TeX error so a bad equation never reaches the site silently.
const katex = require('katex');
let buf = '';
process.stdin.on('data', d => (buf += d));
process.stdin.on('end', () => {
  const items = JSON.parse(buf);
  const out = items.map((item, i) => {
    const tex = typeof item === 'string' ? item : item.tex;
    const display = typeof item === 'string' ? true : !item.inline;
    try {
      return katex.renderToString(tex, { displayMode: display, throwOnError: true, output: 'htmlAndMathml', strict: 'ignore' });
    } catch (e) {
      console.error(`TeX error in item ${i}: ${e.message}\n  ${tex}`);
      process.exit(1);
    }
  });
  process.stdout.write(JSON.stringify(out));
});
