// Hamlet motion poster: pointer parallax and replay.
// The entrance animation itself is pure CSS; this file only adds enhancements.

const stage = document.querySelector('.stage');
const replay = document.querySelector('.replay');

const motionOK = matchMedia('(prefers-reduced-motion: no-preference)');
const finePointer = matchMedia('(hover: hover) and (pointer: fine)');

let frame = 0;
let pointer = { x: 0, y: 0 };

function setTilt(x, y) {
	stage.style.setProperty('--px', x.toFixed(3));
	stage.style.setProperty('--py', y.toFixed(3));
}

// Pointer position on the stage, from -1 to 1 on each axis.
// Layers shift away from the pointer, so nearer layers (higher --depth) move more.
stage.addEventListener('pointermove', (event) => {
	if (!motionOK.matches || !finePointer.matches) return;

	const rect = stage.getBoundingClientRect();
	pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
	pointer.y = ((event.clientY - rect.top) / rect.height) * 2 - 1;

	if (!frame) {
		frame = requestAnimationFrame(() => {
			frame = 0;
			setTilt(-pointer.x, -pointer.y);
		});
	}
});

stage.addEventListener('pointerleave', () => setTilt(0, 0));

motionOK.addEventListener('change', () => {
	if (!motionOK.matches) setTilt(0, 0);
});

// Restart the CSS entrance animations (not the parallax transitions).
replay.addEventListener('click', () => {
	for (const animation of stage.getAnimations({ subtree: true })) {
		if (animation instanceof CSSAnimation) {
			animation.currentTime = 0;
			animation.play();
		}
	}
});
