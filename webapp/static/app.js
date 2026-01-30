const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
let showPoints = true;

document.getElementById('toggle').addEventListener('click', () => {
  showPoints = !showPoints;
  draw();
});

let intensity = [];
let points = [];

fetch('../data').then(r => r.json()).then(data => {
  intensity = data.intensity;
  points = data.points;
  draw();
});

function draw() {
  if (intensity.length === 0) return;
  const rows = intensity.length;
  const cols = intensity[0].length;
  const imgData = ctx.createImageData(cols, rows);
  let idx = 0;
  for (let y=0; y<rows; y++) {
    for (let x=0; x<cols; x++) {
      const v = intensity[y][x];
      imgData.data[idx++] = v; // R
      imgData.data[idx++] = v; // G
      imgData.data[idx++] = v; // B
      imgData.data[idx++] = 255; // A
    }
  }
  // scale canvas to bigger size
  const offCanvas = document.createElement('canvas');
  offCanvas.width = cols;
  offCanvas.height = rows;
  offCanvas.getContext('2d').putImageData(imgData, 0, 0);
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0,0,canvas.width,canvas.height);
  ctx.drawImage(offCanvas, 0, 0, canvas.width, canvas.height);

  if (showPoints) {
    ctx.fillStyle = 'red';
    points.forEach(p => {
      const x = p.z / cols * canvas.width;
      const y = p.y / rows * canvas.height;
      ctx.fillRect(x-2, y-2, 4, 4);
    });
  }
}
