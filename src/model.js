/* Radar flight and visibility model: a modeled estimate of the flight path and of where a rocket can be seen from, not a prediction */
var ORB=(function(){
  var R=6371,D=Math.PI/180;
  var SITES={
    SLC40:{n:'SLC 40',full:'Space Launch Complex 40, Cape Canaveral SFS, Florida',lat:28.5618,lon:-80.5772,st:'FL'},
    LC39A:{n:'LC 39A',full:'Launch Complex 39A, Kennedy Space Center, Florida',lat:28.6082,lon:-80.6041,st:'FL'},
    LC36:{n:'LC 36',full:'Launch Complex 36, Cape Canaveral SFS, Florida',lat:28.4713,lon:-80.5378,st:'FL'},
    SLC41:{n:'SLC 41',full:'Space Launch Complex 41, Cape Canaveral SFS, Florida',lat:28.5833,lon:-80.5829,st:'FL'},
    SLC4E:{n:'SLC 4E',full:'Space Launch Complex 4E, Vandenberg SFB, California',lat:34.6321,lon:-120.6106,st:'CA'},
    STARBASE:{n:'Starbase',full:'Orbital Launch Pad, Starbase, Texas',lat:25.9972,lon:-97.1560,st:'TX'},
    WALLOPS:{n:'LC 2',full:'Launch Complex 2, Wallops Island, Virginia',lat:37.8338,lon:-75.4881,st:'VA'}
  };
  // [t s, alt km, downrange km, speed km/h]; downrange is the integral of the horizontal part of the speed column
  var PROF={
    F9:[[0,0,0,0],[20,1.2,0.8,350],[40,5,1.9,800],[60,11,4.2,1350],[78,15,10.6,1700],[100,26,17.6,2900],[130,46,45.4,5600],[155,66,89.2,8300],[175,80,133,8200],[200,96,191,9100],[260,126,362,11800],[330,152,619,14800],[420,176,1049,19600],[480,190,1408,23500],[530,199,1757,26800],[540,200,1832,27200]],
    FH:[[0,0,0,0],[20,1.1,0.7,330],[40,4.6,1.9,760],[60,10,4.3,1300],[80,15,11.1,1750],[150,58,79.7,7400],[180,78,142,8200],[210,100,210,9100],[270,132,382,11900],[340,160,647,15500],[430,185,1095,20400],[500,200,1536,25000],[560,210,1981,28400],[570,212,2061,29000]],
    NG:[[0,0,0,0],[20,1,0.7,300],[40,4.2,1.8,700],[60,9.5,3.8,1200],[85,15,12.3,1750],[130,40,39.6,4800],[180,72,126,8600],[200,84,174,8900],[260,118,337,11200],[340,150,622,14600],[440,178,1099,19800],[520,195,1595,24800],[580,205,2034,28000]],
    VUL:[[0,0,0,0],[20,1.3,0.8,380],[40,5.4,2.1,860],[60,12,4.4,1450],[80,17,11.9,1800],[120,40,36.5,4900],[170,72,122,8300],[300,128,495,12600],[400,165,915,17800],[500,190,1491,23700],[560,200,1918,27500]],
    // Starship: retimed to Flight 15's published timeline (Launch Library 2, Nov 13 2026: hot staging T+2:21, ship engine cutoff T+8:09); heights and
    // distances at each step unchanged
    SS:[[0,0,0,0],[26,1.8,1.5,420],[53,8,5.2,1150],[79,18,12.3,2100],[106,34,31.4,4200],[141,64,79.1,6000],[156,72,103,5900],[218,108,237,9600],[296,140,491,13400],[392,165,940,19000],[470,178,1418,24000],[489,180,1555,25500]],
    EL:[[0,0,0,0],[20,1.2,0.9,380],[40,5,2.5,900],[60,11,5.4,1500],[90,26,16.4,3200],[150,72,92.5,8000],[160,78,114,8100],[300,170,568,15800],[420,215,1210,22800],[530,250,1978,27500]],
    // New Shepard: straight up past the Karman line and back down, with only a few km of drift; the path follows the capsule
    NS:[[0,0,0,0],[20,1.2,0,330],[40,4.8,.1,900],[60,11,.2,1500],[90,25,.4,2600],[120,43,.7,3300],[141,56,1,3600],[165,72,1.3,2900],[200,89,1.6,1900],[245,106,1.9,30],[290,96,2.1,1600],[330,72,2.3,2900],[370,40,2.5,3300],[410,14,2.6,1200],[450,4,2.7,500],[520,1.2,2.8,60],[600,0,2.9,0]],
    // SLS Block 1 (Artemis I and II): event times from NASA (Artemis II launch blog and IAC-26 paper: max Q T+1:12, solid boosters off T+2:09,
    // core stage cutoff T+8:01 at over 18,000 mph); heights at booster separation (about 48 km) and cutoff (about 162 km) and the max Q speed are
    // secondary sources, so approximate (docs/VISIBILITY.md, December 4, 2026). Slower off the pad than a Falcon, lofted, then a long core stage burn
    SLS:[[0,0,0,0],[20,.9,.4,250],[40,3.5,1.4,600],[72,13,5,1680],[100,23,12,2900],[129,48,28,5000],[190,85,90,6800],[260,125,260,9500],[340,150,540,14000],[420,160,960,20500],[482,162,1420,28050],[494,163,1515,28000]],
    // a generic two stage orbital climb, for vehicles without a profile of their own
    GEN:[[0,0,0,0],[20,1.1,.7,330],[40,4.6,1.9,780],[60,10.5,4.1,1300],[80,16,11,1750],[120,38,35,4600],[160,62,95,7200],[200,88,180,8800],[260,120,350,11500],[340,155,640,15200],[440,182,1120,20300],[520,198,1640,25200],[580,205,2060,28000]]
  };
  PROF.SUB=PROF.NS;  // other suborbital rockets fly the same straight up and down hop
  var EVENTS={
    F9:[[-180,'Go poll complete. Go for launch'],[-60,'Startup. Flight computer in control'],[-3,'Engine ignition sequence'],[0,'Liftoff'],[78,'Max Q'],[155,'MECO'],[159,'Stage separation'],[167,'Second stage ignition'],[195,'Fairing separation'],[392,'First stage landing burn'],[540,'SECO. Orbit reached']],
    FH:[[-180,'Go poll complete. Go for launch'],[-3,'Engine ignition sequence'],[0,'Liftoff'],[80,'Max Q'],[150,'Booster engine cutoff'],[154,'Side boosters separate'],[180,'MECO'],[184,'Stage separation'],[215,'Fairing separation'],[460,'Side booster landings'],[570,'SECO. Orbit reached']],
    NG:[[-180,'Go poll complete. Go for launch'],[-5,'BE-4 ignition'],[0,'Liftoff'],[85,'Max Q'],[180,'Main engine cutoff'],[184,'Stage separation'],[192,'Upper stage ignition'],[230,'Fairing separation'],[560,'Booster landing on ship'],[580,'Upper stage cutoff']],
    VUL:[[-180,'Go poll complete. Go for launch'],[-4,'BE-4 ignition'],[0,'Liftoff'],[80,'Max Q'],[100,'Solid boosters jettison'],[300,'Booster engine cutoff'],[306,'Stage separation'],[316,'Centaur ignition'],[560,'Centaur cutoff. Orbit reached']],
    SS:[[-180,'Go poll complete. Go for launch'],[-5,'Raptor ignition'],[0,'Liftoff'],[58,'Max Q'],[141,'Hot staging'],[146,'Booster boostback'],[155,'Ship engines at full thrust'],[395,'Booster landing or splashdown'],[489,'Ship engine cutoff']],
    EL:[[-120,'Go for launch'],[-2,'Rutherford ignition'],[0,'Liftoff'],[70,'Max Q'],[150,'MECO'],[154,'Stage separation'],[157,'Second stage ignition'],[180,'Fairing separation'],[530,'Second stage cutoff']],
    SLS:[[-180,'Go for launch'],[-6,'RS-25 engine start'],[0,'Liftoff'],[72,'Max Q'],[129,'Solid boosters jettison'],[193,'Launch abort system jettison'],[482,'Main engine cutoff'],[494,'Core stage separation']],
    NS:[[-120,'Go for launch'],[-7,'BE 3PM ignition'],[0,'Liftoff'],[60,'Max Q'],[141,'Main engine cutoff'],[165,'Capsule separation'],[245,'Apogee'],[440,'Booster landing'],[600,'Capsule touchdown']],
    SUB:[[-60,'Go for launch'],[0,'Liftoff'],[60,'Max Q'],[141,'Main engine cutoff'],[165,'Payload separation'],[245,'Apogee'],[600,'Payload landing']],
    GEN:[[-180,'Go poll complete. Go for launch'],[-5,'Engine ignition sequence'],[0,'Liftoff'],[80,'Max Q'],[160,'Main engine cutoff'],[164,'Stage separation'],[172,'Upper stage ignition'],[200,'Fairing separation'],[580,'Upper stage cutoff. Orbit reached']]
  };
  // key flight events read from EVENTS, so the hero animation stays in step with the event times above
  function staging(v){
    var ev=EVENTS[v]||EVENTS.GEN,o={};
    ev.forEach(function(e){var t=e[0],n=e[1];if(t<=0)return;
      if(/side boosters? separate/i.test(n))o.side=t;
      else if(/solid boosters/i.test(n))o.srb=t;
      else if(/hot staging/i.test(n)){o.hot=t;o.sep=t}
      else if(/(capsule|payload) separation/i.test(n)){o.sep=t;o.solo=true}
      else if(/stage separation/i.test(n))o.sep=t;
      else if(/^(MECO|main engine cutoff|booster engine cutoff)/i.test(n))o.meco=t;
      else if(/(second|upper) stage ignition|centaur ignition/i.test(n))o.ign2=t;
      else if(/boostback/i.test(n))o.bb=t;
      else if(/landing|splashdown/i.test(n)&&o.land==null)o.land=t});
    if(o.sep==null)o.sep=150;
    if(o.hot){o.meco=o.hot;o.ign2=o.hot}
    if(o.meco==null)o.meco=o.sep-4;
    // a single stage hop (New Shepard) has no upper stage to light
    if(o.ign2==null)o.ign2=o.solo?1e9:o.sep+6;
    return o;
  }
  function interp(prof,t){
    if(t<=0)return [0,0,0];var L=prof.length;if(t>=prof[L-1][0]){var p=prof[L-1];return [p[1],p[2],p[3]]}
    for(var i=1;i<L;i++){if(t<=prof[i][0]){var a=prof[i-1],b=prof[i],f=(t-a[0])/(b[0]-a[0]);return [a[1]+(b[1]-a[1])*f,a[2]+(b[2]-a[2])*f,a[3]+(b[3]-a[3])*f]}}
  }
  function dest(lat,lon,az,dkm){var d=dkm/R,p1=lat*D,l1=lon*D,a=az*D;var p2=Math.asin(Math.sin(p1)*Math.cos(d)+Math.cos(p1)*Math.sin(d)*Math.cos(a));var l2=l1+Math.atan2(Math.sin(a)*Math.sin(d)*Math.cos(p1),Math.cos(d)-Math.sin(p1)*Math.sin(p2));return [p2/D,l2/D]}
  function ecef(lat,lon,h){var p=lat*D,l=lon*D,r=R+h;return [r*Math.cos(p)*Math.cos(l),r*Math.cos(p)*Math.sin(l),r*Math.sin(p)]}
  function look(oLat,oLon,tLat,tLon,tH){
    var o=ecef(oLat,oLon,0),t=ecef(tLat,tLon,tH),dx=t[0]-o[0],dy=t[1]-o[1],dz=t[2]-o[2];var p=oLat*D,l=oLon*D;
    var e=-Math.sin(l)*dx+Math.cos(l)*dy,n=-Math.sin(p)*Math.cos(l)*dx-Math.sin(p)*Math.sin(l)*dy+Math.cos(p)*dz,u=Math.cos(p)*Math.cos(l)*dx+Math.cos(p)*Math.sin(l)*dy+Math.sin(p)*dz;
    var rng=Math.sqrt(e*e+n*n+u*u);return {az:(Math.atan2(e,n)/D+360)%360,el:Math.asin(u/rng)/D,range:rng}
  }
  // The sun: right ascension, declination and sidereal time for one instant (low precision formulas of the Astronomical Almanac, about 0.01 degrees),
  // so the observer's sun and the rocket's sun are worked out from one set of numbers
  function sunPos(date){
    var jd=date.getTime()/86400000+2440587.5,n=jd-2451545.0;var L=(280.46+0.9856474*n)%360,g=((357.528+0.9856003*n)%360)*D;
    var lam=(L+1.915*Math.sin(g)+0.02*Math.sin(2*g))*D,eps=(23.439-0.0000004*n)*D;
    return {dec:Math.asin(Math.sin(eps)*Math.sin(lam)),ra:Math.atan2(Math.cos(eps)*Math.sin(lam),Math.cos(lam)),gmst:(18.697374558+24.06570982441908*n)%24};
  }
  function elOf(lat,lon,s){var ha=(s.gmst*15+lon)*D-s.ra;return Math.asin(Math.sin(lat*D)*Math.sin(s.dec)+Math.cos(lat*D)*Math.cos(s.dec)*Math.cos(ha))/D}
  function sunEl(lat,lon,date){return elOf(lat,lon,sunPos(date))}
  function sunAz(lat,lon,date){
    var s=sunPos(date),ha=(s.gmst*15+lon)*D-s.ra;
    return (Math.atan2(-Math.sin(ha),Math.tan(s.dec)*Math.cos(lat*D)-Math.sin(lat*D)*Math.cos(ha))/D+360)%360;
  }
  // find time (ms) near date when sun crosses elevation e0; dir +1 rising, -1 setting; search within +-14h
  function sunCross(lat,lon,date,e0,dir){
    var t0=date.getTime(),best=null;
    for(var m=-14*60;m<=14*60;m+=4){var a=sunEl(lat,lon,new Date(t0+m*60000))-e0,b=sunEl(lat,lon,new Date(t0+(m+4)*60000))-e0;
      if((dir>0&&a<0&&b>=0)||(dir<0&&a>0&&b<=0)){var tt=t0+(m+4*Math.abs(a)/(Math.abs(a)+Math.abs(b)))*60000;if(best===null||Math.abs(tt-t0)<Math.abs(best-t0))best=tt}}
    return best;
  }
  function subsolar(date){var s=sunPos(date);return {lat:s.dec/D,lon:(((s.ra/D-s.gmst*15)%360)+540)%360-180}}
  // Height (km) of the Earth's shadow above a spot where the sun is s degrees above the horizon: with the sun d degrees below it, a ray grazing the
  // ground at the horizon passes R*(1/cos d - 1) above that spot. Sunlight reaches anything higher than this; 0 while the sun is up. Geometric, so it
  // ignores refraction (which lets the shadow edge sit a little lower), the safe side for saying "sunlit".
  function shadowFromEl(s){return s>=0?0:R*(1/Math.cos(-s*D)-1)}
  function shadowH(lat,lon,date){return shadowFromEl(sunEl(lat,lon,date))}
  // build track for a launch
  // seconds of coast after the last engine cutoff in a profile, where a stage that stays in sunlight (with the cloud of exhaust and vented
  // propellant around it) is still seen from far away: Starship Flight 15 was followed from Miami past its engine cutoff (REVIEW-FABLE.md M2).
  // Only counted while sunlit (visibility()); in the shade a coasting stage gives no light
  var COAST={SS:150,F9:120,FH:120};
  function track(L,step){
    step=step||2;var prof=PROF[L.v],site=SITES[L.site],end=prof[prof.length-1][0],pts=[];
    for(var t=0;t<=end;t+=step){var s=interp(prof,t),g=dest(site.lat,site.lon,L.az,s[1]);pts.push({t:t,h:s[0],dr:s[1],v:s[2],lat:g[0],lon:g[1]})}
    // the coast: the last speed, all of it along the ground, at the last height (a stage near orbit neither climbs nor falls much in two minutes)
    var co=COAST[L.v]||0,lp=prof[prof.length-1];
    for(var tc=pts[pts.length-1].t+step;tc<=end+co;tc+=step){var dr=lp[2]+lp[3]/3600*(tc-end),g2=dest(site.lat,site.lon,L.az,dr);
      pts.push({t:tc,h:lp[1],dr:dr,v:lp[3],lat:g2[0],lon:g2[1],coast:true})}
    return pts;
  }

  /* ===== where to look: can this rocket be seen from here? =====
     A modeled estimate, not a prediction. Five things decide it, and each is worked out for every second of the flight:
     1. Geometry: the rocket must clear the horizon. Earth's curvature is in look() (a 100 km high rocket 1,000 km away is only a few degrees up).
        Under MINEL degrees trees, buildings, hills and haze hide it.
     2. Sun: the rocket is lit when it is above the Earth's shadow at the spot below it (shadowFromEl), using the sun at THAT second, not at liftoff.
        The sky is bright, twilight or dark from the sun at the observer at that second.
     3. Brightness, which sets how far away it can be seen (RANGE): a white trail in daylight, a plume lit by the sun against a darker sky (the
        twilight "jellyfish", seen to about 950 km: Iridium 4 and SAOCOM 1A from Mesa and Peoria AZ), or only engine glow in the shade, which fades quickly with distance and is shortest for the upper stage.
     4. Distance and angle set the rating inside what is visible at all: Excellent needs a view at least 30 degrees up, within 150 km and long; Great 18 degrees
        and 250 km; Good 10 degrees and 400 km; anything lower or farther is a Low view. A daylight trail is rated one step lower, and "hard to spot" past 150 km.
     5. Time: a view that lasts seconds is not rated like one that lasts a minute.
     The numbers come from documented sightings (tests/visibility.test.mjs lists each source). Where the evidence is thin the choice is the cautious
     one: a false "Excellent view" is worse than a false "Low view". */
  var MINEL=3;                 // degrees above the horizon
  var RANGE={day:200,lit:950,nightFirst:400,nightUpper:400,glowTwilight:150}; // farthest km, see the list above
  var VSCALE={EL:.6,NS:.35,SUB:.35};  // smaller rockets are fainter; bigger ones are not credited with more than the F9 sized default (cautious)
  // except Electron's sunlit plume: the exhaust spreads in near vacuum whatever the rocket's size, and The Owl's Night Begins (Dec 15 2020)
  // was photographed from Waimate, Central Otago and Invercargill, 830 to 1,110 km from Mahia (tests/visibility.test.mjs, docs/VISIBILITY.md)
  var VSCALE_LIT={NS:.35,SUB:.35};
  // A rocket's white trail in daylight reaches RANGE.day, except SLS (VDAY, times RANGE.day): Artemis II (Apr 1 2026, sun about 15 degrees up)
  // was reported seen from Tampa, Gainesville and Jupiter (about 195 to 200 km), Cedar Key (242) and Boca Raton (256), so 260 km. One launch and
  // news reports only, so it is never more than Maybe in daylight (lookUp). No other vehicle has daytime evidence past 150 km (docs/VISIBILITY.md)
  var VDAY={SLS:1.3};
  var NIGHT=-6,DAYS=0;                // observer sun elevation: above 0 is day; under -6 the sky is dark enough for engine glow to stand out
  function skyOf(sun){return sun>DAYS?'day':sun>NIGHT?'twilight':'dark'}
  // Around sunset and sunrise the sky's brightness changes smoothly, not at 0 degrees: the zenith dims by about 6 magnitudes between sunset and
  // the end of civil twilight (sun 6 degrees down), about 1 magnitude a degree (SQM measurements, hnsky.org/sqm_twilight.htm; Patat et al.).
  // So how far away a sunlit plume shows changes smoothly too, between the daylight trail's reach (RANGE.day) with the sun 2 degrees up and
  // the full twilight reach (RANGE.lit) with it 6 degrees down, evenly in the logarithm (brightness in magnitudes). REVIEW-FABLE.md M1
  var DAYFULL=2;
  function bright(sun){return Math.max(0,Math.min(1,(sun-NIGHT)/(DAYFULL-NIGHT)))}  // 0: dark enough (-6), 1: full daylight (+2)
  function litCap(sun,day){day=day||RANGE.day;return RANGE.lit*Math.pow(day/RANGE.lit,bright(sun))}
  var COASTLIT=.6;                    // a coasting stage's sunlit cloud is fainter than a burning plume (cautious)
  function visibility(L,trk,oLat,oLon){
    var date=new Date(L.utc),t0=date.getTime(),sc=VSCALE[L.v]||1,dayKm=RANGE.day*(VDAY[L.v]||1),st=staging(L.v),meco=st.meco,samples=[],best=null,first=null,last=null,nvis=0,step=trk.length>1?trk[1].t-trk[0].t:2;
    var near=1e9,above=false;
    for(var i=0;i<trk.length;i++){
      var p=trk[i],lk=look(oLat,oLon,p.lat,p.lon,p.h),sp=sunPos(new Date(t0+p.t*1000)),so=elOf(oLat,oLon,sp),sr=elOf(p.lat,p.lon,sp),lit=p.h>shadowFromEl(sr)+3,sky=skyOf(so),cap,reg;
      if(so>DAYFULL){cap=dayKm;reg='day'}
      else if(lit){cap=litCap(so,dayKm)*(p.coast?COASTLIT:1);reg='lit'}
      else if(p.coast){cap=0;reg='glow'}                       // a coasting stage in the shade gives no light
      else if(sky==='day'){cap=dayKm;reg='day'}
      else if(sky==='twilight'){cap=RANGE.glowTwilight;reg='glow'}
      else{cap=p.t<=meco?RANGE.nightFirst:RANGE.nightUpper;reg='glow'}
      // a single stage hop (New Shepard) has no burning stage after cutoff, so in the shade there is nothing to see
      if(reg==='glow'&&st.solo&&p.t>meco)cap=0;
      cap*=reg==='lit'?(VSCALE_LIT[L.v]||1):sc;
      var up=lk.el>=MINEL;if(up){above=true;if(lk.range<near)near=lk.range}
      var vis=up&&lk.range<=cap,sco=0;
      if(vis){var es=lk.el>=30?4:lk.el>=18?3:lk.el>=10?2:1,rs=lk.range<=150?4:lk.range<=250?3:lk.range<=400?2:1;sco=Math.min(es,rs);if(reg==='day'||sky==='day')sco=lk.range>150?1:Math.max(1,sco-1);
        nvis++;if(first===null)first=p.t;last=p.t}
      samples.push({t:p.t,az:lk.az,el:lk.el,range:lk.range,h:p.h,lit:lit,sun:so,sky:sky,reg:reg,cap:cap,vis:vis,score:sco});
      if(vis&&(!best||sco>best.score||(sco===best.score&&lk.el>best.el)))best={t:p.t,az:lk.az,el:lk.el,range:lk.range,h:p.h,lit:lit,sun:so,sky:sky,reg:reg,cap:cap,score:sco};
    }
    var visSec=nvis*step,score=best?best.score:0,capBy=null;
    if(best){var raw=score;
      // a view that lasts seconds is not a good view, however high it gets
      if(visSec<20)score=Math.min(score,1);else if(visSec<45)score=Math.min(score,2);
      if(score<raw)capBy='short';else if(best.reg==='day')capBy='day';else if(best.range>300)capBy='distance';else if(best.el<=12)capBy='low'}
    var sunObs=sunEl(oLat,oLon,date),day=best?best.sky==='day':skyOf(sunObs)==='day';
    var rating='Not visible';
    if(best){rating=score>=4?'Excellent':score===3?'Great':score===2?'Good':'Low view';
      if(best.sky==='day'){rating=score>=2?'Daytime, look for the trail':'Daytime, hard to spot'}}
    var firstS=null;if(first!==null){for(var j=0;j<samples.length;j++){if(samples[j].t>=first){firstS=samples[j];break}}}
    // "twilight jellyfish": a dark sky and a rocket high in sunlight, at the best moment
    var jelly=best&&best.sky!=='day'&&best.lit&&best.sun<=-3?'High':best&&best.sky==='dark'?'Low':'None';
    // a launch whose time is not confirmed (Launch Library's TBC or TBD) is worked out from a placeholder time: the sun at that time decides
    // almost everything, so the answer is marked as a rough guess (REVIEW-FABLE.md M4)
    return {tbc:L.st==='tbd',dayKm:dayKm,samples:samples,best:best,first:first,last:last,dur:first!==null?last-first:0,visSec:visSec,rating:rating,score:score,capBy:capBy,jelly:jelly,sunObs:sunObs,firstS:firstS,
      dark:skyOf(sunObs)==='dark',day:day,sunlit:!!(best&&best.lit),why:best?null:(above?'far':'below'),nearest:above?near:null};
  }
  /* ===== the flight path map: an SVG string (320 by 180) of the modeled ground track over NASA's Blue Marble (live/world-960.webp, equirectangular,
     75 N to 60 S), with the pad, the part of the path the visitor can see (the model's own visible seconds, v.samples) and the visitor's spot.
     Only shapes, no text and no inline style, so launch pages (no inline style allowed) and Spanish need nothing more. Worked out from the same
     track and visibility as the verdict, so it never disagrees with it. A modeled path, not a tracking line. */
  function flightMap(L,trk,v,o){
    var pad=SITES[L.site],W=320,H=180,M=14,pts=trk.filter(function(p){return !p.coast||true});
    var lo1=1e9,lo2=-1e9,la1=1e9,la2=-1e9,add=function(la,lo){if(la<la1)la1=la;if(la>la2)la2=la;if(lo<lo1)lo1=lo;if(lo>lo2)lo2=lo};
    add(pad.lat,pad.lon);pts.forEach(function(p){add(p.lat,p.lon)});if(o)add(o.lat,o.lon);
    var mid=(la1+la2)/2,k=Math.cos(mid*D);if(k<.2)k=.2;
    var wx=Math.max((lo2-lo1)*k,6),wy=Math.max(la2-la1,6*H/W);
    var sc=Math.min((W-2*M)/wx,(H-2*M)/wy),cx=(lo1+lo2)/2,cy=(la1+la2)/2;
    var X=function(lo){return W/2+(lo-cx)*k*sc},Y=function(la){return H/2-(la-cy)*sc},f=function(n){return Math.round(n*10)/10};
    var iw=360*k*sc,ih=135*sc,ix=X(-180),iy=Y(75);
    var all=pts.map(function(p){return f(X(p.lon))+','+f(Y(p.lat))}).join(' ');
    var runs=[],cur=null;(v&&v.samples||[]).forEach(function(sm,i){if(sm.vis&&pts[i]){if(!cur){cur=[];runs.push(cur)}cur.push(f(X(pts[i].lon))+','+f(Y(pts[i].lat)))}else cur=null});
    var svg='<svg class="fmap" viewBox="0 0 '+W+' '+H+'" role="img" aria-hidden="false" focusable="false" xmlns="http://www.w3.org/2000/svg">'
      +'<rect width="'+W+'" height="'+H+'" fill="currentColor" opacity=".08"/>'
      +'<svg x="0" y="0" width="'+W+'" height="'+H+'" viewBox="0 0 '+W+' '+H+'" overflow="hidden"><image href="/live/world-960.webp" x="'+f(ix)+'" y="'+f(iy)+'" width="'+f(iw)+'" height="'+f(ih)+'" preserveAspectRatio="none" opacity=".55"/>'
      +'<polyline points="'+all+'" fill="none" stroke="currentColor" stroke-width="1.5" stroke-dasharray="4 4" opacity=".7"/>'
      +runs.map(function(r){return r.length>1?'<polyline points="'+r.join(' ')+'" class="fm-v" fill="none" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>':'<circle cx="'+r[0].split(',')[0]+'" cy="'+r[0].split(',')[1]+'" r="3" class="fm-d"/>'}).join('')
      +'<circle cx="'+f(X(pad.lon))+'" cy="'+f(Y(pad.lat))+'" r="5" fill="none" stroke="currentColor" stroke-width="2"/>'
      +(o?'<circle cx="'+f(X(o.lon))+'" cy="'+f(Y(o.lat))+'" r="4.5" class="fm-o" stroke-width="1.5"/>':'')
      +'</svg></svg>';
    return svg;
  }
  function dir16(b){return ['N','NNE','NE','ENE','E','ESE','SE','SSE','S','SSW','SW','WSW','W','WNW','NW','NNW'][Math.round(b/22.5)%16]}
  function dist(a1,o1,a2,o2){var dl=(a2-a1)*D,dn=(o2-o1)*D;var a=Math.sin(dl/2)*Math.sin(dl/2)+Math.cos(a1*D)*Math.cos(a2*D)*Math.sin(dn/2)*Math.sin(dn/2);return 2*R*Math.asin(Math.sqrt(a))}
  // a launch's short name for the rows (the full official name stays on the hero, an opened row and the launch page): the part after the
  // vehicle and pipe, "Group" and "Launch" words dropped before numbers, parentheses dropped when they repeat words already there or the
  // name is long enough without them (otherwise folded in), a payload not disclosed replaced by the rocket's headline (title), at most 24 characters cut
  // at a word. Pure: the same name in, the same name out
  // a payload the feed does not name: empty, or the whole name is Unknown, TBD, TBA, TBC, N/A, None, Undisclosed or Classified, with
  // Payload, Payloads, Satellite or Satellites after it and a question mark allowed. A real name only partly unknown (SatNet LEO Group
  // TBD?, Test Payload, Starlink Group 12-7, NROL-118) is not one, so it is never hidden
  var UNK=/^(unknown|tb[dac]|n\/a|none|undisclosed|classified)( (payloads?|satellites?))?\??$/i;
  function payloadOf(name){var s=String(name||'').replace(/\s+/g,' ').trim(),i=s.indexOf(' | ');if(i>=0)s=s.slice(i+3).trim();return s}
  var GOVT_NAME=/^(NROL|USSF|SDA|NRO)\b/i;
  // a government or national security launch, from the feed's own words only: Launch Library's mission type is Government/Top Secret, or its name starts with NROL, USSF, SDA or NRO (the Python port is govt in launch_pages.py: change the two together)
  function govt(mt,name){return /^government\b/i.test(String(mt||'').trim())||GOVT_NAME.test(payloadOf(name))}
  function undisclosed(name){var s=payloadOf(name);return !s||UNK.test(s)}
  // the headline for a launch: its own name, or for a payload not disclosed the rocket and the word Launch (Long March 2D Launch), never
  // the feed's placeholder. The rocket drops a Block suffix (Falcon 9 Block 5 is Falcon 9)
  function rocketOf(name,vehicle){var v=String(vehicle||'').trim(),s=String(name||''),i=s.indexOf(' | ');if(!v&&i>=0)v=s.slice(0,i).trim();return v.replace(/\s+Block\s+\d+.*$/i,'')}
  function title(name,vehicle){if(!undisclosed(name))return String(name).replace(/\s+/g,' ').trim();var v=rocketOf(name,vehicle);return v?v+' Launch':'Launch'}
  // the rocket and the payload in one line (toasts, labels): the rocket once, so Long March 2D Launch, not Long March 2D Long March 2D Launch
  function fullName(name,vehicle){return undisclosed(name)?title(name,vehicle):(String(vehicle||'').trim()+' '+title(name,vehicle)).trim()}
  function shortName(name,vehicle){
    var s=String(name||'').trim(),v=String(vehicle||'').trim(),i=s.indexOf(' | ');if(i>=0){if(!v)v=s.slice(0,i).trim();s=s.slice(i+3).trim()}
    s=s.replace(/\s+/g,' ').replace(/\s*\b(TB[DAC])\??\s*$/i,'').trim();
    var m=/^(.*?)\s*\(([^()]*)\)\s*$/.exec(s);
    if(m){var head=m[1].trim(),inner=m[2].trim(),words=head.toLowerCase().split(/[\s-]+/),rep=inner.toLowerCase().split(/[\s-]+/).filter(function(w){return w.length>2}).some(function(w){return words.indexOf(w)>=0});
      s=!head?inner:rep||head.length>=12||UNK.test(inner)?head:head+' '+inner}
    s=s.replace(/\b(Group|Launch|Mission|Flight No\.?)\s+(?=[#\d])/gi,'').replace(/\s+(Group|Launch|Mission)$/i,'').replace(/\s+/g,' ').trim();
    if(!s||UNK.test(s))s=title('',v);
    if(s.length>24){var cut=s.slice(0,25),sp=cut.lastIndexOf(' ');s=(sp>10?cut.slice(0,sp):s.slice(0,23)).replace(/[\s,;:.]+$/,'')+'…'}
    return s}
  // ISS passes over a place: the station's position from its public orbital elements (tle, two lines from CelesTrak) through SGP4 (sat:
  // satellite.js, bundled with the page, MIT), sampled every 10 s for `hours` from `from` (ms). A pass is the time it spends over 10
  // degrees; it is visible when, for at least a minute of it, the station is in sunlight (outside the Earth's shadow, a cylinder behind
  // the Earth) while the sky is dark where the observer stands (the sun 6 degrees or more below the horizon). Returns the passes in time order:
  // {start, end, tmax (ms), max (degrees), az0, azmax, az1 (degrees), vis}
  function issPasses(sat,tle,lat,lon,from,hours){
    var rec=sat.twoline2satrec(tle[0],tle[1]),gd={longitude:lon*D,latitude:lat*D,height:0},out=[],cur=null,end=from+hours*3600e3;
    function lit(r,d){var s=sunPos(d),u=[Math.cos(s.dec)*Math.cos(s.ra),Math.cos(s.dec)*Math.sin(s.ra),Math.sin(s.dec)],k=r.x*u[0]+r.y*u[1]+r.z*u[2];
      if(k>=0)return true;var px=r.x-k*u[0],py=r.y-k*u[1],pz=r.z-k*u[2];return Math.sqrt(px*px+py*py+pz*pz)>6371}
    for(var t=from;t<=end;t+=10000){var d=new Date(t),pv=sat.propagate(rec,d);if(!pv||!pv.position)continue;
      var la=sat.ecfToLookAngles(gd,sat.eciToEcf(pv.position,sat.gstime(d))),el=la.elevation/D,az=(la.azimuth/D+360)%360;
      if(el>=10){var v=lit(pv.position,d)&&sunEl(lat,lon,d)<=-6;
        if(!cur)cur={start:t,az0:az,max:el,tmax:t,azmax:az,vis:false,n:0};
        if(el>cur.max){cur.max=el;cur.tmax=t;cur.azmax=az}cur.end=t;cur.az1=az;if(v&&++cur.n>=6)cur.vis=true}
      else if(cur){out.push(cur);cur=null}}
    if(cur)out.push(cur);
    return out}
  /* ===== Look Up: the visibility model's answer in words (docs/LOOKUP.md section 3). Pure: v from visibility(), clouds the forecast sky
     cover at launch time in percent (null when there is no forecast), padKm the distance from the observer to the pad.
     Five levels, and the one thing that limits the view, so the headline reason is the real one (field reports from Miami, Nov 2026):
       Below horizon  the rocket never rises 3 degrees above your horizon (the only case worded as not seeing it at all)
       Unlikely       daylight (a bright sky hides all but a faint trail), far and faint at night, or 90 percent cloud
       Maybe          in view but low, short or far, or a close daylight trail
       Likely         in view at night or twilight for 30 seconds or more, at least 4 degrees up
       Yes            in view at night or twilight for a minute or more, at least 5 degrees up, a sunlit plume or within 400 km
     Clouds come last: 90 percent or more makes it Unlikely, 50 to 89 percent takes one level off. Without a forecast they are not counted.
     Sound reaches you at about 343 m/s (air at 20 C), from the pad; past SOUNDKM the rumble is usually lost, so no number is given. ===== */
  var SOUNDKM=60,SOUND=0.343,LEVELS=['Below horizon','Unlikely','Maybe','Likely','Yes'];
  function lookUp(v,clouds,padKm){
    var b=v.best,c=typeof clouds==='number'&&isFinite(clouds)?Math.round(clouds):null,out={level:'Below horizon',limit:'horizon',reason:'',tip:null,best:b,clouds:c,cloudsKnown:c!==null,
      jelly:v.jelly,sound:isFinite(padKm)&&padKm<=SOUNDKM?Math.max(1,Math.round(padKm/SOUND)):null,from:v.first,to:v.last,dur:v.dur},
      up=null;
    for(var i=0;i<v.samples.length;i++){var x=v.samples[i];if(x.el>=MINEL&&(!up||x.range<up.range))up=x}
    var at=b||up;if(at){out.az=Math.round(at.az)%360;out.dir=dir16(at.az);out.el=Math.round(at.el);out.at=at.t}
    function tip(){return 'If the sky is very clear, look low toward the '+DIRWORD[out.dir]+' for a small bright dot or a thin trail.'}
    if(!up){out.reason='It stays below your horizon from here, because the Earth curves away.';return done()}
    if(!b){
      if(up.sky==='day'){out.level='Unlikely';out.limit='daylight';out.reason='Daylight: the rocket climbs above your horizon, but in a bright sky it is only a faint trail.';out.tip=tip()}
      else{out.level='Unlikely';out.limit='distance';out.reason='It climbs above your horizon, but it stays far away, so its light is faint.'}
      return done()}
    if(b.sky==='day'){out.limit='daylight';out.tip=tip();
      if(b.range<=150&&b.el>=10){out.level='Maybe';out.reason='Daylight: it is close enough that its trail may show, but a bright sky makes it easy to miss.'}
      // SLS's daylight reach (VDAY): in view half a minute and 4 degrees up, its trail may show; never more than Maybe in daylight
      else if(v.dayKm>RANGE.day&&v.visSec>=30&&b.el>=4){out.level='Maybe';out.reason='Daylight: a rocket this large leaves a trail that may show this far away, but in a bright sky it is faint and easy to miss.'}
      else{out.level='Unlikely';out.reason='Daylight: the rocket climbs above your horizon, but in a bright sky it is only a faint trail.'}
      return done()}
    var strong=b.reg==='lit'||b.range<=400;
    if(v.visSec>=60&&b.el>=5&&strong){out.level='Yes';out.limit=null;
      out.reason=b.reg==='lit'?(v.jelly==='High'?'It climbs into sunlight above a dark sky, so the plume may glow like a jellyfish.':'It climbs into sunlight above a darker sky, so the plume should stand out.')
        :'Its engine flame should stand out against the dark sky.'}
    else if(v.visSec>=30&&b.el>=4){out.level='Likely';out.limit=b.el<10?'low':'distance';
      out.reason=b.el<10?'It stays low, about '+Math.round(b.el)+' degrees up, but against a dark sky its light should show.':'It is far away, but against a dark sky its light should show.'}
    else{out.level='Maybe';
      if(v.capBy==='short'||v.visSec<30){out.limit='short';out.reason='It is in view for only about '+Math.max(1,Math.round(v.visSec))+' seconds.'}
      else if(b.el<4){out.limit='low';out.reason='It stays very low, about '+Math.max(1,Math.round(b.el))+' degrees above the horizon, so trees and buildings may hide it.'}
      else{out.limit='distance';out.reason='It is far away, so it will look small and faint.'}}
    // the sky just after sunset or before sunrise is still bright (bright(), REVIEW-FABLE.md M1): never a plain Yes with the sun less than 2
    // degrees down at the best moment
    if(out.level==='Yes'&&b.sun>-2){out.level='Likely';out.limit='twilight';
      out.reason='The sky is still bright, just after sunset or before sunrise, so it is harder to pick out. '+out.reason}
    return done();
    function done(){
      if(c!==null&&out.level!=='Below horizon'){var k=LEVELS.indexOf(out.level);
        if(c>=90){out.level='Unlikely';out.limit='clouds';out.reason='Clouds: '+c+' percent sky cover is forecast, which will probably hide it.'}
        else if(c>=50&&k>1){out.level=LEVELS[k-1];out.limit='clouds';out.reason='Clouds: '+c+' percent sky cover is forecast and may hide it. '+out.reason}}
      // a time not confirmed (REVIEW-FABLE.md M4): the sun is worked out from a placeholder, so never more than Maybe, and said so
      if(v.tbc&&out.level!=='Below horizon'){out.tbc=true;if(LEVELS.indexOf(out.level)>2){out.level='Maybe';out.limit='time'}
        out.reason='Time not confirmed, so this is a rough guess. '+out.reason}
      out.verdict=out.level;out.rank=LEVELS.indexOf(out.level);return out}}
  var DIRWORD={N:'north',NNE:'north northeast',NE:'northeast',ENE:'east northeast',E:'east',ESE:'east southeast',SE:'southeast',SSE:'south southeast',S:'south',SSW:'south southwest',SW:'southwest',WSW:'west southwest',W:'west',WNW:'west northwest',NW:'northwest',NNW:'north northwest'};
  return {flightMap:flightMap,lookUp:lookUp,LEVELS:LEVELS,SOUNDKM:SOUNDKM,shortName:shortName,title:title,fullName:fullName,undisclosed:undisclosed,govt:govt,issPasses:issPasses,SITES:SITES,PROF:PROF,EVENTS:EVENTS,RANGE:RANGE,VDAY:VDAY,MINEL:MINEL,staging:staging,interp:interp,track:track,visibility:visibility,bright:bright,litCap:litCap,COAST:COAST,look:look,sunEl:sunEl,sunAz:sunAz,sunPos:sunPos,skyOf:skyOf,sunCross:sunCross,shadowH:shadowH,shadowFromEl:shadowFromEl,dir16:dir16,dist:dist,dest:dest,subsolar:subsolar};
})();
if(typeof module!=='undefined')module.exports=ORB;
