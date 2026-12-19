# makes _t.html: the app plus a fake voice (this test browser has none). Test-only, not committed.
src = open('/home/user/zelda-guide/index.html').read()
shim = '''<script>
window.__said=[]; window.__voices=[{name:'Albert',lang:'en-US',voiceURI:'com.apple.speech.synthesis.voice.Albert'},{name:'Samantha',lang:'en-US',voiceURI:'com.apple.voice.compact.en-US.Samantha'},{name:'Ava (Enhanced)',lang:'en-US',voiceURI:'com.apple.voice.enhanced.en-US.Ava'}];
window.SpeechSynthesisUtterance=function(t){this.text=t;this._ev={};};
SpeechSynthesisUtterance.prototype.addEventListener=function(n,f){(this._ev[n]=this._ev[n]||[]).push(f)};
window.speechSynthesis={speaking:false,getVoices(){return __voices},cancel(){__said.push('<cancel>')},speak(u){__said.push({text:u.text,voice:u.voice&&u.voice.name});window.__lastU=u;}};
window.__boundary=function(ci){const u=__lastU; u.onboundary&&u.onboundary({name:'word',charIndex:ci});};
window.__end=function(){const u=__lastU; u.onend&&u.onend({}); (u._ev.end||[]).forEach(f=>f({}));};
window.__errs=[]; window.addEventListener('error', e => __errs.push(e.message));
</script>'''
open('/home/user/zelda-guide/_t.html','w').write(src.replace('<meta charset="utf-8">', '<meta charset="utf-8">'+shim, 1))
