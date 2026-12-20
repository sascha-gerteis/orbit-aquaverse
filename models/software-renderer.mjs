// Canvas renderer for browsers without WebGL. Uses the same real 3D geometry and camera.
// OrbitControls, picking, camera presets and layers continue to work.
import * as THREE from './vendor/three.module.min.js';
export class SoftwareRenderer{
 constructor(){this.domElement=document.createElement('canvas');this.ctx=this.domElement.getContext('2d',{alpha:false});this.shadowMap={};this.size=[1,1];this.pixel=1;this.cache=new WeakMap();this.lastSignature='';this.lastAt=0;}
 setPixelRatio(r){this.pixel=Math.min(r,1.25)}
 setSize(w,h){this.size=[w,h];this.domElement.width=w*this.pixel;this.domElement.height=h*this.pixel;this.domElement.style.width=w+'px';this.domElement.style.height=h+'px';this.lastSignature='';}
 render(scene,camera){
  const signature=[...camera.position.toArray(),...camera.quaternion.toArray(),...scene.children.filter(x=>x.isMesh).map(x=>x.visible?1:0)].map(x=>typeof x==='number'?x.toFixed(2):x).join(',');const now=performance.now();if(signature===this.lastSignature||now-this.lastAt<110)return;this.lastAt=now;this.lastSignature=signature;
  scene.updateMatrixWorld();camera.updateMatrixWorld();const mvp=new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);const e=mvp.elements,w=this.domElement.width,h=this.domElement.height,ctx=this.ctx;ctx.fillStyle='#dce9e5';ctx.fillRect(0,0,w,h);const triangles=[];
  const light=new THREE.Vector3(-.4,.85,.3).normalize();
  for(const mesh of scene.children){if(!mesh.isMesh||!mesh.visible||mesh.geometry.type==='PlaneGeometry')continue;let item=this.cache.get(mesh);if(!item){const geometry=mesh.geometry.index?mesh.geometry.toNonIndexed():mesh.geometry;const a=geometry.attributes.position.array,c=mesh.material.color,base=[c.r,c.g,c.b];item=[];
    for(let i=0;i<a.length;i+=9){const A=new THREE.Vector3(a[i],a[i+1],a[i+2]),B=new THREE.Vector3(a[i+3],a[i+4],a[i+5]),C=new THREE.Vector3(a[i+6],a[i+7],a[i+8]),n=B.clone().sub(A).cross(C.clone().sub(A)).normalize();const lum=.67+Math.max(0,n.dot(light))*.3;const color=new THREE.Color(base[0]*lum,base[1]*lum,base[2]*lum);item.push({v:Array.from(a.slice(i,i+9)),color:'#'+color.getHexString(THREE.SRGBColorSpace)});}
    this.cache.set(mesh,item);
   }
   for(const t of item){const q=[];let behind=false,depth=0;for(let i=0;i<9;i+=3){const x=t.v[i],y=t.v[i+1],z=t.v[i+2],d=e[3]*x+e[7]*y+e[11]*z+e[15];if(d<=0){behind=true;break;}q.push(((e[0]*x+e[4]*y+e[8]*z+e[12])/d*.5+.5)*w,(-(e[1]*x+e[5]*y+e[9]*z+e[13])/d*.5+.5)*h);depth+=(e[2]*x+e[6]*y+e[10]*z+e[14])/d;}
    if(behind)continue;if((q[2]-q[0])*(q[5]-q[1])-(q[3]-q[1])*(q[4]-q[0])>=0)continue;
    if(Math.max(q[0],q[2],q[4])<0||Math.min(q[0],q[2],q[4])>w||Math.max(q[1],q[3],q[5])<0||Math.min(q[1],q[3],q[5])>h)continue;
    triangles.push({q,depth,color:t.color,tier:mesh.userData.floor?0:mesh.userData.layer==='paths'?1:mesh.userData.layer==='water'?2:3});
   }
  }
  triangles.sort((a,b)=>a.tier-b.tier||b.depth-a.depth);for(const t of triangles){const q=t.q;ctx.fillStyle=t.color;ctx.beginPath();ctx.moveTo(q[0],q[1]);ctx.lineTo(q[2],q[3]);ctx.lineTo(q[4],q[5]);ctx.closePath();ctx.fill();}
 }
}
