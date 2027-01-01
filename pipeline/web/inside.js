// One building, walked inside and out. The light is worked out beforehand by pipeline/vision/walk/bake.py and lies in the colours.
import {AgXToneMapping, BackSide, Box3, Color, DirectionalLight, DoubleSide, Mesh, MeshLambertMaterial, PCFSoftShadowMap, PerspectiveCamera, Scene, ShaderMaterial, SphereGeometry, Vector3, WebGLRenderer} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {walker} from './walker.js';

// The grain of plaster and stone, finer than the corners can carry. It fades before it would shimmer.
const GRAIN = `
float dot3(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float drift(vec3 p) { vec3 i = floor(p), f = fract(p); f *= f * (3.0 - 2.0 * f);
  return mix(mix(mix(dot3(i), dot3(i + vec3(1,0,0)), f.x), mix(dot3(i + vec3(0,1,0)), dot3(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(dot3(i + vec3(0,0,1)), dot3(i + vec3(1,0,1)), f.x), mix(dot3(i + vec3(0,1,1)), dot3(i + vec3(1,1,1)), f.x), f.y), f.z) - 0.5; }
float grain(vec3 p, float far) {
  return 1.0 + 0.10 * drift(p * 2.3) + 0.10 * drift(p * 17.0) * smoothstep(22.0, 8.0, far) + 0.16 * drift(p * 110.0) * smoothstep(6.0, 1.5, far); }
`;

