document.addEventListener('DOMContentLoaded', function () {
  var pc = document.getElementById('pc'), pb = document.getElementById('pb');
  if (pc && pb) pc.addEventListener('change', function () { pb.classList.toggle('on', pc.checked); });
  document.querySelectorAll('a[data-confirm]').forEach(function (a) {
    a.addEventListener('click', function (ev) { if (!confirm(a.dataset.confirm)) ev.preventDefault(); });
  });
  var el = document.getElementById('poll');
  if (!el) return;
  var cid = el.dataset.cid, lang = el.dataset.lang;
  (function poll() {
    fetch('/api/status/' + cid).then(function (r) { return r.json(); }).then(function (d) {
      var pre = document.getElementById('plog'); if (pre) pre.textContent = d.log.join('\n') || '…';
      if (!d.running) { location.replace(d.report ? '/report/' + cid + '?lang=' + lang : '/progress/' + cid + '?lang=' + lang); return; }
      setTimeout(poll, 3000);
    }).catch(function () { setTimeout(poll, 4000); });
  })();
});
