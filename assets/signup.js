(function(){
  var DEFAULT_ENDPOINT='https://assets.mailerlite.com/jsonp/2843084/forms/205810899063145954/subscribe';
  document.querySelectorAll('.wh-signup form').forEach(function(f){
    if(f.getAttribute('data-wh-bound')){return;}
    f.setAttribute('data-wh-bound','1');
    f.addEventListener('submit',function(e){
      e.preventDefault();
      var ENDPOINT=(f.closest('.wh-signup')||{}).getAttribute&&f.closest('.wh-signup').getAttribute('data-endpoint')||DEFAULT_ENDPOINT;
      var btn=f.querySelector('button'),msg=f.parentNode.querySelector('.wh-msg'),email=f.querySelector('input[type=email]').value.trim();
      if(!email){return;}
      btn.disabled=true;msg.className='wh-msg';msg.textContent='Sending...';
      var fd=new FormData();fd.append('fields[email]',email);fd.append('ml-submit','1');fd.append('anticsrf','true');
      fetch(ENDPOINT,{method:'POST',body:fd}).then(function(r){return r.json();}).then(function(d){
        if(d&&d.success){msg.className='wh-msg ok';msg.textContent=(f.closest('.wh-signup').getAttribute('data-ok')||'Almost there. Check your email and confirm your address, and I will send you the link to the free library. If you have signed up before, the link is in the first email I sent you.');f.style.display='none';}
        else{throw new Error('fail');}
      }).catch(function(){
        msg.className='wh-msg err';msg.textContent='Something went wrong. Please try again, or email matthew@wordandhope.com.';btn.disabled=false;
      });
    });
  });
})();
