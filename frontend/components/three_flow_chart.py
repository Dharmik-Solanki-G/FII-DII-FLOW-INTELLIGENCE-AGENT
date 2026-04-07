# frontend/components/three_flow_chart.py

import streamlit as st
import streamlit.components.v1 as components
import json


def render_three_flow_chart(flow_data: list, height: int = 450):
    """
    Renders 3D bar chart using Three.js r128.
    flow_data: list of dicts with keys: date, fii_net_value, dii_net_value, net_combined
    FII bars = Blue (#4A9EFF)
    DII bars = Green (#00C851)
    NET bars = White (#E8EDF2)
    """

    data_json = json.dumps(flow_data[-30:])  # Last 30 days max

    html_code = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  body {{ margin: 0; background: #0a0e14; overflow: hidden; }}
  canvas {{ display: block; }}
  #info {{
    position: absolute; top: 10px; left: 10px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px; color: #FF9900;
    background: rgba(10,14,20,0.8);
    padding: 8px 12px;
    border: 1px solid #1e2d40;
    border-top: 2px solid #FF9900;
    z-index: 10;
  }}
  #legend {{
    position: absolute; bottom: 10px; left: 10px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10px; color: #7A9BC0;
    display: flex; gap: 16px;
    z-index: 10;
  }}
  .leg-item {{ display: flex; align-items: center; gap: 4px; }}
  .leg-dot {{ width: 10px; height: 10px; border-radius: 2px; }}
  #tooltip {{
    position: absolute; display: none;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10px; color: #FF9900;
    background: rgba(10,14,20,0.95);
    padding: 8px 10px;
    border: 1px solid #FF9900;
    pointer-events: none;
    z-index: 20;
  }}
</style>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;700&display=swap" rel="stylesheet">
</head>
<body>
<div id="info">FII/DII FLOW ANALYSIS — 30D<br><span style="font-size:9px;color:#4A6080">DRAG TO ROTATE • SCROLL TO ZOOM</span></div>
<div id="legend">
  <div class="leg-item"><div class="leg-dot" style="background:#4A9EFF"></div>FII NET</div>
  <div class="leg-item"><div class="leg-dot" style="background:#00C851"></div>DII NET</div>
  <div class="leg-item"><div class="leg-dot" style="background:#E8EDF2"></div>COMBINED</div>
</div>
<div id="tooltip"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const DATA = {data_json};

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0e14);
scene.fog = new THREE.FogExp2(0x0a0e14, 0.012);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 1000);
camera.position.set(25, 20, 35);
camera.lookAt(15, 0, 0);

const renderer = new THREE.WebGLRenderer({{ antialias: true }});
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(window.devicePixelRatio);
renderer.shadowMap.enabled = true;
document.body.appendChild(renderer.domElement);

// Lighting
const ambientLight = new THREE.AmbientLight(0x1a2a40, 3);
scene.add(ambientLight);
const dirLight = new THREE.DirectionalLight(0xFF9900, 0.8);
dirLight.position.set(10, 20, 10);
dirLight.castShadow = true;
scene.add(dirLight);
const blueLight = new THREE.PointLight(0x4A9EFF, 1, 30);
blueLight.position.set(0, 10, 0);
scene.add(blueLight);

// Grid floor
const gridHelper = new THREE.GridHelper(60, 30, 0x1e2d40, 0x141c28);
scene.add(gridHelper);

// Ground
const groundGeo = new THREE.PlaneGeometry(60, 60);
const groundMat = new THREE.MeshLambertMaterial({{ color: 0x0a0e14, transparent: true, opacity: 0.5 }});
const ground = new THREE.Mesh(groundGeo, groundMat);
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);

// Normalize
const maxAbs = Math.max(
    ...DATA.map(d => Math.abs(d.fii_net_value || 0)),
    ...DATA.map(d => Math.abs(d.dii_net_value || 0)),
    ...DATA.map(d => Math.abs(d.net_combined || 0)),
    1
);
const scale = 12 / maxAbs;

// Materials
const fiiMatPos = new THREE.MeshPhongMaterial({{ color: 0x4A9EFF, emissive: 0x1A2A4A, shininess: 80 }});
const fiiMatNeg = new THREE.MeshPhongMaterial({{ color: 0xFF4444, emissive: 0x4A0000, shininess: 80 }});
const diiMatPos = new THREE.MeshPhongMaterial({{ color: 0x00C851, emissive: 0x003A18, shininess: 80 }});
const diiMatNeg = new THREE.MeshPhongMaterial({{ color: 0xFF8800, emissive: 0x3A2000, shininess: 80 }});
const netMatPos = new THREE.MeshPhongMaterial({{ color: 0xE8EDF2, emissive: 0x303840, shininess: 60, transparent: true, opacity: 0.85 }});
const netMatNeg = new THREE.MeshPhongMaterial({{ color: 0xAAAAAA, emissive: 0x222222, shininess: 60, transparent: true, opacity: 0.85 }});

const barWidth = 0.4;
const barGap = 1.5;
const allBars = [];

