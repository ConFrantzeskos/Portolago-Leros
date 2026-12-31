// One building, walked inside and out. The light is worked out beforehand by pipeline/vision/walk/bake.py and lies in the colours.
import {AgXToneMapping, BackSide, Color, DirectionalLight, DoubleSide, Mesh, MeshLambertMaterial, PCFSoftShadowMap, PerspectiveCamera, Scene, ShaderMaterial, SphereGeometry, WebGLRenderer} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {walker} from './walker.js';

export async function open({stage, file, start, stops = [], onProgress = () => {}, onLeave, words, sun, strength, exposure = 1.7, reach = 34}) {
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
  lamp.shadow.mapSize.setScalar(phone ? 2048 : 4096); cam.left = cam.bottom = -reach; cam.right = cam.top = reach; cam.near = 1; cam.far = 140;
  lamp.shadow.bias = -0.0004; lamp.shadow.normalBias = 0.03;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = PCFSoftShadowMap; renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = true;
  scene.add(lamp);
  const lit = new MeshLambertMaterial({vertexColors: true, side: DoubleSide, shadowSide: DoubleSide});
  lit.onBeforeCompile = s => {
    s.uniforms.sunlight = {value: new Color(...strength)};
    s.vertexShader = 'attribute vec4 color_1; varying vec3 vSoft;\n' + s.vertexShader.replace('#include <color_vertex>', '#include <color_vertex>\nvSoft = color_1.rgb * color_1.rgb * 4.0;');
    s.fragmentShader = 'varying vec3 vSoft; uniform vec3 sunlight;\n' + s.fragmentShader
      .replace('#include <color_fragment>', 'diffuseColor.rgb = vColor.rgb * vColor.rgb;')
      .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;')
      .replace('#include <opaque_fragment>', `float shade = getShadow(directionalShadowMap[0], directionalLightShadows[0].shadowMapSize, directionalLightShadows[0].shadowIntensity, directionalLightShadows[0].shadowBias, directionalLightShadows[0].shadowRadius, vDirectionalShadowCoord[0]);
        outgoingLight = diffuseColor.rgb * (vSoft + sunlight * shade * max(dot(normal, directionalLights[0].direction), 0.0));
        #include <opaque_fragment>`);
  };
  const solids = [];
  gltf.scene.traverse(o => { if (o.isMesh) { o.material = lit; o.castShadow = o.receiveShadow = true; solids.push(o); } });
  const sky = new Mesh(new SphereGeometry(300, 32, 16), new ShaderMaterial({side: BackSide, depthWrite: false, toneMapped: false,
    vertexShader: 'varying float h; void main(){ h = normalize(position).y; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'varying float h; void main(){ vec3 c = mix(vec3(0.80,0.87,0.90), vec3(0.27,0.47,0.72), pow(clamp(h, 0.0, 1.0), 0.55)); gl_FragColor = vec4(c, 1.0); }'}));
  scene.add(gltf.scene, sky);
  scene.background = new Color(0xcfdfe0);
  stage.replaceChildren(canvas);
  let queued = false;
  const invalidate = () => { if (!queued) { queued = true; requestAnimationFrame(render); } };
  const walk = walker({camera, canvas, stage, solids: () => solids, words, onChange: invalidate, onLeave});
  function render(time) {
    queued = false;
    const moving = walk.step(time);
    sky.position.copy(camera.position);
    renderer.render(scene, camera);
    if (moving) invalidate();
  }
  function resize() {
    const w = stage.clientWidth, h = stage.clientHeight;
    if (!w || !h) return;
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); renderer.setSize(w, h, false);
    camera.aspect = w / h; walk.wide(); invalidate();
  }
  const go = (n = 0) => walk.enter({...(n ? stops[n - 1] : start), here: true});
  new ResizeObserver(resize).observe(stage); resize(); go();
  return {go, walker: walk, info: () => ({...renderer.info.render})};
}
