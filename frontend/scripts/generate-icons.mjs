import { mkdirSync, writeFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { deflateSync } from 'node:zlib'

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const ICONS_DIR = resolve(ROOT, 'public/icons')

const CRC_TABLE = (() => {
  const table = new Int32Array(256)

  for (let n = 0; n < 256; n += 1) {
    let c = n
    for (let k = 0; k < 8; k += 1) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1
    }
    table[n] = c
  }

  return table
})()

function crc32(buffer) {
  let c = 0xffffffff

  for (const byte of buffer) {
    c = CRC_TABLE[(c ^ byte) & 0xff] ^ (c >>> 8)
  }

  return (c ^ 0xffffffff) >>> 0
}

function chunk(type, data) {
  const length = Buffer.alloc(4)
  length.writeUInt32BE(data.length, 0)

  const typeAndData = Buffer.concat([Buffer.from(type, 'ascii'), data])
  const crc = Buffer.alloc(4)
  crc.writeUInt32BE(crc32(typeAndData), 0)

  return Buffer.concat([length, typeAndData, crc])
}

function encodePng(width, height, pixels) {
  const stride = width * 4
  const raw = Buffer.alloc((stride + 1) * height)

  for (let y = 0; y < height; y += 1) {
    raw[y * (stride + 1)] = 0
    pixels.copy(raw, y * (stride + 1) + 1, y * stride, (y + 1) * stride)
  }

  const ihdr = Buffer.alloc(13)
  ihdr.writeUInt32BE(width, 0)
  ihdr.writeUInt32BE(height, 4)
  ihdr[8] = 8
  ihdr[9] = 6

  return Buffer.concat([
    Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
    chunk('IHDR', ihdr),
    chunk('IDAT', deflateSync(raw, { level: 9 })),
    chunk('IEND', Buffer.alloc(0)),
  ])
}

const BACKGROUND = [16, 24, 40, 255]
const ROCK = [247, 144, 9, 255]
const CLIMBER = [255, 255, 255, 255]

function insideTriangle(px, py, a, b, c) {
  const sign = (p1, p2, p3) => (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
  const d1 = sign([px, py], a, b)
  const d2 = sign([px, py], b, c)
  const d3 = sign([px, py], c, a)
  const hasNeg = d1 < 0 || d2 < 0 || d3 < 0
  const hasPos = d1 > 0 || d2 > 0 || d3 > 0
  return !(hasNeg && hasPos)
}

function distanceToSegment(px, py, ax, ay, bx, by) {
  const dx = bx - ax
  const dy = by - ay
  const lengthSquared = dx * dx + dy * dy
  const t = lengthSquared === 0 ? 0 : ((px - ax) * dx + (py - ay) * dy) / lengthSquared
  const clamped = Math.max(0, Math.min(1, t))
  const cx = ax + clamped * dx
  const cy = ay + clamped * dy
  return Math.hypot(px - cx, py - cy)
}

function sampleColor(px, py) {
  const triangle = [
    [0.5, 0.92],
    [0.16, 0.34],
    [0.84, 0.34],
  ]

  if (distanceToSegment(px, py, 0.56, 0.52, 0.71, 0.29) < 0.035) {
    return CLIMBER
  }

  if (Math.hypot(px - 0.71, py - 0.29) < 0.085) {
    return CLIMBER
  }

  if (insideTriangle(px, py, triangle[0], triangle[1], triangle[2])) {
    return ROCK
  }

  return BACKGROUND
}

function renderIcon(size, { scale = 1, rounded = false } = {}) {
  const pixels = Buffer.alloc(size * size * 4)
  const samples = 3
  const radius = 0.22

  for (let y = 0; y < size; y += 1) {
    for (let x = 0; x < size; x += 1) {
      let r = 0
      let g = 0
      let b = 0
      let a = 0

      for (let sy = 0; sy < samples; sy += 1) {
        for (let sx = 0; sx < samples; sx += 1) {
          const nx = (x + (sx + 0.5) / samples) / size
          const ny = (y + (sy + 0.5) / samples) / size

          if (rounded) {
            const dx = Math.max(Math.abs(nx - 0.5) - (0.5 - radius), 0)
            const dy = Math.max(Math.abs(ny - 0.5) - (0.5 - radius), 0)
            if (Math.hypot(dx, dy) > radius) {
              continue
            }
          }

          const color = sampleColor((nx - 0.5) / scale + 0.5, (ny - 0.5) / scale + 0.5)
          r += color[0]
          g += color[1]
          b += color[2]
          a += color[3]
        }
      }

      const total = samples * samples
      const offset = (y * size + x) * 4
      pixels[offset] = Math.round(r / total)
      pixels[offset + 1] = Math.round(g / total)
      pixels[offset + 2] = Math.round(b / total)
      pixels[offset + 3] = Math.round(a / total)
    }
  }

  return encodePng(size, size, pixels)
}

mkdirSync(ICONS_DIR, { recursive: true })

const icons = [
  { file: 'pwa-192x192.png', size: 192, options: { rounded: true } },
  { file: 'pwa-512x512.png', size: 512, options: { rounded: true } },
  { file: 'pwa-maskable-512x512.png', size: 512, options: { scale: 0.62 } },
  { file: 'apple-touch-icon-180x180.png', size: 180, options: {} },
]

for (const { file, size, options } of icons) {
  writeFileSync(resolve(ICONS_DIR, file), renderIcon(size, options))
  console.log(`written public/icons/${file}`)
}
