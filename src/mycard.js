/* Share what I can see (Phase 16 A4): from the Next tab, a picture of the launches the visitor's own sky may show in the next 7 days, drawn on a canvas
   in their browser (1080 by 1350): up to three launches with the day and time in their zone, the Look Up verdict and which way to look. Never the ZIP code,
   the place or a note; the picture, its alt text and its file name carry none. Loaded only on the tap (app.js, shareMine). */
(function(){
  var doc=document,MC=window.MC={};
  function tr(s){return (window.ES_tr&&window.ES_tr(s))||s}
  function el(t,c,x){var e=doc.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
  var F='"Barlow Condensed","Barlow",system-ui,sans-serif',B='"Barlow",system-ui,sans-serif';
  function stars(g,w,h){var seed=7,i;function rnd(){seed=(seed*1664525+1013904223)>>>0;return seed/4294967296}
    g.fillStyle='#04050C';g.fillRect(0,0,w,h);
    for(i=0;i<Math.round(w*h/9000);i++){g.fillStyle='rgba(220,230,255,'+(0.25+rnd()*0.6).toFixed(2)+')';var s=rnd()<0.12?3:2;g.fillRect(Math.floor(rnd()*w),Math.floor(rnd()*h),s,s)}}
  function fit(g,text,max){var t=String(text);while(t.length>4&&g.measureText(t).width>max)t=t.slice(0,-2);return t===String(text)?t:t.replace(/\s+$/,'')+'…'}
  // items: [{name, ms, level, dir}] already chosen by the page (at most three, soonest first)
  function draw(items){
    var w=1080,h=1350,c=doc.createElement('canvas');c.width=w;c.height=h;var g=c.getContext('2d'),x=90,y=190;
    stars(g,w,h);
    g.fillStyle='#9FB4FF';g.font='600 44px '+B;g.fillText(tr('FROM MY SKY'),x,y);
    g.fillStyle='#FFFFFF';g.font='600 100px '+F;g.fillText(tr('What I can see this week'),x,y+120);
    var yy=y+270,i;
    for(i=0;i<items.length;i++){var it=items[i],d=new Date(it.ms);
      g.fillStyle='#FFFFFF';g.font='600 76px '+F;g.fillText(fit(g,it.name,w-2*x),x,yy);
      g.fillStyle='#C9D3F2';g.font='500 46px '+B;
      g.fillText(d.toLocaleDateString(undefined,{weekday:'long',month:'long',day:'numeric'})+', '+d.toLocaleTimeString(undefined,{hour:'numeric',minute:'2-digit',timeZoneName:'short'}),x,yy+62);
      g.fillStyle='#FFFFFF';g.font='600 46px '+B;g.fillText(tr('Look Up')+': '+tr(it.level)+(it.dir?', '+tr('face')+' '+tr(it.dir):''),x,yy+122);
      yy+=250}
    g.fillStyle='#9FB4FF';g.font='500 34px '+B;g.fillText(tr('An estimate for my sky, not a promise.'),x,h-190);
    g.fillStyle='#FFFFFF';g.font='600 52px '+F;g.fillText('ASTRO RADAR',x,h-110);g.fillStyle='#9FB4FF';g.font='500 36px '+B;g.fillText('astroradar.io',x,h-60);
    return c}
  MC.open=function(items,host){
    var old=doc.getElementById('mcBox');if(old){if(old.close)old.close();old.remove()}
    var box=el('dialog','mc-box');box.id='mcBox';box.setAttribute('aria-label',tr('What I can see this week'));
    function done(){if(box.close)try{box.close()}catch(e){}box.remove();if(host&&host.focus)host.focus()}
    var x=el('button','lnk',tr('Close'));x.type='button';x.addEventListener('click',done);
    box.addEventListener('cancel',function(e){e.preventDefault();done()});box.addEventListener('click',function(e){if(e.target===box)done()});
    doc.body.appendChild(box);if(box.showModal)box.showModal();else box.setAttribute('open','');
    if(!items.length){box.appendChild(el('p','mc-none',tr('Nothing in the next 7 days should be visible from your sky. Check again after the next launches are listed.')));var a0=el('div','mc-acts');a0.appendChild(x);box.appendChild(a0);x.focus();return}
    var ld=doc.fonts&&doc.fonts.load?Promise.all([doc.fonts.load('600 100px "Barlow Condensed"'),doc.fonts.load('500 40px "Barlow"'),doc.fonts.load('600 40px "Barlow"')]).catch(function(){}):Promise.resolve();
    ld.then(function(){
      var c=draw(items),fig=el('figure','mc-fig'),acts=el('div','mc-acts'),alt=tr('What I can see this week')+': '+items.map(function(i){return i.name+', '+tr(i.level)}).join('; ');
      c.className='mc-c';c.setAttribute('role','img');c.setAttribute('aria-label',alt);fig.appendChild(c);fig.appendChild(acts);box.appendChild(fig);
      c.toBlob(function(b){if(!b){acts.appendChild(x);return}var nm='astro-radar-my-sky.png',f=null;try{f=new File([b],nm,{type:'image/png'})}catch(e){}
        if(f&&navigator.share && navigator.canShare && navigator.canShare({files:[f]})){var s=el('button','lnk',tr('Share'));s.type='button';s.addEventListener('click',function(){navigator.share({files:[f],title:tr('What I can see this week')}).catch(function(){})});acts.appendChild(s)}
        var a=el('a','lnk',tr('Save the picture'));a.href=URL.createObjectURL(b);a.download=nm;acts.appendChild(a);acts.appendChild(x);x.focus()},'image/png')})};
})();
