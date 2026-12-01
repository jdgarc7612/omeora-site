(function(){
  var SUPABASE_URL="https://vhdgzetrzcypkanpqzrz.supabase.co";
  var SUPABASE_KEY="sb_publishable_kBjO_LNoqUfizTNbOVXKQw_dgB4PyVF";

  var header=document.querySelector("header");
  function onScroll(){header.classList.toggle("scrolled",window.scrollY>8)}
  onScroll();window.addEventListener("scroll",onScroll,{passive:true});

  var items=document.querySelectorAll(".reveal");
  if("IntersectionObserver" in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target)}})},{rootMargin:"0px 0px -8% 0px"});
    items.forEach(function(el){io.observe(el)});
  } else items.forEach(function(el){el.classList.add("in")});

  var clips=document.querySelectorAll("video.clip");
  var still=window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if("IntersectionObserver" in window&&!still){
    var co=new IntersectionObserver(function(es){es.forEach(function(e){var v=e.target;
      if(e.isIntersecting){if(!v.src){v.src=v.dataset.src}var p=v.play();if(p&&p.catch)p.catch(function(){})}
      else if(v.src){v.pause()}})},{threshold:.35});
    clips.forEach(function(v){co.observe(v)});
  }

  var v=document.getElementById("film"),b=document.getElementById("sound");
  if(v&&b){
    var wave=document.getElementById("wave");
    b.addEventListener("click",function(){
      var on=v.muted;
      v.muted=!on;
      if(on){v.currentTime=0;v.play()}
      b.setAttribute("aria-pressed",on?"true":"false");
      b.querySelector("span").textContent=on?"Sound off":"Sound on";
      wave.setAttribute("d",on?"M15.5 8.5a5 5 0 0 1 0 7M18.5 5.5a9 9 0 0 1 0 13":"m22 9-6 6M16 9l6 6");
    });
  }

  // Cookie choice (EU, EEA, UK and Swiss time zones are asked first; see GA_HEAD in tools/build.py).
  var ga=window.omeoraGA,banner=null;
  function choose(v){
    var host=location.hostname,on=/(^|\.)omeora\.com$/.test(host);
    document.cookie="omeora_consent="+v+"; Max-Age=31536000; Path=/; SameSite=Lax"+(on?"; Domain=omeora.com; Secure":"");
    if(window.gtag)gtag("consent","update",{analytics_storage:v});
    if(ga){ga.choice=v;if(v==="granted")ga.load()}
    if(banner){banner.remove();banner=null}
  }
  function showConsent(){
    if(banner)return;
    banner=document.createElement("div");
    banner.className="consent";banner.setAttribute("role","region");banner.setAttribute("aria-label","Cookie choice");
    banner.innerHTML='<p>We use Google Analytics cookies to see how people find Omeora. No ads, and we never sell your data. <a href="https://app.omeora.com/privacy">Privacy</a></p><div class="consent-btns"><button type="button" class="btn btn-ghost" data-c="denied">Decline</button><button type="button" class="btn btn-ghost" data-c="granted">Accept</button></div>';
    banner.addEventListener("click",function(e){var c=e.target.getAttribute&&e.target.getAttribute("data-c");if(c)choose(c)});
    document.body.appendChild(banner);
  }
  if(ga&&ga.ask&&!ga.choice)showConsent();
  document.querySelectorAll("[data-cookie-settings]").forEach(function(b){b.addEventListener("click",showConsent)});

  var form=document.getElementById("join-form");
  if(!form)return;
  var msg=document.getElementById("msg"),input=document.getElementById("email");
  form.addEventListener("submit",function(ev){
    ev.preventDefault();
    if(form.website.value){return}
    var email=input.value.trim();
    if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)){msg.className="msg err";msg.textContent="That email doesn't look quite right.";input.focus();return}
    var btn=form.querySelector("button");btn.disabled=true;btn.style.opacity=".6";
    msg.className="msg";msg.textContent="Adding you…";
    fetch(SUPABASE_URL+"/rest/v1/early_access",{method:"POST",headers:{"apikey":SUPABASE_KEY,"Content-Type":"application/json","Prefer":"return=minimal"},body:JSON.stringify({email:email,source:form.dataset.source||"landing"})})
      .then(function(r){
        if(r.ok||r.status===409){msg.className="msg ok";msg.textContent=r.status===409?"You're already on the list. We'll be in touch.":"You're on the list. We'll email you when your spot opens.";form.reset()}
        else throw new Error(r.status);
      })
      .catch(function(){msg.className="msg err";msg.textContent="Something went wrong. Please try again in a moment."})
      .then(function(){btn.disabled=false;btn.style.opacity=""});
  });
})();
