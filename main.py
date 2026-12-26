import os
import sys
import struct
import zlib
import math

# Ensure script's directory is on sys.path per requirement
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def create_png(width, height, pixels):
    def compute_chunk(chunk_type, data):
        return struct.pack('>I', len(data)) + chunk_type + data + struct.pack('>I', 0xffffffff & zlib.crc32(chunk_type + data))

    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    ihdr = compute_chunk(b'IHDR', ihdr_data)

    scanline_len = width * 3
    raw_data = bytearray()
    for y in range(height):
        raw_data.append(0)
        start = y * scanline_len
        raw_data.extend(pixels[start:start + scanline_len])

    compressed = zlib.compress(bytes(raw_data), level=6)
    idat = compute_chunk(b'IDAT', compressed)
    iend = compute_chunk(b'IEND', b'')

    return b'\x89PNG\r\n\x1a\n' + ihdr + idat + iend

def main():
    target_path = '/output/entry.png'
    try:
        os.makedirs('/output', exist_ok=True)
    except Exception:
        target_path = 'entry.png'

    width, height = 1024, 1024
    pixels = bytearray(width * height * 3)

    def set_pixel(x, y, r, g, b):
        if 0 <= x < width and 0 <= y < height:
            idx = (y * width + x) * 3
            pixels[idx] = max(0, min(255, int(r)))
            pixels[idx+1] = max(0, min(255, int(g)))
            pixels[idx+2] = max(0, min(255, int(b)))

    def blend_pixel(x, y, r, g, b, alpha):
        if 0 <= x < width and 0 <= y < height:
            idx = (y * width + x) * 3
            pr = pixels[idx]
            pg = pixels[idx+1]
            pb = pixels[idx+2]
            nr = pr * (1 - alpha) + r * alpha
            ng = pg * (1 - alpha) + g * alpha
            nb = pb * (1 - alpha) + b * alpha
            pixels[idx] = max(0, min(255, int(nr)))
            pixels[idx+1] = max(0, min(255, int(ng)))
            pixels[idx+2] = max(0, min(255, int(nb)))

    # Wall and floor background with wall art frame
    for y in range(height):
        for x in range(width):
            if y < 420:
                factor = y / 420.0
                r = int(240 - 20 * factor)
                g = int(235 - 20 * factor)
                b = int(225 - 20 * factor)
            else:
                plank_y = (y - 420) // 30
                shade = (plank_y % 2) * 12
                r = max(0, min(255, 175 - shade + (y - 420) // 12))
                g = max(0, min(255, 125 - shade + (y - 420) // 15))
                b = max(0, min(255, 85 - shade + (y - 420) // 18))
            set_pixel(x, y, r, g, b)

    # Draw framed western desert painting on the wall
    for y in range(120, 300):
        for x in range(700, 920):
            if 120 <= y <= 126 or 294 <= y <= 300 or 700 <= x <= 706 or 914 <= x <= 920:
                set_pixel(x, y, 90, 60, 40) # wooden frame
            else:
                # Desert sky & sun gradient
                sun_dist = math.hypot(x - 810, y - 200)
                if sun_dist < 35:
                    r, g, b = (255, 200, 100)
                else:
                    sky_fac = (y - 126) / 168.0
                    r = int(240 - sky_fac * 40)
                    g = int(180 - sky_fac * 80)
                    b = int(120 - sky_fac * 90)
                set_pixel(x, y, r, g, b)

    # Baseboard
    for y in range(410, 425):
        for x in range(width):
            set_pixel(x, y, 205, 195, 185)

    # Rug (oval) at center (512, 740), rx=420, ry=220
    rug_cx, rug_cy, rug_rx, rug_ry = 512, 740, 420, 220
    for y in range(height):
        for x in range(width):
            dx = (x - rug_cx) / rug_rx
            dy = (y - rug_cy) / rug_ry
            dist_sq = dx*dx + dy*dy
            if dist_sq <= 1.0:
                edge = math.sqrt(dist_sq)
                if edge > 0.88:
                    r, g, b = (230, 210, 160)
                else:
                    pattern = int((x + y) / 12) % 2
                    if pattern == 0:
                        r, g, b = (190, 80, 60)
                    else:
                        r, g, b = (170, 65, 45)
                set_pixel(x, y, r, g, b)
            elif dist_sq <= 1.03:
                alpha = (1.03 - dist_sq) / 0.03
                blend_pixel(x, y, 140, 50, 35, alpha)

    # Shadows
    # Vacuum shadow
    vac_cx, vac_cy = 340, 750
    for y in range(height):
        for x in range(width):
            dx = (x - vac_cx) / 120.0
            dy = (y - (vac_cy + 30)) / 45.0
            if dx*dx + dy*dy <= 1.0:
                alpha = 0.45 * (1.0 - (dx*dx + dy*dy))
                blend_pixel(x, y, 60, 40, 30, alpha)

    # Sock shadow
    sock_cx, sock_cy = 690, 720
    for y in range(height):
        for x in range(width):
            dx = (x - sock_cx) / 55.0
            dy = (y - (sock_cy + 40)) / 25.0
            if dx*dx + dy*dy <= 1.0:
                alpha = 0.45 * (1.0 - (dx*dx + dy*dy))
                blend_pixel(x, y, 60, 40, 30, alpha)

    # Robot Vacuum (Gunslinger)
    vac_r = 105
    for y in range(height):
        for x in range(width):
            dist = math.hypot(x - vac_cx, y - vac_cy)
            if dist <= vac_r:
                if dist > vac_r - 8:
                    r, g, b = (210, 215, 220)
                elif dist > vac_r - 18:
                    r, g, b = (55, 60, 70)
                elif dist < 32:
                    r, g, b = (35, 40, 45)
                else:
                    shading = int((x - vac_cx) / 4)
                    r = max(20, min(255, 45 + shading))
                    g = max(20, min(255, 50 + shading))
                    b = max(20, min(255, 60 + shading))
                set_pixel(x, y, r, g, b)
            elif dist <= vac_r + 2:
                blend_pixel(x, y, 100, 100, 100, 0.6)

    # Vacuum spinning side brush (gunslinger hand / star)
    brush_cx, brush_cy = 430, 770
    for angle_deg in range(0, 360, 15):
        rad = math.radians(angle_deg)
        for d in range(8, 42):
            bx = int(brush_cx + d * math.cos(rad))
            by = int(brush_cy + d * math.sin(rad))
            set_pixel(bx, by, 230, 190, 60)

    # Vacuum laser eye (intense western glare)
    led_x, led_y = vac_cx + 38, vac_cy - 12
    for y in range(led_y - 5, led_y + 6):
        for x in range(led_x - 5, led_x + 6):
            if math.hypot(x - led_x, y - led_y) <= 4:
                set_pixel(x, y, 255, 40, 40)

    # Stubborn Sock (The Outlaw)
    for y in range(height):
        for x in range(width):
            rel_x = x - sock_cx
            rel_y = y - sock_cy
            
            in_sock = False
            is_stripe = False
            
            curve = int(12 * math.sin((rel_y + 40) / 35.0))
            shaft_x = rel_x - curve
            if -24 <= shaft_x <= 24 and -75 <= rel_y <= 55:
                in_sock = -65 <= rel_y <= 45
                if (-45 <= rel_y <= -35) or (-15 <= rel_y <= -5) or (15 <= rel_y <= 25):
                    is_stripe = True

            # Toe
            if -80 <= rel_y <= -60 and 0 <= shaft_x <= 38:
                in_sock = True

            # Heel
            if -8 <= rel_y <= 18 and -42 <= shaft_x <= -20:
                in_sock = True

            # Cuff
            if 45 <= rel_y <= 68 and -26 <= shaft_x <= 26:
                in_sock = True
                if (rel_y // 4) % 2 == 0:
                    is_stripe = True

            if in_sock:
                if is_stripe:
                    r, g, b = (45, 115, 190)
                else:
                    r, g, b = (250, 245, 235)
                shading = int(shaft_x * 1.2)
                r = max(0, min(255, r + shading))
                g = max(0, min(255, g + shading))
                b = max(0, min(255, b + shading))
                set_pixel(x, y, r, g, b)

    # Dust puffs & duel tension atmosphere
    for puff_cx, puff_cy, pradius in [(512, 705, 40), (475, 735, 22), (545, 755, 28)]:
        for y in range(height):
            for x in range(width):
                dist = math.hypot(x - puff_cx, y - puff_cy)
                if dist <= pradius:
                    alpha = 0.22 * (1.0 - (dist / pradius))
                    blend_pixel(x, y, 245, 235, 215, alpha)

    png_data = create_png(width, height, pixels)
    with open(target_path, 'wb') as f:
        f.write(png_data)
    print(f"Successfully generated {target_path} ({len(png_data)} bytes)")

if __name__ == '__main__':
    main()