export async function open({stage, file, start, stops = [], onProgress = () => {}, onMove, onLeave, words, sun, strength, exposure = 1.7}) {
  const answer = await fetch(file);
  if (!answer.ok) throw new Error(file + ' ' + answer.status);
  const parts = []; let size = 0;
  if (answer.body) for (const r = answer.body.getReader(); ;) { const {done, value} = await r.read(); if (done) break; parts.push(value); onProgress(size += value.length); }
  const data = parts.length ? await new Blob(parts).arrayBuffer() : await answer.arrayBuffer();
  const canvas = document.createElement('canvas');
  canvas.tabIndex = 0; canvas.setAttribute('role', 'img'); canvas.setAttribute('aria-label', words.label);
  const renderer = new WebGLRenderer({canvas, antialias: true, powerPreference: 'high-performance'});
  renderer.toneMapping = AgXToneMapping; renderer.toneMappingExposure = exposure;
  const scene = new Scene(), camera = new PerspectiveCamera(62, 1, 0.1, 400);
  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(data, '');
  // The sun is drawn here, once, so that its shadows are sharp. The soft light of sky and sunlit walls comes with the file.
  const lamp = new DirectionalLight(0xffffff, 1);
  lamp.position.set(...sun).multiplyScalar(60); lamp.castShadow = true;
  const phone = matchMedia('(pointer: coarse)').matches, cam = lamp.shadow.camera;
  lamp.shadow.mapSize.setScalar(phone ? 2048 : 4096);
  lamp.shadow.bias = -0.0004; lamp.shadow.normalBias = 0.03;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = PCFSoftShadowMap; renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = true;
  scene.add(lamp);
  const lit = new MeshLambertMaterial({vertexColors: true, side: DoubleSide, shadowSide: DoubleSide});
  // A file that holds the light of both faces shows the one that is looked at.
  // `centroid`: where an edge covers only part of a point of the picture, the light is read on the face itself, not beyond its edge.
  gltf.scene.traverse(o => { if (o.isMesh && o.geometry.attributes.color_2) lit.defines = {BOTH: 1}; });
  lit.onBeforeCompile = s => {
    s.uniforms.sunlight = {value: new Color(...strength)};
    s.vertexShader = '#undef varying\n#define varying centroid out\nattribute vec4 color_1; varying vec3 vSoft, vAt;\n#ifdef BOTH\nattribute vec4 color_2; varying vec3 vBack;\n#endif\n' + s.vertexShader.replace('#include <color_vertex>', '#include <color_vertex>\nvSoft = color_1.rgb * color_1.rgb * 4.0;\n#ifdef BOTH\nvBack = color_2.rgb * color_2.rgb * 4.0;\n#endif\nvAt = (modelMatrix * vec4(position, 1.0)).xyz;');
    s.fragmentShader = '#undef varying\n#define varying centroid in\nvarying vec3 vSoft, vAt; uniform vec3 sunlight;\n#ifdef BOTH\nvarying vec3 vBack;\n#endif\n' + GRAIN + s.fragmentShader
      .replace('#include <color_fragment>', 'diffuseColor.rgb = vColor.rgb * vColor.rgb * grain(vAt, length(vViewPosition));')
      .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal), soft = vSoft;\n#ifdef BOTH\nif (!gl_FrontFacing) { normal = -normal; soft = vBack; }\n#endif\nvec3 nonPerturbedNormal = normal;')
      .replace('#include <opaque_fragment>', `float shade = getShadow(directionalShadowMap[0], directionalLightShadows[0].shadowMapSize, directionalLightShadows[0].shadowIntensity, directionalLightShadows[0].shadowBias, directionalLightShadows[0].shadowRadius, vDirectionalShadowCoord[0]);
        outgoingLight = diffuseColor.rgb * (soft + sunlight * shade * max(dot(normal, directionalLights[0].direction), 0.0));
        #include <opaque_fragment>`);
  };
  const solids = [];
  gltf.scene.traverse(o => { if (o.isMesh) { o.material = lit; o.castShadow = o.receiveShadow = true; solids.push(o); } });
  // The shadow picture is cut to what stands above the ground, as the sun sees it, so that the far end of a long building is covered too.
  const seen = new Box3(), spot = new Vector3(), low = start.at[1] - 1.3;
  cam.position.copy(lamp.position); cam.lookAt(0, 0, 0); cam.updateMatrixWorld(); gltf.scene.updateMatrixWorld(true);
  for (const o of solids) for (let i = 0, at = o.geometry.attributes.position; i < at.count; i += 7) {
    spot.fromBufferAttribute(at, i).applyMatrix4(o.matrixWorld); if (spot.y > low) seen.expandByPoint(spot.applyMatrix4(cam.matrixWorldInverse));
  }
  Object.assign(cam, {left: seen.min.x - 1, right: seen.max.x + 1, bottom: seen.min.y - 1, top: seen.max.y + 1, near: -seen.max.z - 2, far: -seen.min.z + 20}); cam.updateProjectionMatrix();
  const sky = new Mesh(new SphereGeometry(300, 32, 16), new ShaderMaterial({side: BackSide, depthWrite: false, toneMapped: false,
    vertexShader: 'varying float h; void main(){ h = normalize(position).y; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'varying float h; void main(){ vec3 c = mix(vec3(0.80,0.87,0.90), vec3(0.27,0.47,0.72), pow(clamp(h, 0.0, 1.0), 0.55)); gl_FragColor = vec4(c, 1.0); }'}));
  scene.add(gltf.scene, sky);
  scene.background = new Color(0xcfdfe0);
  stage.replaceChildren(canvas);
  let queued = false;
  const invalidate = () => { if (!queued) { queued = true; requestAnimationFrame(render); } };
  const walk = walker({camera, canvas, stage, solids: () => solids, words, onChange: invalidate, onLeave});
  // The eye gets used to a dark room. Twenty looks into the picture say how much soft light there is.
  let open = 0, due = 0;
  function eye(time) {
    if (time > due) {
      due = time + 300; const seen = [];
      for (const x of [-0.8, -0.4, 0, 0.4, 0.8]) for (const y of [-0.6, -0.2, 0.2, 0.6]) {
        const h = walk.see(x, y), g = h?.mesh.geometry.attributes, c = g && (h.back && g.color_2 || g.color_1);
        seen.push(h ? 4 * c.getY(h.face.a) ** 2 : 0.9);
      }
      eye.to = exposure * Math.min(10, Math.max(0.75, (0.4 / Math.max(0.01, seen.sort((a, b) => a - b)[8])) ** 0.7));
      if (!open) open = eye.to;
    }
    open += (eye.to - open) * 0.05; renderer.toneMappingExposure = open;
    return Math.abs(eye.to - open) > 0.02;
  }
  function render(time) {
    queued = false;
    const moving = walk.step(time), adapting = eye(time);
    sky.position.copy(camera.position);
    renderer.render(scene, camera);
    onMove?.({feet: walk.feet, yaw: walk.yaw});
    if (moving || adapting) invalidate();
  }
  function resize() {
    const w = stage.clientWidth, h = stage.clientHeight;
    if (!w || !h) return;
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); renderer.setSize(w, h, false);
    camera.aspect = w / h; walk.wide(); invalidate();
  }
  const go = (n = 0) => (open = due = 0) || walk.enter({...(n ? stops[n - 1] : start), here: true});
  new ResizeObserver(resize).observe(stage); resize(); go();
  // To a spot on the map, still facing the same way.
  const jump = (x, floor, z) => { const y = floor + 1.62, t = walk.yaw; open = due = 0; return walk.enter({at: [x, y, z], look: [x - Math.sin(t), y, z - Math.cos(t)], here: true}); };
  // Shown round: every stop in turn, a few slow steps and a turn of the head, and a fade to the next. A key, a click or a finger stops it where it is.
  let round = null;
  const veil = document.createElement('div'); veil.className = 'veil'; stage.append(veil);
  function tour(onStop, each = 8000) {
    endTour();
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches, me = round = {n: 0, onStop}, quit = e => { if (!(e.target instanceof Element && e.target.closest('[data-tour]'))) endTour(); };
    me.off = () => { ['keydown', 'pointerdown', 'wheel'].forEach(t => removeEventListener(t, quit, true)); clearTimeout(me.wait); cancelAnimationFrame(me.frame); walk.stroll(0); veil.style.opacity = 0; };
    ['keydown', 'pointerdown', 'wheel'].forEach(t => addEventListener(t, quit, true));
    const next = () => {
      if (me !== round) return;
      if (me.n >= stops.length) return endTour();
      veil.style.opacity = 0; go(++me.n); onStop?.(me.n);
      const from = walk.yaw, tilt = walk.pitch, began = performance.now(), turn = (me.n % 2 ? 1 : -1) * 0.34;
      if (!still) {
        walk.stroll(0.2);
        const swing = now => { if (me !== round) return; const t = Math.min(1, (now - began) / each); walk.face(from + turn * (0.5 - 0.5 * Math.cos(Math.PI * t) - 0.5 * t), tilt); me.frame = requestAnimationFrame(swing); };
        me.frame = requestAnimationFrame(swing);
      }
      me.wait = setTimeout(() => { veil.style.opacity = 1; me.wait = setTimeout(() => { cancelAnimationFrame(me.frame); next(); }, 450); }, each);
    };
    next();
  }
  function endTour() { const me = round; round = null; me?.off(); me?.onStop?.(0); }
  return {go, jump, tour, endTour, get touring() { return !!round; }, walker: walk, info: () => ({...renderer.info.render, exposure: open})};
}
