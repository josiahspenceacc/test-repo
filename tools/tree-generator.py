"""Generate an ancient oak silhouette for the near foreground, in comp
coordinates (1440x1024). The trunk is so big that the frame cuts it off on
the right; its left edge follows the line in the sketch.
Each branch is a tapered polygon around a Catmull-Rom spline; small twigs are
added along the limbs with a seeded random walk."""
import math, random, sys

random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 7)

VB = (0, -80, 1900, 1190)
paths = []


def catmull(pts, n=10):
	out = []
	p = [pts[0]] + pts + [pts[-1]]
	for i in range(1, len(p) - 2):
		p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
		for k in range(n):
			t = k / n
			t2, t3 = t * t, t * t * t
			out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
	out.append(pts[-1])
	return out


def branch(pts, w0, w1, wobble=.12):
	s = catmull(pts, 10 if w0 > 20 else 5)
	n = len(s)
	left, right = [], []
	phase = random.random() * 6
	L = 0
	for i, (x, y) in enumerate(s):
		if i:
			L += math.hypot(x - s[i - 1][0], y - s[i - 1][1])
		a = s[max(i - 1, 0)]
		b = s[min(i + 1, n - 1)]
		dx, dy = b[0] - a[0], b[1] - a[1]
		d = math.hypot(dx, dy) or 1
		nx, ny = -dy / d, dx / d
		t = i / (n - 1)
		w = (w0 + (w1 - w0) * t ** .8) / 2
		w *= 1 + wobble * math.sin(phase + L / 45) + wobble * .35 * math.sin(phase * 2 + L / 14)
		left.append((x + nx * w, y + ny * w))
		right.append((x - nx * w, y - ny * w))
	pts_out = left + right[::-1]
	d = "M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts_out) + "Z"
	paths.append(d)
	return s


def point_at(s, t):
	i = min(int(t * (len(s) - 1)), len(s) - 2)
	a, b = s[i], s[i + 1]
	return a, math.atan2(b[1] - a[1], b[0] - a[0])


def twig(start, ang, length, w, depth):
	pts = [start]
	x, y = start
	segs = random.randint(3, 4)
	for _ in range(segs):
		ang += random.uniform(-.7, .7)
		step = length / segs
		x += math.cos(ang) * step
		y += math.sin(ang) * step
		pts.append((x, y))
	s = branch(pts, w, max(w * .12, 1.2), .08)
	if depth > 0:
		for _ in range(random.randint(1, 2)):
			t = random.uniform(.35, .8)
			p, a = point_at(s, t)
			side = random.choice((-1, 1))
			twig(p, a + side * random.uniform(.5, .95), length * random.uniform(.35, .55), w * (1 - t) * .7, depth - 1)


def limb(pts, w0, w1, twigs=0, twig_len=(50, 120), depth=1):
	s = branch(pts, w0, w1)
	for _ in range(twigs):
		t = random.uniform(.25, .95)
		p, a = point_at(s, t)
		side = random.choice((-1, 1))
		wt = (w0 + (w1 - w0) * t) * random.uniform(.35, .55)
		twig(p, a + side * random.uniform(.45, 1.0), random.uniform(*twig_len), max(wt, 3), depth)
	return s


def edge(pts, amp, seed_phase):
	"""A bark edge: a smooth curve through pts, roughened along its normal."""
	s = catmull(pts, 14)
	out = []
	L = 0
	for i, (x, y) in enumerate(s):
		if i:
			L += math.hypot(x - s[i - 1][0], y - s[i - 1][1])
		a = s[max(i - 1, 0)]
		b = s[min(i + 1, len(s) - 1)]
		dx, dy = b[0] - a[0], b[1] - a[1]
		d = math.hypot(dx, dy) or 1
		nx, ny = -dy / d, dx / d
		o = amp * (math.sin(seed_phase + L / 60) + .5 * math.sin(seed_phase * 3 + L / 23) + .25 * math.sin(L / 9))
		out.append((x + nx * o, y + ny * o))
	return out


# Trunk: left edge follows the sketched line, bottom to top; the right side
# runs off past the frame. Above y≈220 it splits into limbs.
left_edge = edge([(1185, 1110), (1201, 1024), (1268, 918), (1318, 800), (1346, 650), (1342, 550), (1318, 400), (1275, 280), (1215, 215)], 9, 1.3)
crotch = edge([(1215, 215), (1290, 205), (1360, 215), (1430, 190), (1520, 150), (1640, 130), (1760, 140)], 6, 2.1)
poly = left_edge + crotch[1:] + [(1900, 140), (1900, 1110)]
paths.append("M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in poly) + "Z")

# Burls and knots along the left edge of the trunk
for (x, y, r) in [(1336, 700, 22), (1310, 860, 16), (1340, 470, 18), (1262, 960, 14)]:
	branch([(x + r * 1.4, y), (x - r * .4, y - r * .3), (x - r, y + r * .2)], r * 1.6, r * .5, .05)

# Great limbs, thick where they leave the trunk and crooked like an oak's.
# 1: the long limb to the top-left tip
limb([(1250, 250), (1150, 215), (1040, 190), (940, 170), (850, 165), (760, 150), (700, 110), (640, 85), (560, 112)], 120, 8, 12, (60, 150), 2)
limb([(740, 148), (720, 95), (700, 40), (690, -20), (680, -80)], 38, 7, 4, (50, 110), 2)
# 2: the upper limb, ending in the tip at the top middle
limb([(1260, 230), (1170, 160), (1080, 115), (990, 92), (900, 70), (820, 76)], 95, 8, 9, (60, 140), 2)
limb([(990, 95), (960, 40), (920, -10), (900, -80)], 34, 8, 3, (50, 110), 2)
# 3: the lower limb that dips and ends at the left
limb([(1300, 300), (1180, 255), (1080, 215), (1000, 200), (930, 235), (852, 264)], 70, 6, 7, (50, 120), 2)
# 4: limbs climbing out of the crotch and off the top and right
limb([(1330, 230), (1310, 150), (1280, 80), (1240, 30), (1225, -80)], 110, 40, 5, (60, 130), 2)
limb([(1460, 200), (1450, 120), (1400, 60), (1370, 0), (1380, -80)], 130, 60, 4, (60, 130), 2)
limb([(1600, 170), (1580, 80), (1560, 0), (1580, -80)], 160, 90, 0)
limb([(1255, 120), (1300, 60), (1360, 25), (1440, 12), (1520, -10)], 40, 14, 4, (50, 120), 2)

w, h = VB[2], VB[3]
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{VB[0]} {VB[1]} {w} {h}">']
svg += ['\t<path d="' + d + '"/>' for d in paths]
svg.append('</svg>\n')
open(sys.argv[1], "w").write("\n".join(svg))
print(len(paths), "shapes")
