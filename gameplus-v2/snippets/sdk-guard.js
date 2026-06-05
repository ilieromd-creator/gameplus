// Safe loader snippet for external SDKs (OneSignal example)
// Usage (Jinja2):
// {% if ONESIGNAL_APP_ID %}
// <script src="/snippets/sdk-guard.js" data-appid="{{ ONESIGNAL_APP_ID }}" defer></script>
// {% endif %}

(function loadOneSignalSafely(){
  try{
    var appId = document.currentScript && document.currentScript.getAttribute('data-appid');
    if(!appId) return;
    var s = document.createElement('script');
    s.src = 'https://cdn.onesignal.com/sdks/OneSignalSDK.js';
    s.async = true; s.defer = true;
    s.onload = function(){
      try{
        window.OneSignal = window.OneSignal || [];
        OneSignal.push(function(){
          OneSignal.init({ appId: appId });
        });
      } catch(e){ console.error('OneSignal init failed', e); }
    };
    s.onerror = function(e){ console.error('Failed to load OneSignal SDK', e); };
    document.head.appendChild(s);
  }catch(e){ console.error('SDK loader failed', e); }
})();
