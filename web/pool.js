const COLORS = { A: "#1a9b6c", C: "#2c62d6", G: "#f0b429", T: "#d63f5c" };
const MARKS = { read: "#c3cadb", rebuilt: "#14204a" };
const LETTERS = 162;
const GUTTER = 14;

export function drawPool(canvas, rows, marks = []) {
  const width = canvas.clientWidth;
  const rowHeight = rows.length > 48 ? 8 : rows.length > 24 ? 11 : 18;
  const height = Math.max(rows.length, 1) * rowHeight;
  const scale = window.devicePixelRatio || 1;
  canvas.style.height = `${height}px`;
  canvas.width = Math.round(width * scale);
  canvas.height = Math.round(height * scale);

  const pen = canvas.getContext("2d");
  pen.scale(scale, scale);
  const step = (width - GUTTER) / LETTERS;
  rows.forEach((dna, row) => {
    const y = row * rowHeight;
    const mark = MARKS[marks[row]];
    if (mark) {
      pen.fillStyle = mark;
      pen.fillRect(0, y, 7, rowHeight - 2);
    }
    if (!dna) {
      pen.fillStyle = "#d5dbe8";
      pen.fillRect(GUTTER, y + rowHeight / 2 - 1.5, width - GUTTER, 1);
      return;
    }
    for (let i = 0; i < Math.min(dna.length, LETTERS); i++) {
      pen.fillStyle = COLORS[dna[i]] || "#d5dbe8";
      pen.fillRect(GUTTER + i * step, y, step + 0.3, rowHeight - 2);
    }
  });
}