DATA.forEach((d, i) => {{
    const x = i * barGap;

    const bars = [
        {{ val: d.fii_net_value || 0, offset: -0.5, matPos: fiiMatPos, matNeg: fiiMatNeg, label: 'FII' }},
        {{ val: d.dii_net_value || 0, offset: 0, matPos: diiMatPos, matNeg: diiMatNeg, label: 'DII' }},
        {{ val: d.net_combined || 0, offset: 0.5, matPos: netMatPos, matNeg: netMatNeg, label: 'NET' }},
    ];

    bars.forEach(b => {{
        const h = Math.max(Math.abs(b.val) * scale, 0.05);
        const geo = new THREE.BoxGeometry(barWidth, h, barWidth);
        const mat = b.val >= 0 ? b.matPos : b.matNeg;
        const mesh = new THREE.Mesh(geo, mat);
        mesh.position.set(x + b.offset, (b.val >= 0 ? h / 2 : -h / 2), 0);
        mesh.castShadow = true;
        mesh.userData = {{ date: d.date, value: b.val, label: b.label }};
        scene.add(mesh);
        allBars.push(mesh);

        const glowGeo = new THREE.BoxGeometry(barWidth + 0.05, 0.05, barWidth + 0.05);
        const glowMat = new THREE.MeshBasicMaterial({{ color: mat.color, transparent: true, opacity: 0.6 }});
        const glow = new THREE.Mesh(glowGeo, glowMat);
        glow.position.set(x + b.offset, b.val >= 0 ? h : -h, 0);
        scene.add(glow);
    }});

    if (i % 5 === 0) {{
        const canvas = document.createElement('canvas');
        canvas.width = 128; canvas.height = 32;
        const ctx = canvas.getContext('2d');
        ctx.font = '11px IBM Plex Mono';
        ctx.fillStyle = '#4A6080';
        const dateStr = (d.date || '').slice(5);
        ctx.fillText(dateStr, 4, 22);
        const texture = new THREE.CanvasTexture(canvas);
        const labelGeo = new THREE.PlaneGeometry(2, 0.5);
        const labelMat = new THREE.MeshBasicMaterial({{ map: texture, transparent: true, side: THREE.DoubleSide }});
        const label = new THREE.Mesh(labelGeo, labelMat);
        label.position.set(x, -1.2, 0);
        label.rotation.x = -Math.PI / 6;
        scene.add(label);
    }}
}});

// Zero line
const zeroGeo = new THREE.BoxGeometry(DATA.length * barGap, 0.02, 0.5);
const zeroMat = new THREE.MeshBasicMaterial({{ color: 0xFF9900, transparent: true, opacity: 0.4 }});
const zeroLine = new THREE.Mesh(zeroGeo, zeroMat);
zeroLine.position.set((DATA.length * barGap) / 2 - barGap / 2, 0, 0);
scene.add(zeroLine);

// Manual orbit controls
let isDragging = false;
let prevMouse = {{ x: 0, y: 0 }};
let theta = 0.5, phi = 0.4, radius = 50;

renderer.domElement.addEventListener('mousedown', e => {{ isDragging = true; prevMouse = {{x: e.clientX, y: e.clientY}}; }});
renderer.domElement.addEventListener('mouseup', () => {{ isDragging = false; }});
renderer.domElement.addEventListener('mousemove', e => {{
    if (!isDragging) return;
    const dx = e.clientX - prevMouse.x;
    const dy = e.clientY - prevMouse.y;
    theta -= dx * 0.01;
    phi = Math.max(0.1, Math.min(1.4, phi - dy * 0.01));
    prevMouse = {{x: e.clientX, y: e.clientY}};
    const cx = DATA.length * barGap / 2;
    camera.position.x = cx + radius * Math.sin(theta) * Math.cos(phi);
    camera.position.y = radius * Math.sin(phi);
    camera.position.z = radius * Math.cos(theta) * Math.cos(phi);
    camera.lookAt(cx, 2, 0);
}});
renderer.domElement.addEventListener('wheel', e => {{
    radius = Math.max(20, Math.min(80, radius + e.deltaY * 0.05));
    const cx = DATA.length * barGap / 2;
    camera.position.x = cx + radius * Math.sin(theta) * Math.cos(phi);
    camera.position.y = radius * Math.sin(phi);
    camera.position.z = radius * Math.cos(theta) * Math.cos(phi);
    camera.lookAt(cx, 2, 0);
}});

// Raycaster for tooltips
const raycaster = new THREE.Raycaster();
const mouse = new THREE.Vector2();
const tooltip = document.getElementById('tooltip');

renderer.domElement.addEventListener('mousemove', e => {{
    if (isDragging) {{ tooltip.style.display = 'none'; return; }}
    mouse.x = (e.clientX / window.innerWidth) * 2 - 1;
    mouse.y = -(e.clientY / window.innerHeight) * 2 + 1;
    raycaster.setFromCamera(mouse, camera);
    const intersects = raycaster.intersectObjects(allBars);
    if (intersects.length > 0) {{
        const obj = intersects[0].object;
        const ud = obj.userData;
        tooltip.innerHTML = `${{ud.label}} | ${{ud.date}}<br>₹${{ud.value.toLocaleString()}} Cr`;
        tooltip.style.display = 'block';
        tooltip.style.left = (e.clientX + 12) + 'px';
        tooltip.style.top = (e.clientY - 30) + 'px';
    }} else {{
        tooltip.style.display = 'none';
    }}
}});

function animate() {{
    requestAnimationFrame(animate);
    renderer.render(scene, camera);
}}
animate();

window.addEventListener('resize', () => {{
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
}});
</script>
</body>
</html>
"""

    components.html(html_code, height=height, scrolling=False)
