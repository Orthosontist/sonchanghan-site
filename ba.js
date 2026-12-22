/* Before/after split slider: drag (or arrow keys) to move the divider. Inside a link, a drag does not navigate. */
(function(){
  function init(el){
    if(el._bx)return;el._bx=1;
    var x0=null,moved=false;
    function set(p){p=Math.max(0,Math.min(100,p));el.style.setProperty('--p',p+'%');el.setAttribute('aria-valuenow',Math.round(p))}
    function at(x){var r=el.getBoundingClientRect();set((x-r.left)/r.width*100)}
    el.addEventListener('pointerdown',function(e){x0=e.clientX;moved=false;if(e.pointerType==='mouse'){e.preventDefault();try{el.setPointerCapture(e.pointerId)}catch(_){}}if(!el.closest('a'))at(e.clientX)});
    el.addEventListener('pointermove',function(e){if(x0===null)return;if(!moved&&Math.abs(e.clientX-x0)>4){moved=true;try{el.setPointerCapture(e.pointerId)}catch(_){}}if(moved||!el.closest('a'))at(e.clientX)});
    function up(e){x0=null;try{el.releasePointerCapture(e.pointerId)}catch(_){}}
    el.addEventListener('pointerup',up);el.addEventListener('pointercancel',up);
    el.addEventListener('click',function(e){if(moved){e.preventDefault();e.stopPropagation();moved=false}},true);
    el.addEventListener('dragstart',function(e){e.preventDefault()});var a=el.closest('a');if(a){a.setAttribute('draggable','false');a.addEventListener('dragstart',function(e){e.preventDefault()})}
    el.addEventListener('keydown',function(e){var d={ArrowLeft:-5,ArrowRight:5}[e.key];if(d){e.preventDefault();set(parseFloat(el.getAttribute('aria-valuenow'))+d)}});
  }
  window.bxInit=function(root){(root||document).querySelectorAll('.bx').forEach(init)};
  window.bxInit();
  /* photo type tabs on a case page */
  document.querySelectorAll('.cs-tabs').forEach(function(tabs){
    var box=document.getElementById(tabs.dataset.for),imgs=box.querySelectorAll('img'),full=document.querySelector('.cs-full'),cap=document.querySelector('.cs-when');
    function pick(b){
      tabs.querySelectorAll('button').forEach(function(x){x.classList.toggle('on',x===b);x.setAttribute('aria-selected',x===b)});
      imgs[0].src=b.dataset.a;imgs[1].src=b.dataset.b;imgs[0].alt=b.textContent+' 치료 후';imgs[1].alt=b.textContent+' 치료 전';
      box.style.aspectRatio=b.dataset.asp;box.style.setProperty('--p','50%');box.setAttribute('aria-valuenow',50);
      if(full){full.hidden=!b.dataset.full;full.dataset.full=b.dataset.full||''}
    }
    tabs.querySelectorAll('button').forEach(function(b){b.addEventListener('click',function(){pick(b)})});
  });
  var lb=document.getElementById('csLb');
  if(lb){var li=lb.querySelectorAll('img');
    document.querySelectorAll('.cs-full,.cs-zoom').forEach(function(f){f.addEventListener('click',function(){var u=f.dataset.full.split('|');li[0].src=u[0];li[1].src=u[1];lb.showModal()})});
    lb.addEventListener('click',function(e){if(e.target===lb||e.target.closest('.cs-lbx'))lb.close()});}
})();
