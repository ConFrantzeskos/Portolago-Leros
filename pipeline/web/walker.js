// Walking and flying through a model, for the island and for single buildings.
// Keys: W A S D or the arrows, the mouse to look, Shift for a brisker pace, F between walking and flying, Esc to leave.
// On a phone: a stick under the left thumb, and the rest of the picture turns the head.
import {Box3, BufferAttribute, BufferGeometry, Line3, Ray, Vector3} from 'three';
import {MeshBVH} from 'three-mesh-bvh';

export const EYE = 1.62;
const RADIUS = 0.32, STEP = 0.42, PACE = 2.2, BRISK = 6, WIDE = 62;
const UP = new Vector3(0, 1, 0);

// One collider for each mesh, in world metres, so that scaled and quantised nodes need no special case.
function collider(mesh) {
  mesh.updateWorldMatrix(true, false);
  const from = mesh.geometry, p = from.attributes.position, v = new Vector3(), at = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) v.fromBufferAttribute(p, i).applyMatrix4(mesh.matrixWorld).toArray(at, i * 3);
  const g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(at, 3));
  if (from.index) g.setIndex(new BufferAttribute(new Uint32Array(from.index.array), 1));
  const tree = new MeshBVH(g);
  return {tree, box: tree.getBoundingBox(new Box3()), mesh};
}

