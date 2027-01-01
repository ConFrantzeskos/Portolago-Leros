// Interactive view of the island model. Y is up, X runs east and Z south, in metres.
// island.js imports the bundled copy of this file when a visitor opens the model.
import {
  Box3, BufferAttribute, Color, DirectionalLight, Fog, HemisphereLight, Mesh, MeshLambertMaterial,
  NeutralToneMapping, PCFShadowMap, PerspectiveCamera, PlaneGeometry, Raycaster, Scene, Vector2, Vector3, WebGLRenderer
} from 'three';
import {MapControls} from 'three/addons/controls/MapControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {walker} from './walker.js';

const SKY = 0xcfdfe0;
const CELL = 15;

// Rasterise the terrain once so that the camera can follow the ground cheaply.
function heightField(geometry) {
  const p = geometry.attributes.position, index = geometry.index.array;
  geometry.computeBoundingBox();
  const {min, max} = geometry.boundingBox;
  const w = Math.ceil((max.x - min.x) / CELL) + 2, h = Math.ceil((max.z - min.z) / CELL) + 2;
  const grid = new Float32Array(w * h);
  for (let i = 0; i < index.length; i += 3) {
    const [a, b, c] = [index[i], index[i + 1], index[i + 2]];
    const ax = (p.getX(a) - min.x) / CELL, az = (p.getZ(a) - min.z) / CELL, ay = p.getY(a);
    const bx = (p.getX(b) - min.x) / CELL, bz = (p.getZ(b) - min.z) / CELL, by = p.getY(b);
    const cx = (p.getX(c) - min.x) / CELL, cz = (p.getZ(c) - min.z) / CELL, cy = p.getY(c);
    const d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz);
    if (Math.abs(d) < 1e-9) continue;
    for (let z = Math.ceil(Math.min(az, bz, cz)); z <= Math.max(az, bz, cz); z++) {
      for (let x = Math.ceil(Math.min(ax, bx, cx)); x <= Math.max(ax, bx, cx); x++) {
        const u = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d;
        const v = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d;
        if (u < -1e-6 || v < -1e-6 || u + v > 1 + 1e-6) continue;
        const at = z * w + x;
        grid[at] = Math.max(grid[at], u * ay + v * by + (1 - u - v) * cy);
      }
    }
  }
  return (x, z) => {
    const u = Math.min(w - 1.001, Math.max(0, (x - min.x) / CELL)), v = Math.min(h - 1.001, Math.max(0, (z - min.z) / CELL));
    const i = Math.floor(u), j = Math.floor(v), s = u - i, t = v - j, k = j * w + i;
    return (grid[k] * (1 - s) + grid[k + 1] * s) * (1 - t) + (grid[k + w] * (1 - s) + grid[k + w + 1] * s) * t;
  };
}

async function download(url, report) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(url + ' ' + response.status);
  if (!response.body) return response.arrayBuffer();
  const chunks = [], reader = response.body.getReader();
  let size = 0;
  for (;;) {
    const {done, value} = await reader.read();
    if (done) break;
    chunks.push(value);
    size += value.length;
    report(size);
  }
  const data = new Uint8Array(size);
  let at = 0;
  for (const chunk of chunks) { data.set(chunk, at); at += chunk.length; }
  return data.buffer;
}

