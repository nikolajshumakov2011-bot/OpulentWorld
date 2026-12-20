import * as THREE from 'three';
import * as CANNON from 'cannon-es';

// Если открыто внутри Telegram — растянем на весь экран
if (window.Telegram && window.Telegram.WebApp) {
  window.Telegram.WebApp.expand();
}

// 1. Сцена и рендерер
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87ceeb);

const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 100);
camera.position.set(0, 8, 14);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

// 2. Свет (реалистичные тени)
const sun = new THREE.DirectionalLight(0xffffff, 2.5);
sun.position.set(10, 20, 8);
sun.castShadow = true;
sun.shadow.mapSize.width = 2048;
sun.shadow.mapSize.height = 2048;
sun.shadow.camera.left = -25;
sun.shadow.camera.right = 25;
sun.shadow.camera.top = 25;
sun.shadow.camera.bottom = -25;
scene.add(sun);
scene.add(new THREE.HemisphereLight(0xbfe3ff, 0x8a7a55, 0.8));

// 3. Пол: меш для графики + тело для физики
const groundMesh = new THREE.Mesh(
  new THREE.PlaneGeometry(50, 50),
  new THREE.MeshStandardMaterial({ color: 0x3e8e41 })
);
groundMesh.rotation.x = -Math.PI / 2;
groundMesh.receiveShadow = true;
scene.add(groundMesh);

const world = new CANNON.World({ gravity: new CANNON.Vec3(0, -9.82, 0) });
const groundBody = new CANNON.Body({
  mass: 0, // 0 = неподвижный объект
  shape: new CANNON.Plane(),
});
groundBody.quaternion.setFromEuler(-Math.PI / 2, 0, 0);
world.addBody(groundBody);

// Материал для пружинистых отскоков
const ballMaterial = new CANNON.Material('ball');
const contact = new CANNON.ContactMaterial(ballMaterial, groundBody.material || new CANNON.Material(), {
  friction: 0.3,
  restitution: 0.7, // упругость отскока
});
world.addContactMaterial(contact);

// 4. Список шаров
const balls = [];

// 5. Создание шара по клику
function spawnBall(x, z) {
  const radius = 0.6 + Math.random() * 0.6;

  const mesh = new THREE.Mesh(
    new THREE.SphereGeometry(radius, 32, 32),
    new THREE.MeshStandardMaterial({
      color: new THREE.Color().setHSL(Math.random(), 0.8, 0.55),
      roughness: 0.25,
      metalness: 0.1,
    })
  );
  mesh.castShadow = true;
  scene.add(mesh);

  const body = new CANNON.Body({
    mass: 1,
    shape: new CANNON.Sphere(radius),
    material: ballMaterial,
  });
  body.position.set(x, 10, z);
  world.addBody(body);

  balls.push({ mesh, body });
}

window.addEventListener('pointerdown', (e) => {
  const x = (Math.random() - 0.5) * 12;
  const z = (Math.random() - 0.5) * 12;
  spawnBall(x, z);
});

// Стартовый шар, чтобы было на что посмотреть сразу
spawnBall(0, 0);

// 6. Игровой цикл: физика -> графика, 60 раз в секунду
const timeStep = 1 / 60;
function animate() {
  requestAnimationFrame(animate);
  world.step(timeStep);

  for (const b of balls) {
    b.mesh.position.copy(b.body.position);
    b.mesh.quaternion.copy(b.body.quaternion);
  }

  renderer.render(scene, camera);
}
animate();

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});