export function walker({camera, canvas, stage, solids, earth = solids, water = -Infinity, words, onChange, onLeave}) {
  const made = new Map(), keys = new Set(), feet = new Vector3(), speed = new Vector3(), wish = new Vector3();
  let goal = null, on = false, flying = false, yaw = 0, pitch = 0, last = 0, stick = null, drag = null, fall = 0, angle = 0, slow = 0;
  const say = {walk: 'Walk', fly: 'Fly', leave: 'Leave', stick: 'Move', keys: 'W A S D or arrows to move. Drag to look, or press M for the mouse. Click the floor to go there. F to fly.', touch: 'Tap the floor to go there, or move with the left thumb. Drag to look.', ...words};

  const seen = m => { for (let o = m; o; o = o.parent) if (!o.visible) return false; return true; };
  function near(reach, from = solids) {
    const list = [];
    for (const mesh of from()) {
      if (!seen(mesh)) continue;
      if (!made.has(mesh)) made.set(mesh, collider(mesh));
      const c = made.get(mesh);
      if (c.box.distanceToPoint(feet) < reach) list.push(c);
    }
    return list;
  }
  const ray = new Ray();
  function below(x, y, z, list, reach = 1e4) {
    ray.origin.set(x, y, z); ray.direction.set(0, -1, 0);
    let best = null;
    for (const c of list) {
      const h = c.tree.raycastFirst(ray, 2);
      if (h && h.distance <= reach && (best === null || h.point.y > best)) best = h.point.y;
    }
    return best;
  }
  // Push an upright body out of whatever it stands in. What stops you is the wall that you see.
  const line = new Line3(), body = new Box3(), onTri = new Vector3(), onBody = new Vector3(), push = new Vector3();
  function clear(p, list) {
    line.start.set(p.x, p.y + STEP + RADIUS, p.z); line.end.set(p.x, p.y + 1.7 - RADIUS + 0.1, p.z);
    for (const c of list) {
      body.makeEmpty().expandByPoint(line.start).expandByPoint(line.end).expandByScalar(RADIUS);
      if (!c.box.intersectsBox(body)) continue;
      c.tree.shapecast({
        intersectsBounds: b => b.intersectsBox(body),
        intersectsTriangle: tri => {
          const d = tri.closestPointToSegment(line, onTri, onBody);
          if (d >= RADIUS || d < 1e-7) return;
          push.subVectors(onBody, onTri).normalize().multiplyScalar(RADIUS - d);
          if (!flying) push.y = 0;
          line.start.add(push); line.end.add(push);
        }
      });
    }
    p.x = line.start.x; p.z = line.start.z; if (flying) p.y = line.start.y - STEP - RADIUS;
  }
  function pose() {
    camera.position.set(feet.x, feet.y + EYE, feet.z);
    camera.rotation.set(pitch, yaw, 0, 'YXZ');
  }
  function step(time) {
    if (!on) return false;
    const dt = Math.max(0, Math.min(0.05, last ? (time - last) / 1000 : 0.016));
    last = time;
    const k = (...names) => names.some(n => keys.has(n)) ? 1 : 0;
    let ahead = k('KeyW', 'ArrowUp') - k('KeyS', 'ArrowDown'), side = k('KeyD') - k('KeyA');
    yaw += (k('ArrowLeft') - k('ArrowRight')) * 1.7 * dt;
    if (stick) { ahead -= stick.y; side += stick.x; }
    if (slow && !ahead && !side && !goal) ahead = slow;
    const hurry = k('ShiftLeft', 'ShiftRight') || (stick && Math.hypot(stick.x, stick.y) > 0.97);
    const list = near(flying ? 60 : 4);
    if (flying) {
      const floor = below(feet.x, feet.y + 1, feet.z, near(1e5)), high = floor === null ? 40 : feet.y - floor;
      const pace = Math.min(500, Math.max(5, high * 0.7)) * (hurry ? 3 : 1);
      wish.set(side, 0, -ahead).applyEuler(camera.rotation);
      wish.y += k('KeyE', 'Space') - k('KeyQ', 'KeyC');
      if (wish.lengthSq() > 1) wish.normalize();
      wish.multiplyScalar(pace);
    } else {
      wish.set(side, 0, -ahead).applyAxisAngle(UP, yaw);
      if (wish.lengthSq() > 1) wish.normalize();
      wish.multiplyScalar(hurry ? BRISK : PACE);
      if (ahead || side) goal = null;
      if (goal) {                                  // on the way to the place that was clicked, until there or stopped by something
        wish.set(goal.x - feet.x, 0, goal.z - feet.z);
        const left = wish.length();
        if (left < goal.near - 0.05) { goal.near = left; goal.since = 0; } else goal.since += dt;
        if (left < 0.2 || goal.since > 0.6) { goal = null; wish.set(0, 0, 0); } else wish.setLength(Math.min(left > 12 ? BRISK * 0.7 : PACE, left * 4));
      }
    }
    speed.lerp(wish, 1 - Math.exp(-dt * 11));
    if (wish.lengthSq() === 0 && speed.lengthSq() < 1e-4) speed.set(0, 0, 0);
    // Short strides, so that nobody passes through a thin wall.
    const far = speed.length() * dt, n = Math.max(1, Math.ceil(far / (RADIUS * 0.7)));
    for (let i = 0; i < Math.min(n, 60); i++) {
      const was = feet.clone();
      feet.addScaledVector(speed, dt / n);
      clear(feet, list);
      if (flying) { const f = below(feet.x, feet.y + 2, feet.z, list); if (f !== null && feet.y < f) feet.y = f; if (feet.y < water) feet.y = water; continue; }
      const f = below(feet.x, feet.y + STEP + 0.02, feet.z, list, 12);
      if (f === null || f < water) { feet.copy(was); speed.set(0, 0, 0); break; }
      if (f >= feet.y - 0.02) { feet.y += (f - feet.y) * Math.min(1, 14 * dt / n + 0.02); fall = 0; if (f - feet.y < 0.002) feet.y = f; }
      else { fall += 9.8 * dt / n; feet.y = Math.max(f, feet.y - Math.max(fall * dt / n, (feet.y - f) * 14 * dt / n)); }
    }
    pose();
    return keys.size > 0 || !!stick || !!goal || slow > 0 || speed.lengthSq() > 0;
  }

  /* The controls that a visitor sees */
  const hud = document.createElement('div');
  hud.className = 'walk'; hud.hidden = true;
  hud.innerHTML = '<div class="walk-stick" role="presentation"><i></i></div><div class="walk-bar"><p></p><button type="button" data-w="fly"></button><button type="button" data-w="leave"></button></div>';
  const touch = matchMedia('(pointer: coarse)').matches;
  const pad = hud.querySelector('.walk-stick'), knob = pad.firstChild, hint = hud.querySelector('p');
  const [flyKey, leaveKey] = hud.querySelectorAll('button');
  pad.hidden = !touch; pad.setAttribute('aria-label', say.stick); hint.textContent = touch ? say.touch : say.keys; leaveKey.textContent = say.leave;
  const label = () => { flyKey.textContent = flying ? say.walk : say.fly; };
  function toggle() {
    flying = !flying; goal = null; fall = 0; label();
    if (!flying) { const f = below(feet.x, feet.y + 1.5, feet.z, near(1e5)); if (f !== null && f >= water) feet.y = f; else flying = true; label(); }
    else feet.y += 0.6;
    // Leave flight momentum behind when the ground takes our weight.
    if (!flying) speed.set(0, 0, 0);
    pose(); onChange();
  }
  flyKey.addEventListener('click', () => { toggle(); canvas.focus({preventScroll: true}); });
  leaveKey.addEventListener('click', () => leave());
  const thumb = e => { const b = pad.getBoundingClientRect(), r = b.width / 2; let x = (e.clientX - b.left - r) / r, y = (e.clientY - b.top - r) / r; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } stick = {x, y}; knob.style.transform = `translate(${x * r * 0.6}px,${y * r * 0.6}px)`; onChange(); };
  pad.addEventListener('pointerdown', e => { pad.setPointerCapture(e.pointerId); thumb(e); e.preventDefault(); });
  pad.addEventListener('pointermove', e => { if (stick) thumb(e); });
  for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) pad.addEventListener(n, () => { stick = null; knob.style.transform = ''; });

  const turn = (x, y, by) => { yaw -= x * by; pitch = Math.max(-1.45, Math.min(1.45, pitch - y * by)); pose(); onChange(); };
  const locked = () => document.pointerLockElement === canvas;
  canvas.addEventListener('pointerdown', e => {
    if (!on || locked()) return;
    canvas.focus({preventScroll: true});
    drag = {id: e.pointerId, x: e.clientX, y: e.clientY, way: 0, at: e.timeStamp};
    if (!locked()) try { canvas.setPointerCapture(e.pointerId); } catch { /* gone already */ }
  });
  canvas.addEventListener('pointermove', e => {
    if (!on) return;
    if (locked()) return turn(e.movementX, e.movementY, 0.0022);
    if (drag?.id === e.pointerId) { turn(e.clientX - drag.x, e.clientY - drag.y, e.pointerType === 'mouse' ? 0.0034 : 0.0058); drag.way += Math.hypot(e.clientX - drag.x, e.clientY - drag.y); drag.x = e.clientX; drag.y = e.clientY; }
  });
  // A click or a tap that isn't a drag: walk to that spot of the floor.
  const sight = new Ray(), spot = new Vector3();
  function see(x, y) {                                                     // what stands at this point of the picture, -1 to 1 each way
    camera.updateMatrixWorld(); spot.set(x, y, 0.5).unproject(camera);
    sight.origin.copy(camera.position); sight.direction.copy(spot).sub(camera.position).normalize();
    let hit = null;
    for (const c of near(60)) { const h = c.tree.raycastFirst(sight, 2); if (h && (!hit || h.distance < hit.distance)) hit = h, hit.mesh = c.mesh; }
    if (hit) hit.back = hit.face.normal.dot(sight.direction) > 0;
    return hit;
  }
  function send(x, y) {
    const b = canvas.getBoundingClientRect(), hit = see((x - b.left) / b.width * 2 - 1, 1 - (y - b.top) / b.height * 2);
    if (!hit || hit.distance > 60) return;
    const flat = Math.hypot(hit.point.x - feet.x, hit.point.z - feet.z), short = Math.abs(hit.face.normal.y) < 0.7 ? 0.8 : 0;   // a wall: walk up to it
    if (flat < 0.3 + short) return;
    const part = (flat - short) / flat;
    goal = {x: feet.x + (hit.point.x - feet.x) * part, z: feet.z + (hit.point.z - feet.z) * part, near: Infinity, since: 0}; onChange();
  }
  canvas.addEventListener('pointerup', e => {
    if (on && !flying && drag?.id === e.pointerId && drag.way < 7 && e.timeStamp - drag.at < 450) send(e.clientX, e.clientY);
    drag = null;
  });
  canvas.addEventListener('pointercancel', () => { drag = null; });
  const typing = e => /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) && e.target.type !== 'checkbox';
  const ours = /^(Key[WASDQEC]|Arrow(Up|Down|Left|Right)|Shift(Left|Right)|Space)$/;
  addEventListener('keydown', e => {
    if (!on || typing(e) || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.code === 'Escape') { if (!locked()) leave(); return; }
    if (e.code === 'KeyF' && !e.repeat) { e.preventDefault(); return toggle(); }
    if (e.code === 'KeyM' && !e.repeat) { if (locked()) document.exitPointerLock(); else try { canvas.requestPointerLock?.()?.catch?.(() => {}); } catch { /* a frame may forbid it: dragging still turns the head */ } return; }
    if (!ours.test(e.code) || (e.code === 'Space' && e.target.tagName === 'BUTTON')) return;
    e.preventDefault(); keys.add(e.code); onChange();
  });
  addEventListener('keyup', e => { keys.delete(e.code); });
  addEventListener('blur', () => { keys.clear(); stick = null; });

  // Under a roof or inside a block is no place to begin when we come from outside.
  const upward = new Ray();
  function roofed(low) {
    upward.origin.set(feet.x, low + 0.3, feet.z); upward.direction.set(0, 1, 0);
    return near(3).some(c => { const h = c.tree.raycastFirst(upward, 2); return h && h.distance < 60; });
  }
  // Set a person down at a place, facing something. If there is water or a wall there, walk round until there is room.
  function enter({at, look, away = 0, fly = false, here = false}) {
    if (!hud.isConnected) stage.append(hud);
    const p = new Vector3(...at), to = new Vector3(...look), out = new Vector3(p.x - to.x, 0, p.z - to.z);
    if (out.lengthSq() < 1e-6) out.set(0, 0, 1);
    const reach = away || out.length(); out.normalize();
    let best = null;
    const dry = d => { const land = near(1e5, earth); return [0.95, 0.8, 0.65, 0.5].every(t => { const g = below(to.x + d.x * t, 5000, to.z + d.z * t, land); return g !== null && g > water + 0.5; }); };
    if (here) {                                    // a place that somebody has chosen, under a roof or not
      const low = below(p.x, p.y + 0.3, p.z, near(1e5));
      if (low !== null) best = new Vector3(p.x, low, p.z);
    }
    for (let i = 0; i < 48 && !best; i++) {
      const n = i % 24, turnBy = Math.ceil(n / 2) * (n % 2 ? 1 : -1) * Math.PI / 12, d = out.clone().applyAxisAngle(UP, turnBy).multiplyScalar(reach * (i < 24 ? 1 : 0.75));
      if (away && !dry(d)) continue;
      feet.set(to.x + d.x, to.y, to.z + d.z);
      const low = below(feet.x, away ? 5000 : p.y + 1, feet.z, near(1e5, away ? earth : solids));
      if (low === null || low < water + 0.15 || (away && Math.abs(low - to.y) > 25)) continue;
      feet.y = low;
      const free = feet.clone(); clear(free, near(4));
      if (free.distanceTo(feet) < 0.05 && !roofed(low)) best = feet.clone();
    }
    slow = 0; on = true; goal = null; flying = fly; fall = 0; last = 0; speed.set(0, 0, 0); keys.clear();
    if (best) feet.copy(best); else { feet.copy(p); flying = true; }
    yaw = Math.atan2(feet.x - to.x, feet.z - to.z);
    pitch = Math.max(-0.5, Math.min(0.6, Math.atan2(to.y - feet.y - EYE, Math.hypot(feet.x - to.x, feet.z - to.z))));
    angle = camera.fov; wide();
    label(); hud.hidden = false; stage.classList.add('walking'); canvas.focus({preventScroll: true});
    pose(); onChange();
    return {standing: !!best, feet: feet.toArray()};
  }
  // The same width of view on a tall telephone as on a desk, within reason.
  function wide() { camera.fov = camera.aspect < 1 ? 74 : WIDE; camera.near = 0.2; camera.updateProjectionMatrix(); }
  function leave() {
    if (!on) return;
    on = false; keys.clear(); stick = null; hud.hidden = true; stage.classList.remove('walking');
    if (locked()) document.exitPointerLock();
    camera.fov = angle; onLeave?.(); onChange();
  }
  return {stroll(v) { slow = v; onChange(); }, enter, leave, step, toggle, wide, see, get on() { return on; }, get flying() { return flying; }, get feet() { return feet.toArray(); }, face(y, p = 0) { yaw = y; pitch = p; pose(); onChange(); }, get yaw() { return yaw; }, get pitch() { return pitch; }};
}
