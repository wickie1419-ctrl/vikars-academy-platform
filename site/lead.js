// Remembers where a visitor came from, pre-fills the demo form from the page they were on, and counts WhatsApp taps.
(function(){
 var S;try{S=sessionStorage;S.getItem('va')}catch(e){S={getItem:function(){return null},setItem:function(){}}}
 var q=new URLSearchParams(location.search),ref='';
 try{ref=document.referrer?new URL(document.referrer).hostname:''}catch(e){}
 if(ref===location.hostname)ref='';
 if(!S.getItem('va_src')){S.setItem('va_src',q.get('utm_source')||q.get('src')||ref||'direct');S.setItem('va_land',location.pathname)}
 document.addEventListener('click',function(e){
  var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;
  if(/#demo$/.test(a.getAttribute('href'))){var d=a.dataset;S.setItem('va_pick',JSON.stringify({'class':d['class'],board:d.board,format:d.format}))}
  if(a.href.indexOf('https://wa.me/')===0&&window.gtag)gtag('event','whatsapp_click',{page:location.pathname,from_form:a.id==='walink'});
 });
 function fill(){
  var f=document.getElementById('form'),s=document.getElementById('dsrc');if(!f||!s)return;
  s.value=(S.getItem('va_src')||'direct')+' (first page: '+(S.getItem('va_land')||'/')+')';
  var p={};try{p=JSON.parse(S.getItem('va_pick')||'{}')||{}}catch(e){}
  ['class','board','format'].forEach(function(n){if(!p[n])return;f.querySelectorAll('input[name="'+n+'"]').forEach(function(r){if(r.value===p[n])r.checked=true})});
 }
 fill();
})();
