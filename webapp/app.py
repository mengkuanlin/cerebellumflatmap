import gzip
import struct
import array
import csv
import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(
    os.path.join(
        BASE,
        "..",
        "main",
        "projects",
        "pCerebellumFlatmap",
        "pMarmosetCerebellumFlatmapTool",
        "data",
    )
)
NII_FILE = os.path.join(DATA_DIR, "sample_intensity.nii.gz")
CSV_FILE = os.path.join(DATA_DIR, "sample_point_cloud.csv")

app = FastAPI()
STATIC_DIR = os.path.join(BASE, "static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def load_intensity():
    with gzip.open(NII_FILE, 'rb') as f:
        header = f.read(348)
        nx, ny, nz = struct.unpack('<3h', header[42:48])
        arr = array.array('f')
        arr.frombytes(f.read(nx*ny*nz*4))
        vol = arr.tolist()
    vals = [[0]*nz for _ in range(ny)]
    minv = 1e9
    maxv = -1e9
    for j in range(ny):
        for k in range(nz):
            s = 0.0
            c = 0
            for i in range(nx):
                v = vol[k + nz*(j + ny*i)]
                if abs(v) < 10:
                    s += v
                    c += 1
            val = s/c if c else 0.0
            vals[j][k] = val
            minv = min(minv, val)
            maxv = max(maxv, val)
    # scale to 0-255
    scale = maxv - minv if maxv != minv else 1.0
    scaled = [[int((v - minv)/scale * 255) for v in row] for row in vals]
    return scaled


def load_points():
    points = []
    with open(CSV_FILE) as f:
        reader = csv.reader(f)
        for row in reader:
            if not row or row[0].startswith('#'):
                continue
            if row[0] == 'X_sagittal':
                continue
            x, y, z = map(float, row)
            j = int(round((y + 14.25) / 0.5))
            k = int(round((z + 3.45) / 0.5))
            points.append({'y': j, 'z': k})
    return points


INTENSITY = load_intensity()
POINTS = load_points()


@app.get("/", response_class=HTMLResponse)
def index():
    with open(os.path.join(STATIC_DIR, "index.html")) as f:
        return HTMLResponse(f.read())


@app.get("/data")
def data():
    return {"intensity": INTENSITY, "points": POINTS}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
