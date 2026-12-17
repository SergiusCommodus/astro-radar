/* Countdown wallpaper (Phase 5 M3): from a launch page, a phone wallpaper (1170 by 2532) and a square card (1080 by 1080), drawn on a canvas in the
   visitor's browser: the liftoff day and time in their own zone, how long to go when it is made, the rocket and the Look Up verdict for their ZIP.
   Never the ZIP code or the place. Loaded only on the tap (lookup.js). */
(function(){
  var doc=document,WP=window.WP={};
  function tr(s){return (window.ES_tr&&window.ES_tr(s))||s}
  function el(t,c,x){var e=doc.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
  var F='"Barlow Condensed","Barlow",system-ui,sans-serif',B='"Barlow",system-ui,sans-serif';
  function stars(g,w,h,id){var seed=0,i;for(i=0;i<id.length;i++)seed=(seed*31+id.charCodeAt(i))>>>0;
    function rnd(){seed=(seed*1664525+1013904223)>>>0;return seed/4294967296}
    g.fillStyle='#04050C';g.fillRect(0,0,w,h);
    for(i=0;i<Math.round(w*h/9000);i++){g.fillStyle='rgba(220,230,255,'+(0.25+rnd()*0.6).toFixed(2)+')';var s=rnd()<0.12?3:2;g.fillRect(Math.floor(rnd()*w),Math.floor(rnd()*h),s,s)}}
  function wrap(g,text,x,y,max,lh,maxLines){var ws=String(text).split(' '),line='',n=0,i;for(i=0;i<ws.length;i++){var t=line?line+' '+ws[i]:ws[i];if(g.measureText(t).width>max&&line){g.fillText(line,x,y);y+=lh;n++;line=ws[i];if(n>=maxLines-1)break}else line=t}
    if(line)g.fillText(line,x,y);return y}
  // how long to go as a short phrase, worked out when the picture is made (a picture does not tick)
  function togo(ms){var s=Math.round((ms-Date.now())/1000);if(s<=0)return tr('Liftoff');var d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60);
    return d>=1?d+(d===1?' day ':' days ')+h+' h to go':h>=1?h+' h '+m+' min to go':Math.max(1,m)+' min to go'}
  function draw(kind,LU){
    var w=kind==='phone'?1170:1080,h=kind==='phone'?2532:1080,c=doc.createElement('canvas');c.width=w;c.height=h;var g=c.getContext('2d'),t0=LU.t0(),d=new Date(t0),v=LU.last||null,x=kind==='phone'?100:90,y0=kind==='phone'?820:150;
    stars(g,w,h,LU.L.id||'x');
    g.fillStyle='#9FB4FF';g.font='600 44px '+B;g.fillText(tr('LIFTOFF'),x,y0);
    g.fillStyle='#FFFFFF';g.font='600 '+(kind==='phone'?150:120)+'px '+F;var y=wrap(g,LU.name||'',x,y0+(kind==='phone'?170:130),w-2*x,kind==='phone'?160:128,3);
    g.font='600 '+(kind==='phone'?96:78)+'px '+F;y+=kind==='phone'?150:110;
    g.fillText(d.toLocaleDateString(undefined,{weekday:'long',month:'long',day:'numeric'}),x,y);
    g.fillText(d.toLocaleTimeString(undefined,{hour:'numeric',minute:'2-digit',timeZoneName:'short'}),x,y+(kind==='phone'?110:90));
    g.fillStyle='#C9D3F2';g.font='500 52px '+B;g.fillText(togo(t0),x,y+(kind==='phone'?220:180));
    var yy=y+(kind==='phone'?320:270);
    var vh=doc.querySelector('.lp-meta .sub'),veh=vh?vh.textContent.split(' · ')[0]:'';if(veh){g.font='500 44px '+B;g.fillText(veh,x,yy);yy+=64}
    if(v){g.fillStyle='#FFFFFF';g.font='600 52px '+B;g.fillText(tr('Look Up')+': '+tr(v.level)+(v.dir?', '+tr('face')+' '+tr(v.dir):''),x,yy)}
    g.fillStyle='#FFFFFF';g.font='600 52px '+F;g.fillText('ASTRO RADAR',x,h-(kind==='phone'?330:100));g.fillStyle='#9FB4FF';g.font='500 36px '+B;g.fillText('astroradar.io',x,h-(kind==='phone'?270:50));
    return c}
  WP.open=function(LU){
    var host=doc.getElementById('wpGo'),old=doc.getElementById('wpBox');if(old){old.remove();return}
    var box=el('div','wp-box');box.id='wpBox';host.insertAdjacentElement('afterend',box);
    var ld=doc.fonts&&doc.fonts.load?Promise.all([doc.fonts.load('600 100px "Barlow Condensed"'),doc.fonts.load('500 40px "Barlow"'),doc.fonts.load('600 40px "Barlow"')]).catch(function(){}):Promise.resolve();
    ld.then(function(){['phone','square'].forEach(function(k){
      var c=draw(k,LU),fig=el('figure','wp-fig'),acts=el('div','wp-acts');c.className='wp-c wp-'+k;c.setAttribute('role','img');c.setAttribute('aria-label',tr(k==='phone'?'Phone wallpaper':'Square card')+': '+(LU.name||''));
      fig.appendChild(c);fig.appendChild(el('figcaption',null,tr(k==='phone'?'Phone wallpaper':'Square card')));fig.appendChild(acts);box.appendChild(fig);
      c.toBlob(function(b){if(!b)return;var nm='astro-radar-'+(LU.L.id||'launch').slice(0,12)+'-'+k+'.png',f=null;try{f=new File([b],nm,{type:'image/png'})}catch(e){}
        if(f&&navigator.share&&navigator.canShare&&navigator.canShare({files:[f]})){var s=el('button','q',tr('Share'));s.type='button';s.addEventListener('click',function(){navigator.share({files:[f],title:LU.name||''}).catch(function(){})});acts.appendChild(s)}
        var a=el('a','q',tr('Save the picture'));a.href=URL.createObjectURL(b);a.download=nm;acts.appendChild(a)},'image/png')})})};
})();
