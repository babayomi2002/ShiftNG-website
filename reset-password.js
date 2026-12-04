// Password reset page (replaces the old bridge page on a personal GitHub
// site; audit PM-R15, 4 Dec 2026). The reset email links here with
// ?token_hash=...&type=recovery. On a phone with ShiftNG build 9 or later,
// Android opens the app directly (App Links, /.well-known/assetlinks.json)
// and this page is never seen. Otherwise the button passes the same
// details to the app through its own shiftng:// link.
(function () {
  var params = new URLSearchParams(window.location.search);
  var keep = new URLSearchParams();
  ['token_hash', 'type', 'error_code', 'error_description'].forEach(function (name) {
    var value = params.get(name);
    if (value) keep.set(name, value);
  });
  var query = keep.toString();
  document.getElementById('open-app').href = 'shiftng://reset-password' + (query ? '?' + query : '');
})();
