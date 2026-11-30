// Shared map plumbing: projection, pan and zoom, land and water. Each map defines D and draw().
const cv=document.getElementById("c"),ctx=cv.getContext("2d");
const reduce=matchMedia("(prefers-reduced-motion:reduce)").matches;
let W=0,H=0,dpr=1,dirty=true,view={k:1,cx:0,cy:0},home=null;
const lonMin=Math.min(...D.lon),lonMax=Math.max(...D.lon),latMin=Math.min(...D.lat),latMax=Math.max(...D.lat);
const cos0=Math.cos((latMin+latMax)/2*Math.PI/180);
const proj=(lon,lat)=>[(lon-(lonMin+lonMax)/2)*cos0*view.k+view.cx,-(lat-(latMin+latMax)/2)*view.k+view.cy];
const zoomScale=()=>Math.pow(view.k/home.k,.35);
const ease=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2;
const clamp01=x=>Math.max(0,Math.min(1,x));
const quantile=(a,p)=>{const s=[...a].sort((x,y)=>x-y);return s[Math.floor(p*(s.length-1))]};
function fit(){const w=(lonMax-lonMin)*cos0,h=latMax-latMin,k=Math.min((W-(W>900?420:60))/w,(H-150)/h);
 view={k:k,cx:W/2+(W>900?-10:0),cy:H/2-24};home={...view}}
function resize(){dpr=Math.min(window.devicePixelRatio||1,2);W=cv.clientWidth;H=cv.clientHeight;
 cv.width=W*dpr;cv.height=H*dpr;ctx.setTransform(dpr,0,0,dpr,0,0);fit();dirty=true}
window.addEventListener("resize",resize);
function drawLand(){
 ctx.lineWidth=1.2;ctx.strokeStyle="rgba(170,200,230,.7)";ctx.fillStyle="#1c2836";
 for(const c of D.outlines)for(const ring of c.rings){ctx.beginPath();
  ring.forEach(([x,y],i)=>{const[p,q]=proj(x,y);i?ctx.lineTo(p,q):ctx.moveTo(p,q)});ctx.closePath();ctx.fill();ctx.stroke()}}
function drawLabels(){
 const[ox,oy]=proj(-123.55,37.35);ctx.fillStyle="rgba(150,190,230,.55)";ctx.font="italic 13px system-ui";ctx.textAlign="center";ctx.fillText("Pacific Ocean",ox,oy);
 ctx.fillStyle="rgba(215,228,242,.8)";ctx.font="11px system-ui";
 for(const [n,[x,y]] of Object.entries(D.centers)){const[p,q]=proj(x,y);ctx.fillText(n.toUpperCase(),p,q)}}
let drag=null;
cv.addEventListener("pointerdown",e=>{drag={x:e.clientX,y:e.clientY};cv.classList.add("drag");cv.setPointerCapture(e.pointerId)});
cv.addEventListener("pointerup",()=>{drag=null;cv.classList.remove("drag")});
cv.addEventListener("pointermove",e=>{if(drag){view.cx+=e.clientX-drag.x;view.cy+=e.clientY-drag.y;drag={x:e.clientX,y:e.clientY};dirty=true}});
cv.addEventListener("wheel",e=>{e.preventDefault();const r=cv.getBoundingClientRect(),mx=e.clientX-r.left,my=e.clientY-r.top;
 const fz=Math.exp(-e.deltaY*.0015),k2=Math.max(home.k*.7,Math.min(home.k*30,view.k*fz)),g=k2/view.k;
 view.cx=mx-(mx-view.cx)*g;view.cy=my-(my-view.cy)*g;view.k=k2;dirty=true},{passive:false});
function hexToRgb(h){return[1,3,5].map(i=>parseInt(h.slice(i,i+2),16))}
function mix(a,b,t){const A=hexToRgb(a),B=hexToRgb(b);return`rgb(${A.map((v,i)=>Math.round(v+(B[i]-v)*t)).join(",")})`}
