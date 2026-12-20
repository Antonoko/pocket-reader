const supported = new Set(glyphs.supported);
const pinyin = new Map();
for (const [reading, chars] of Object.entries(glyphs.readings)) {
    for (const char of chars) pinyin.set(char, `【${reading}】`);
}
const spacing = new Map([['\t', '    '], ['　', '  '], ['\u00a0', ' ']]);

function convertTextToPRT(text, originalFileName) {
    const base = originalFileName.replace(/\.txt$/i, '');
    const files = [];
    let current = [];
    let replaced = 0;
    let unknown = 0;

    function flush() {
        const suffix = files.length ? `_${files.length + 1}` : '';
        files.push({ name: base + suffix + '.PRT', content: JSON.stringify({ text: current }) });
        current = [];
    }

    for (const char of text.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n')) {
        let token = char;
        if (!supported.has(char)) {
            if (spacing.has(char)) {
                token = spacing.get(char);
            } else if (pinyin.has(char)) {
                token = pinyin.get(char);
                replaced++;
            } else {
                token = '?';
                unknown++;
            }
        }
        // All output glyphs are in the BMP. Keep each reading in one volume.
        if (current.length + token.length > 30000) flush();
        current.push(...token);
    }
    if (!current.length) throw new Error('文件内容为空');
    flush();
    return { files, replaced, unknown };
}
