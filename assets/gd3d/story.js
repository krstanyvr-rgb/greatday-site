// The home page story: scrolling drives the 3D street (scene.js). Five chapters, one sticky canvas.
// Without WebGL, or with reduced motion, the painted stills in img/story-*.webp show instead and nothing animates.
import { createWorld } from './scene.js';

const story = document.getElementById('story');
const canvas = document.getElementById('world');
const chapters = [...document.querySelectorAll('[data-chapter]')];
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

function webgl() { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch { return false; } }

if (story && canvas && webgl() && !reduce) {
  let world;
  try { world = createWorld(canvas); } catch (err) { world = null; }
  if (world) {
    story.classList.add('live');
    let target = 0, shown = 0, visible = true, raf = 0;
    const size = () => { const r = canvas.getBoundingClientRect(); world.resize(Math.max(1, r.width), Math.max(1, r.height)); };
    const progress = () => { const r = story.getBoundingClientRect(); const run = r.height - innerHeight; target = run > 0 ? Math.min(1, Math.max(0, -r.top / run)) : 0; };
    const mark = (p) => chapters.forEach((c) => { const a = +c.dataset.from, b = +c.dataset.to; c.classList.toggle('on', p >= a && p <= b); });
    const frame = (now) => {
      raf = 0; if (!visible) return;
      shown += (target - shown) * 0.09; if (Math.abs(target - shown) < 0.0004) shown = target;
      world.render(now / 1000, shown); mark(shown);
      raf = requestAnimationFrame(frame);
    };
    const wake = () => { if (!raf && visible) raf = requestAnimationFrame(frame); };
    new IntersectionObserver((e) => { visible = e[0].isIntersecting; wake(); }, { rootMargin: '100px' }).observe(story);
    addEventListener('scroll', () => { progress(); wake(); }, { passive: true });
    addEventListener('resize', () => { size(); progress(); wake(); });
    size(); progress(); shown = target; world.render(0, shown); mark(shown); wake();
    document.documentElement.classList.add('world-ready');
  }
} else if (story) {
  // No 3D: one painted still per chapter, shown while that chapter is on screen.
  story.classList.add('still');
  const imgs = [...story.querySelectorAll('.story-stills img')];
  imgs[0] && (imgs[0].style.opacity = 1);
  const pick = () => { const r = story.getBoundingClientRect(), run = r.height - innerHeight, p = run > 0 ? Math.min(1, Math.max(0, -r.top / run)) : 0;
    chapters.forEach((c, i) => { const on = p >= +c.dataset.from - 0.01 && p <= +c.dataset.to + 0.01; c.classList.toggle('on', on); if (on && imgs[i]) imgs.forEach((im, j) => { im.style.opacity = j === i ? 1 : 0; }); }); };
  addEventListener('scroll', pick, { passive: true }); pick();
  document.documentElement.classList.add('world-ready');
}
