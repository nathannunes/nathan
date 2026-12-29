/* Original SF-26 launch-spec illustration. Geometry modeled for this site from
   Formula 1's 2026 launch gallery, not an imported mesh. No official decals. */
window.nightshiftBuildSF26 = function buildSF26() {
  'use strict';
  const faces = [];
  const red=[230,17,39], redLit=[248,43,59], redShade=[145,12,31], redDark=[103,9,25];
  const white=[247,238,222], whiteShade=[193,199,208], whiteEdge=[214,216,218];
  const carbon=[39,43,54], carbonEdge=[64,68,79], black=[22,23,29], voidBlack=[7,9,14];
  const rubber=[37,40,48], rubberSide=[48,51,61], hub=[66,72,84], alloy=[143,153,168], titanium=[170,161,154];
  const face=(color,points,shine=0)=>faces.push({color,points,shine});
  function shell(stations,palette,segments=16,cap=true){
    const belt=([x,w,bottom,top])=>Array.from({length:segments},(_,i)=>{
      const a=i/segments*Math.PI*2, co=Math.cos(a), si=Math.sin(a);
      return [x,w*Math.sign(co)*Math.pow(Math.abs(co),.80),(top+bottom)*.5+(top-bottom)*.5*si];
    });
    const rings=stations.map(belt);
    for(let i=1;i<rings.length;i++)for(let k=0;k<segments;k++){
      const j=(k+1)%segments,value=palette(i-1,(k+.5)/segments*Math.PI*2);
      face(value[0],[rings[i-1][k],rings[i][k],rings[i][j],rings[i-1][j]],value[1]);
    }
    if(cap){face(palette(0,Math.PI/2)[0],rings[0]);face(palette(stations.length-2,Math.PI/2)[0],[...rings.at(-1)].reverse());}
  }
  function beam(a,b,r,color,count=6){
    const f=b.map((x,i)=>x-a[i]),len=Math.hypot(...f);
    if(!len)return;
    for(let i=0;i<3;i++)f[i]/=len;
    const u=Math.abs(f[2])>.9?[0,1,0]:[-f[1],f[0],0],l=Math.hypot(...u);
    for(let i=0;i<3;i++)u[i]/=l;
    const v=[f[1]*u[2]-f[2]*u[1],f[2]*u[0]-f[0]*u[2],f[0]*u[1]-f[1]*u[0]];
    const ring=p=>Array.from({length:count},(_,i)=>{
      const q=i/count*Math.PI*2;
      return p.map((x,k)=>x+r*(u[k]*Math.cos(q)+v[k]*Math.sin(q)));
    });
    const aa=ring(a),bb=ring(b);
    for(let i=0;i<count;i++){const j=(i+1)%count;face(color,[aa[i],aa[j],bb[j],bb[i]],.06);}
    face(color,aa);face(color,[...bb].reverse());
  }
  function plate(profile,y0,y1,color,shine=.05){
    const a=profile.map(([x,z])=>[x,y0,z]),b=profile.map(([x,z])=>[x,y1,z]);
    for(let i=0;i<a.length;i++){const j=(i+1)%a.length;face(color,[a[i],a[j],b[j],b[i]],shine);}
    face(color,a,shine);face(color,b,shine);
  }
  // The compact scarlet monocoque and low, tapered nose.
  shell([[-1.99,.18,.23,.47],[-1.77,.27,.20,.55],[-1.51,.40,.16,.66],[-1.19,.47,.135,.78],
    [-.89,.53,.132,.84],[-.61,.47,.135,.84],[-.35,.405,.14,.813],[-.08,.405,.15,.784],
    [.21,.375,.175,.735],[.64,.30,.204,.662],[1.04,.241,.195,.574],[1.42,.191,.172,.472],
    [1.79,.146,.154,.377],[2.03,.112,.137,.300],[2.23,.093,.128,.248],[2.34,.048,.132,.207]],
    (i,a)=>[Math.sin(a)>.47?red:Math.sin(a)>-.14?redShade:redDark,.24],20);
  // White engine cover with shark fin and a dark inlet tall behind the driver.
  shell([[-1.82,.17,.40,.652],[-1.60,.225,.42,.749],[-1.36,.251,.45,.885],
    [-1.12,.26,.48,1.006],[-.89,.258,.52,1.095],[-.70,.217,.60,1.055],[-.56,.162,.64,.916]],
    (i,a)=>[Math.sin(a)>-.07?white:whiteShade,.19],16);
  plate([[-1.69,.696],[-1.35,.882],[-1.03,1.104],[-.80,1.15],[-.74,.970],[-1.69,.665]],-.013,.013,white,.13);
  shell([[-.82,.105,.961,1.146],[-.69,.117,.976,1.154],[-.63,.088,1.008,1.127]],()=>[carbon,.12],12);
  face(voidBlack,[[-.622,-.07,1.035],[-.622,.07,1.035],[-.622,.05,1.105],[-.622,-.05,1.105]]);
  // Cockpit surround with a visibly open dark aperture and a raised carbon halo.
  const cockpit=[[-.666,.732,.20],[-.51,.841,.28],[-.19,.804,.28],[.04,.761,.25],[.20,.731,.18]];
  function inset([x,z,w],side,factor){return [x,w*side*factor,z];}
  for(let k=1;k<cockpit.length;k++){
    for(const side of [-1,1]){
      const a=cockpit[k-1],b=cockpit[k],iA=inset(a,side,.73),iB=inset(b,side,.73);
      face(white,[inset(a,side,1.37),iA,iB,inset(b,side,1.37)],.20);
      face(carbon,[iA,[iA[0],iA[1]*.90,iA[2]-.06],[iB[0],iB[1]*.90,iB[2]-.06],iB],.08);
    }
    const a=cockpit[k-1],b=cockpit[k];
    face(voidBlack,[[a[0],-a[2]*.72,a[1]+.003],[a[0],a[2]*.72,a[1]+.003],[b[0],b[2]*.72,b[1]+.003],[b[0],-b[2]*.72,b[1]+.003]]);
  }
  const halo=[[-.62,-.257,.810],[-.48,-.264,.868],[-.24,-.245,.931],[-.035,-.184,.966],[.125,-.092,.972],[.154,0,.971],[.125,.092,.972],[-.035,.184,.966],[-.24,.245,.931],[-.48,.264,.868],[-.62,.257,.810]];
  for(let k=1;k<halo.length;k++)beam(halo[k-1],halo[k],.021,carbon,7);
  beam([.29,0,.744],halo[5],.023,carbonEdge,8);
  // Sidepod fairings, inlet lips and three exposed suspension links each side.
  for(const side of [-1,1]){
    const y=n=>n*side;
    const row=[
      [-1.63,.29,.48,.244,.395],[-1.39,.35,.62,.210,.479],[-1.1,.33,.70,.213,.530],
      [-.78,.29,.76,.225,.574],[-.45,.27,.78,.243,.598],[-.13,.25,.81,.272,.622],[.17,.29,.797,.343,.621],[.36,.36,.71,.430,.598]
    ];
    const rail=([x,lo,hi,b,t])=>Array.from({length:12},(_,j)=>{
      const a=j/12*Math.PI*2;
      return [x,y((lo+hi)*.5+(hi-lo)*.5*Math.cos(a)),(t+b)*.5+(t-b)*.5*Math.sin(a)];
    });
    const rr=row.map(rail);
    for(let k=1;k<rr.length;k++)for(let j=0;j<12;j++){
      const m=(j+1)%12,palette=j<3?redLit:j<6?red:j<9?redDark:redShade;
      const part=[rr[k-1][j],rr[k][j],rr[k][m],rr[k-1][m]];
      face(palette,side<0?[...part].reverse():part,.22);
    }
    const intake=rr.at(-1);
    const inner=intake.map(([x,yy,z])=>[x+.019,y(.545)+(yy-y(.545))*.82,.515+(z-.515)*.77]);
    face(voidBlack,inner,.04);
    for(let j=0;j<intake.length;j++){const n=(j+1)%intake.length;face(j<5?redLit:redShade,[intake[j],intake[n],inner[n],inner[j]],.13);}
    plate([[-1.94,.120],[-1.03,.115],[.65,.117],[.82,.146],[.53,.249],[-.57,.255],[-1.46,.23],[-1.94,.177]],y(.31),y(.77),carbon);
    plate([[-1.88,.141],[-1.37,.124],[.36,.126],[.51,.152],[.18,.166],[-1.51,.166]],y(.77),y(.812),carbonEdge);
    beam([.04,y(.29),.777],[.215,y(.551),.785],.015,carbon);
    plate([[.172,.77],[.243,.772],[.251,.822],[.178,.824]],y(.527),y(.673),red,.18);
    for(const axle of [-1.52,1.50]){
      beam([axle-.33,y(.27),.486],[axle+.035,y(.894),.440],.018,carbon);
      beam([axle+.26,y(.30),.465],[axle+.035,y(.894),.440],.018,carbon);
      beam([axle-.25,y(.31),.232],[axle+.055,y(.881),.315],.018,carbonEdge);
      beam([axle+.21,y(.34),.284],[axle+.055,y(.881),.315],.015,carbon);
      beam([axle+.19,y(.37),.532],[axle+.14,y(.88),.412],.014,alloy);
    }
    // Curved rear uprights and front endplates, no logos.
    beam([-1.81,y(.36),.429],[-2.01,y(.77),.84],.025,carbon,8);
    plate([[-2.24,.984],[-2.07,.986],[-1.998,.748],[-2.16,.735]],y(.865),y(.886),carbon,.14);
    plate([[1.91,.109],[2.373,.085],[2.44,.123],[2.32,.224],[2.02,.319],[1.91,.231]],y(.99),y(1.025),carbon,.12);
    plate([[1.99,.321],[2.13,.251],[2.245,.141],[2.14,.143],[2.018,.225]],y(.70),y(.724),carbon,.12);
  }
  function airfoil(y0,y1,steps,station,color,shine=.12){
    const strip=[];
    for(let i=0;i<=steps;i++){
      const y=y0+(y1-y0)*i/steps,[leading,trailing,z,camber]=station(y);
      const dx=trailing-leading;
      strip.push([[leading,y,z],[leading+.18*dx,y,z+camber*.87],[leading+.55*dx,y,z+camber],[trailing,y,z+camber*.42],[leading+.33*dx,y,z-.023]]);
    }
    for(let i=1;i<strip.length;i++)for(let j=0;j<5;j++){
      const n=(j+1)%5;
      face(j===0?carbonEdge:color,[strip[i-1][j],strip[i][j],strip[i][n],strip[i-1][n]],shine);
    }
    face(color,strip[0]);face(color,strip.at(-1));
  }
  airfoil(-1.009,1.009,18,y=>[2.49-.095*Math.abs(y),1.97-.07*Math.abs(y),.112+.09*Math.abs(y)**1.6,.055],carbon);
  airfoil(-.98,.98,16,y=>[2.26-.042*Math.abs(y),1.88-.09*Math.abs(y),.184+.126*Math.abs(y)**1.1,.038],carbon);
  for(const side of [-1,1]){
    const bounds=side<0?[-.94,-.18]:[.18,.94];
    airfoil(...bounds,9,y=>[2.107,1.87-.08*Math.abs(y),.243+.075*Math.abs(y),.035],carbon);
  }
  airfoil(-.881,.881,16,y=>[-1.89-.04*y*y,-2.24+.035*y*y,.872+.045*y*y,.056],carbon,.17);
  airfoil(-.86,.86,16,y=>[-1.97,-2.19+.026*y*y,.963+.040*y*y,.035],carbon,.13);
  plate([[-2.31,.26],[-2.04,.28],[-1.95,.171],[-2.21,.11]],-.46,.46,carbon,.08);
  plate([[-2.32,.309],[-2.317,.283],[-2.29,.283],[-2.29,.309]],-.063,.063,[255,52,66],.20);
  // Rounded tire shoulders, outer wheel covers, center lock and sidewall marks.
  function wheel(x,y,r,w,side){
    const z=r+.025,N=30;
    const p=(a,h,rr)=>[x+Math.cos(a)*r*rr,y+h*side,z+Math.sin(a)*r*rr];
    const rings=[[-w,.89],[-w*.87,.968],[-w*.60,1],[w*.60,1],[w*.85,.975],[w,.91],[w,.72],[w,.64],[w+.006,.60],[w+.012,.54],[w+.022,.31],[w+.027,.19],[w+.036,.095]];
    const bands=[rubberSide,rubber,rubber,rubber,rubberSide,rubberSide,carbonEdge,black,hub,carbon,black,alloy];
    for(let i=0;i<N;i++){
      const a=i/N*2*Math.PI,b=(i+1)/N*2*Math.PI;
      for(let j=1;j<rings.length;j++){
        const band=bands[j-1],r0=rings[j-1],r1=rings[j];
        face(band,[p(a,...r0),p(b,...r0),p(b,...r1),p(a,...r1)],j===11?.20:.045);
      }
      face(black,[p(a,-w,.89),p(b,-w,.89),p(a,-w,0)]);
      face(titanium,[p(a,w+.038,.095),p(b,w+.038,.095),p(a,w+.038,0)],.18);
      if(i%5<2)face(whiteEdge,[p(a,w+.001,.825),p(b,w+.001,.825),p(b,w+.001,.798),p(a,w+.001,.798)],.01);
      if(i%5===0)face(alloy,[p(a,w+.029,.49),p(a+.052,w+.029,.47),p(a+.105,w+.030,.24),p(a,w+.030,.23)],.12);
    }
  }
  for(const side of [-1,1]){wheel(-1.52,.964*side,.423,.183,side);wheel(1.50,.962*side,.393,.137,side);}
  // Neutral, hand-drawn #16 on the nosetop, without team or sponsor marks.
  const segments={a:[[0,0],[.10,0]],b:[[.105,.007],[.105,.082]],c:[[.105,.091],[.105,.169]],d:[[0,.175],[.10,.175]],e:[[-.004,.092],[-.004,.17]],f:[[-.004,.006],[-.004,.083]],g:[[.002,.088],[.10,.088]]};
  for(const [digit,origin] of [['bc',-.11],['afgedc',.025]])for(const ch of digit){
    const [[u,v],[uu,vv]]=segments[ch];
    const lift=(x,y)=>[x,y,.686-.197*(x-.61)];
    const d=.008;
    face(white,[lift(.64+v,origin+u-d),lift(.64+vv+d,origin+uu-d),lift(.64+vv+d,origin+uu+d),lift(.64+v,origin+u+d)],.10);
  }
  return faces;
};
