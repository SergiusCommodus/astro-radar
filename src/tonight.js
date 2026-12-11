/* Sky tonight (Phase 5 M2): which of the five bright planets are up after dark from the visitor's place. Computed in the browser from the
   low precision orbital elements of Paul Schlyter (stjarnhimlen.se/comp/ppcomp.html; about 1 degree for Mercury to Mars, 1 to 2 for Saturn,
   whose small pulls from Jupiter are left out). Checked against Skyfield with the JPL DE421 ephemeris in tests/tonight.test.mjs. Nothing is sent. */
(function(root){
  var D=Math.PI/180,E={ // N, i, w, a, e, M (value, change per day); N, i, w and M in degrees
    mercury:[48.3313,3.24587e-5,7.0047,5.00e-8,29.1241,1.01444e-5,.387098,.205635,5.59e-10,168.6562,4.0923344368],
    venus:[76.6799,2.46590e-5,3.3946,2.75e-8,54.8910,1.38374e-5,.723330,.006773,-1.302e-9,48.0052,1.6021302244],
    mars:[49.5574,2.11081e-5,1.8497,-1.78e-8,286.5016,2.92961e-5,1.523688,.093405,2.516e-9,18.6021,.5240207766],
    jupiter:[100.4542,2.76854e-5,1.3030,-1.557e-7,273.8777,1.64505e-5,5.20256,.048498,4.469e-9,19.8950,.0830853001],
    saturn:[113.6634,2.38980e-5,2.4886,-1.081e-7,339.3939,2.97661e-5,9.55475,.055546,-9.499e-9,316.9670,.0334442282]};
  var NAMES=['mercury','venus','mars','jupiter','saturn'];
  function rev(x){return ((x%360)+360)%360}
  function kepler(M,e){var E0=M+e/D*Math.sin(M*D)*(1+e*Math.cos(M*D)),i,d;for(i=0;i<8;i++){d=(E0-e/D*Math.sin(E0*D)-M)/(1-e*Math.cos(E0*D));E0-=d;if(Math.abs(d)<1e-7)break}return E0}
  function helio(p,d){var N=rev(p[0]+p[1]*d),i=p[2]+p[3]*d,w=rev(p[4]+p[5]*d),a=p[6],e=p[7]+p[8]*d,M=rev(p[9]+p[10]*d),Ea=kepler(M,e),
    x=a*(Math.cos(Ea*D)-e),y=a*Math.sqrt(1-e*e)*Math.sin(Ea*D),r=Math.sqrt(x*x+y*y),v=Math.atan2(y,x)/D,u=(v+w)*D,n=N*D,ic=i*D;
    return [r*(Math.cos(n)*Math.cos(u)-Math.sin(n)*Math.sin(u)*Math.cos(ic)),r*(Math.sin(n)*Math.cos(u)+Math.cos(n)*Math.sin(u)*Math.cos(ic)),r*Math.sin(u)*Math.sin(ic)]}
  function sunXY(d){var w=282.9404+4.70935e-5*d,e=.016709-1.151e-9*d,M=rev(356.0470+.9856002585*d),Ea=M+e/D*Math.sin(M*D)*(1+e*Math.cos(M*D)),
    x=Math.cos(Ea*D)-e,y=Math.sqrt(1-e*e)*Math.sin(Ea*D),r=Math.sqrt(x*x+y*y),lon=(Math.atan2(y,x)/D+w)*D;return [r*Math.cos(lon),r*Math.sin(lon)]}
  // where each planet is for one observer and instant: {name, az (degrees from north), el (degrees above the horizon)}
  function planets(date,lat,lon){
    var d=date.getTime()/864e5+2440587.5-2451543.5,s=sunXY(d),ob=(23.4393-3.563e-7*d)*D,sp=ORB.sunPos(date),out=[];
    NAMES.forEach(function(nm){var h=helio(E[nm],d),x=h[0]+s[0],y=h[1]+s[1],z=h[2],
      ye=y*Math.cos(ob)-z*Math.sin(ob),ze=y*Math.sin(ob)+z*Math.cos(ob),ra=Math.atan2(ye,x),dec=Math.atan2(ze,Math.sqrt(x*x+ye*ye)),
      ha=(sp.gmst*15+lon)*D-ra,sl=Math.sin(lat*D),cl=Math.cos(lat*D),
      el=Math.asin(sl*Math.sin(dec)+cl*Math.cos(dec)*Math.cos(ha))/D,
      az=(Math.atan2(-Math.cos(dec)*Math.sin(ha),Math.sin(dec)*cl-Math.cos(dec)*sl*Math.cos(ha))/D+360)%360;
      out.push({name:nm,az:az,el:el})});
    return out}
  // the moment to look: now when the sun is 6 degrees or more down, else the time the sun reaches 12 degrees down this evening; null when it never does
  function when(lat,lon,now){var t=now.getTime();if(ORB.sunEl(lat,lon,now)<=-6)return now;var c=ORB.sunCross(lat,lon,now,-12,-1);return c&&c>t&&c-t<14*36e5?new Date(c):null}
  // the planets 10 degrees or more above the horizon then, brightest first (Venus, Jupiter, Mars, Saturn, Mercury)
  var ORDER={venus:0,jupiter:1,mars:2,saturn:3,mercury:4};
  function tonight(now,lat,lon){var t=when(lat,lon,now);if(!t)return {at:null,list:[]};
    return {at:t,list:planets(t,lat,lon).filter(function(p){return p.el>=10}).sort(function(a,b){return ORDER[a.name]-ORDER[b.name]})}}
  var API={planets:planets,tonight:tonight,when:when};
  if(typeof module!=='undefined'&&module.exports)module.exports=API;else root.TONIGHT=API;
})(typeof window!=='undefined'?window:globalThis);