export async function open({stage, places, onPick, onProgress, base = '', words}) {
  const sizes = new Map();
  const load = name => download(base + name, n => {
    sizes.set(name, n);
    onProgress([...sizes.values()].reduce((a, b) => a + b, 0));
  });
  const files = [load('leros-ground.glb'), load('leros-sites.glb'), fetch(base + 'leros-3d.json').then(r => r.json())];
  files.forEach(f => f.catch(() => {}));

  const canvas = document.createElement('canvas');
  const renderer = new WebGLRenderer({canvas, antialias: true, powerPreference: 'high-performance'});
  renderer.toneMapping = NeutralToneMapping;
  renderer.toneMappingExposure = 1.02;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  const scene = new Scene();
  scene.background = new Color(SKY);
  scene.fog = new Fog(SKY, 5000, 26000);
  const camera = new PerspectiveCamera(32, 1, 1, 40000);
  const sun = new DirectionalLight(0xfff1d9, 2.75);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  scene.add(new HemisphereLight(0xe3eef2, 0xb09a78, 1.75), sun, sun.target);

  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  let groundData, siteData, views;
  try {
    [groundData, siteData, {views}] = await Promise.all(files);
  } catch (error) {
    renderer.dispose();
    throw error;
  }
  const [ground, sites] = await Promise.all([loader.parseAsync(groundData, ''), loader.parseAsync(siteData, '')]);
  groundData = siteData = null;

  // The files carry no normals. Buildings are faceted and the terrain is smoothed here.
  const faceted = new MeshLambertMaterial({vertexColors: true, flatShading: true, side: 2});
  const chosen = faceted.clone();
  chosen.emissive = new Color(0x7a2a12);
  chosen.emissiveIntensity = 0.28;
  const road = new MeshLambertMaterial({vertexColors: true, flatShading: true, side: 2, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4});
  const land = new MeshLambertMaterial({vertexColors: true, side: 2});
  const named = (object, name) => object.getObjectByName(name);
  const meshes = object => { const list = []; object.traverse(o => o.isMesh && list.push(o)); return list; };
  let height = () => 0;
  function finish(mesh, material, cast) {
    mesh.material = material;
    mesh.castShadow = cast;
    mesh.receiveShadow = true;
    if (material === land) mesh.geometry.computeVertexNormals();
    else {
      const up = new Int8Array(mesh.geometry.attributes.position.count * 4);
      for (let i = 1; i < up.length; i += 4) up[i] = 127;
      mesh.geometry.setAttribute('normal', new BufferAttribute(up, 4, true));
    }
  }
  for (const node of ground.scene.children) {
    const material = {terrain: land, roads: road}[node.name] || faceted;
    for (const mesh of meshes(node)) {
      finish(mesh, material, material === faceted);
      if (material === land) height = heightField(mesh.geometry);
    }
  }
  const sea = new Mesh(new PlaneGeometry(120000, 120000).rotateX(-Math.PI / 2), new MeshLambertMaterial({color: 0x5f9da6}));
  sea.position.y = -0.35;
  scene.add(ground.scene, sites.scene, sea);

  const models = new Map();
  for (const p of places) {
    const node = named(sites.scene, 'site-' + p.key);
    if (!node) continue;
    const parts = meshes(node);
    parts.forEach(mesh => { finish(mesh, faceted, true); mesh.userData.key = p.key; });
    const lost = p.status === 'lost';
    node.visible = !lost;
    models.set(p.key, {node, parts, lost});
  }

  const controls = new MapControls(camera, canvas);
  Object.assign(controls, {enableDamping: true, dampingFactor: 0.12, minDistance: 6, maxDistance: 15000,
    maxPolarAngle: 1.52, zoomToCursor: true, screenSpacePanning: false, keyPanSpeed: 22});
  canvas.tabIndex = 0;
  canvas.setAttribute('role', 'img');
  canvas.setAttribute('aria-label', 'Three-dimensional model of Leros. Use the arrow keys to move, plus and minus to zoom, and the comma and full stop to turn.');
  controls.listenToKeyEvents(canvas);
  const labels = document.createElement('div');
  labels.className = 'model-labels';
  labels.setAttribute('aria-hidden', 'true');
  stage.replaceChildren(canvas, labels);

  const tags = new Map();
  for (const p of places) {
    const tag = document.createElement('button');
    tag.type = 'button';
    tag.tabIndex = -1;
    tag.textContent = p.key;
    tag.title = p.name;
    tag.hidden = true;
    tag.addEventListener('click', () => onPick(p.key));
    labels.append(tag);
    const model = models.get(p.key);
    const top = model ? Math.max(...model.parts.map(m => {
      m.updateWorldMatrix(true, false);
      m.geometry.computeBoundingBox();
      return m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld).max.y;
    })) : height(p.x, -p.y) + 6;
    tags.set(p.key, {tag, p, at: new Vector3(p.x, top + 1.5, -p.y)});
  }

  let current, queued = false, flight = null, shadow = {x: 1e9, z: 1e9, r: 1};
  const point = new Vector3();
  function placeLabels(w, h) {
    const taken = [];
    const rows = [...tags.values()].map(row => ({...row, d: row.at.distanceTo(camera.position)})).sort((a, b) =>
      (b.p.key === current) - (a.p.key === current) || a.d - b.d);
    for (const {tag, p, at, d} of rows) {
      const model = models.get(p.key);
      point.copy(at).project(camera);
      const x = (point.x + 1) * w / 2, y = (1 - point.y) * h / 2;
      const active = p.key === current;
      const show = (!model || model.node.visible) && point.z < 1 && (!walk.on || d < 260) && x > 14 && x < w - 14 && y > 14 && y < h - 8 &&
        (active || d < 2600) && taken.every(t => Math.abs(t[0] - x) > 36 || Math.abs(t[1] - y) > 28);
      tag.hidden = !show;
      if (!show) continue;
      taken.push([x, y]);
      tag.classList.toggle('active', active);
      tag.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-100%)`;
    }
  }
  function castShadows(force) {
    const t = walk.on ? camera.position : controls.target;
    const r = walk.on ? Math.min(900, Math.max(80, (t.y - height(t.x, t.z)) * 2)) : Math.min(1300, Math.max(45, camera.position.distanceTo(t) * 0.75));
    const moved = Math.hypot(t.x - shadow.x, t.z - shadow.z);
    if (!force && moved < shadow.r * 0.3 && r / shadow.r < 1.4 && shadow.r / r < 1.7) return;
    shadow = {x: t.x, z: t.z, r};
    sun.target.position.copy(t);
    sun.position.copy(t).add(new Vector3(-0.62, 0.95, 0.5).normalize().multiplyScalar(r * 2.6 + 260));
    const c = sun.shadow.camera;
    Object.assign(c, {left: -r, right: r, top: r, bottom: -r, near: 1, far: r * 5.5 + 700});
    c.updateProjectionMatrix();
    sun.shadow.bias = -0.0004;
    renderer.shadowMap.needsUpdate = true;
  }
  function render(time) {
    queued = false;
    let moving = false;
    if (walk.on) {
      moving = walk.step(time);
      beside();
      castShadows(false);
      renderer.render(scene, camera);
      placeLabels(stage.clientWidth, stage.clientHeight);
      if (moving) invalidate();
      return;
    }
    if (flight) {
      flight.start ??= time;
      const t = Math.min(1, (time - flight.start) / flight.duration), s = t * t * (3 - 2 * t);
      const arc = Math.sin(Math.PI * s) * flight.lift;
      camera.position.lerpVectors(flight.eye0, flight.eye, s);
      controls.target.lerpVectors(flight.target0, flight.target, s);
      camera.position.y += arc;
      camera.fov = flight.angle0 + (flight.angle - flight.angle0) * s;
      if (t < 1) moving = true; else flight = null;
    } else {
      const t = controls.target, floor = height(t.x, t.z), rise = floor - t.y;
      // Keep the pivot near the ground, so that the view climbs hills when panned.
      if (free && Math.abs(rise) > 1.5) { t.y += rise * 0.18; camera.position.y += rise * 0.18; moving = true; }
    }
    const lowest = Math.max(height(camera.position.x, camera.position.z), 0) + 1.6;
    if (camera.position.y < lowest) camera.position.y = lowest;
    if (controls.update()) moving = true;
    const distance = camera.position.distanceTo(controls.target);
    camera.near = Math.min(120, Math.max(0.2, distance * 0.05));
    camera.updateProjectionMatrix();
    castShadows(false);
    renderer.render(scene, camera);
    placeLabels(stage.clientWidth, stage.clientHeight);
    if (moving) invalidate();
  }
  function invalidate() {
    if (!queued) { queued = true; requestAnimationFrame(render); }
  }
  let free = false;
  const solids = [ground.scene, ...[...models.values()].map(m => m.node)].flatMap(meshes);
  const walk = walker({camera, canvas, stage, solids: () => solids, earth: () => solids.filter(m => m.material === land || m.material === road), water: 0.05, words, onChange: invalidate, onLeave() {
    controls.enabled = true;
    const ahead = new Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
    controls.target.copy(camera.position).addScaledVector(ahead.setY(Math.min(ahead.y, -0.25)).normalize(), 60);
    camera.position.y += 25;
    stage.dispatchEvent(new CustomEvent('walkchange', {detail: false}));
  }});
  // Tells the page which buildings one stands in front of, so that it can offer the door. `walknear` carries their keys, the nearest first, and the spot.
  const whose = new Map([...models].flatMap(([key, m]) => meshes(m.node).map(mesh => [mesh, key])));
  let last = '';
  function beside() {
    const [x, , z] = walk.feet, turned = new Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
    const now = [x / 1.5, z / 1.5, turned.x * 4, turned.z * 4, walk.flying].map(Number).map(Math.round).join();
    if (now === last) return;
    last = now;
    const near = new Map();
    if (!walk.flying) for (const a of [0, -0.3, 0.3, -0.6, 0.6, -0.9, 0.9]) for (const b of [0.05, 0.4]) {
      const hit = walk.see(a, b), key = hit && hit.distance < (a ? 18 : 45) && whose.get(hit.mesh);
      if (key) near.set(key, Math.min(near.get(key) ?? 99, hit.distance * (1 + Math.abs(a) * 3)));
    }
    stage.dispatchEvent(new CustomEvent('walknear', {detail: {near: [...near].sort((p, q) => p[1] - q[1]).map(r => r[0]), at: [x, z]}}));
  }
  // Stand before the chosen building, on the side from which its first view looks.
  // `from` is [x, z, look x, look z] for a building that shares its model with a neighbour.
  function step(key, fly, from) {
    const p = places.find(item => item.key === key), model = p && models.get(key), v = p ? viewOf(p) : {eye: camera.position.toArray(), target: controls.target.toArray()};
    let look = v.target, away = 0;
    if (model) {
      const box = new Box3().setFromObject(model.node), size = box.getSize(new Vector3()), mid = box.getCenter(new Vector3());
      look = [mid.x, height(mid.x, mid.z) + Math.min(6, size.y * 0.45), mid.z];
      away = Math.hypot(size.x, size.z) / 2 + Math.max(7, Math.min(24, size.y * 1.4));
    } else if (!p) look = [v.target[0], v.target[1], v.target[2]];
    let at = v.eye;
    if (from) { at = [from[0], height(from[0], from[1]) + 3, from[1]]; look = [from[2], height(from[2], from[3]) + 5, from[3]]; away = 0; }
    flight = null; controls.enabled = false;
    const done = walk.enter({at, look, away: from ? 0 : away || 30, fly});
    stage.dispatchEvent(new CustomEvent('walkchange', {detail: true}));
    castShadows(true);
    return done;
  }
  controls.addEventListener('start', () => { flight = null; free = true; });
  controls.addEventListener('change', invalidate);

  function fly(view, instant) {
    walk.leave();
    const eye = new Vector3(...view.eye), target = new Vector3(...view.target);
    // Portrait screens need a little more distance to hold the same width.
    const wide = Math.max(1, 1.45 / Math.max(camera.aspect, 0.4));
    eye.sub(target).multiplyScalar(Math.min(wide, 2.4)).add(target);
    free = false;
    const far = eye.distanceTo(camera.position);
    const still = instant || matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (still) {
      flight = null;
      camera.position.copy(eye);
      controls.target.copy(target);
      camera.fov = view.angle;
    } else {
      flight = {eye0: camera.position.clone(), eye, target0: controls.target.clone(), target,
        angle0: camera.fov, angle: view.angle, duration: Math.min(2600, 900 + far * 0.6), lift: Math.min(420, far * 0.16)};
    }
    invalidate();
  }
  function viewOf(p) {
    if (views[p.key]) return views[p.key];
    // Places without a published stop get a view from the south-west.
    const y = height(p.x, -p.y) + 4;
    return {eye: [p.x - 46, y + 38, -p.y + 60], target: [p.x, y, -p.y], angle: 32};
  }
  function show(key, instant) {
    const p = places.find(item => item.key === key);
    if (!p) return;
    for (const [k, model] of models) model.parts.forEach(mesh => { mesh.material = k === key && model.lost ? chosen : faceted; });
    current = key;
    if (models.get(key)?.lost && !models.get(key).node.visible) lost(true);
    fly(viewOf(p), instant);
  }
  function lost(on) {
    for (const model of models.values()) if (model.lost) model.node.visible = on;
    castShadows(true);
    invalidate();
    stage.dispatchEvent(new CustomEvent('lostchange', {detail: on}));
  }

  const ray = new Raycaster(), mouse = new Vector2();
  let down;
  canvas.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY, e.timeStamp]; });
  canvas.addEventListener('pointerup', e => {
    if (walk.on || !down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6 || e.timeStamp - down[2] > 600) return;
    const box = canvas.getBoundingClientRect();
    mouse.set((e.clientX - box.left) / box.width * 2 - 1, 1 - (e.clientY - box.top) / box.height * 2);
    ray.setFromCamera(mouse, camera);
    const targets = [...models.values()].filter(m => m.node.visible).flatMap(m => m.parts);
    const hit = ray.intersectObjects(targets, false)[0];
    if (hit) onPick(hit.object.userData.key);
  });
  function orbit(angle) {
    flight = null;
    camera.position.sub(controls.target).applyAxisAngle(new Vector3(0, 1, 0), angle).add(controls.target);
    invalidate();
  }
  function zoom(factor) {
    flight = null;
    const offset = camera.position.clone().sub(controls.target);
    offset.setLength(Math.min(controls.maxDistance, Math.max(controls.minDistance, offset.length() * factor)));
    camera.position.copy(controls.target).add(offset);
    invalidate();
  }
  canvas.addEventListener('keydown', e => {
    if (walk.on) return;
    const action = {'+': () => zoom(0.8), '=': () => zoom(0.8), '-': () => zoom(1.25), ',': () => orbit(-0.2), '.': () => orbit(0.2)}[e.key];
    if (action) { e.preventDefault(); action(); }
  });

  function resize() {
    const w = stage.clientWidth, h = stage.clientHeight;
    if (!w || !h) return;
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    if (walk.on) walk.wide(); else camera.updateProjectionMatrix();
    invalidate();
  }
  new ResizeObserver(resize).observe(stage);
  resize();
  return {show, lost, orbit, zoom, walk: step, walker: walk, view: key => fly(views[key]), info: () => ({...renderer.info.render, eye: camera.position.toArray(), target: controls.target.toArray(), models: models.size})};
}
