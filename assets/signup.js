(function(){
  var DEFAULT_ENDPOINT='https://assets.mailerlite.com/jsonp/2843084/forms/205810899063145954/subscribe';
  document.querySelectorAll('.wh-signup form').forEach(function(f){
    if(f.getAttribute('data-wh-bound')){return;}
    f.setAttribute('data-wh-bound','1');
    f.setAttribute('novalidate','novalidate');
    f.addEventListener('submit',function(e){
      e.preventDefault();
      var box=f.closest('.wh-signup')||{};
      var ENDPOINT=(box.getAttribute&&box.getAttribute('data-endpoint'))||DEFAULT_ENDPOINT;
      var btn=f.querySelector('button[type="submit"], button');
      var msg=f.parentNode.querySelector('.wh-msg');
      var emailInput=f.querySelector('input[type="email"]');
      var consentInput=f.querySelector('input[type="checkbox"]');
      var email=emailInput?emailInput.value.trim():'';

      if(emailInput){emailInput.removeAttribute('aria-invalid');}
      if(consentInput){consentInput.removeAttribute('aria-invalid');}

      if(!email||!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)){
        if(emailInput){emailInput.setAttribute('aria-invalid','true');emailInput.focus();}
        if(msg){msg.className='wh-msg err';msg.textContent='Please enter a valid email address.';}
        return;
      }
      if(consentInput&&!consentInput.checked){
        consentInput.setAttribute('aria-invalid','true');
        consentInput.focus();
        if(msg){msg.className='wh-msg err';msg.textContent='Please check the consent box so I have your permission to email you.';}
        return;
      }

      btn.disabled=true;
      if(msg){msg.className='wh-msg';msg.textContent='Sending...';}
      var fd=new FormData();
      fd.append('fields[email]',email);
      fd.append('ml-submit','1');
      fd.append('anticsrf','true');
      fetch(ENDPOINT,{method:'POST',body:fd}).then(function(r){return r.json();}).then(function(d){
        if(d&&d.success){
          msg.className='wh-msg ok';
          msg.textContent=(box.getAttribute&&box.getAttribute('data-ok'))||'Almost there. Check your email and confirm your address, and I will send you the link to the free library. If you have signed up before, the link is in the first email I sent you.';
          f.style.display='none';
        }else{
          throw new Error('fail');
        }
      }).catch(function(){
        if(msg){msg.className='wh-msg err';msg.textContent='Something went wrong. Please try again, or email matthew@wordandhope.com.';}
        btn.disabled=false;
      });
    });
  });
})();
