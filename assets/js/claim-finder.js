/* Home page: "Is this your repeater?" finder. Searches the repeater directory
   (repeaters_public) by name, prefix or public key and links each match to its
   claim form on /repeaters/ (#claim-<id>). A hex search also checks what the
   analyzer hears, so a repeater whose stored key is stale is still found. */
(function () {
  var root = document.getElementById('cf');
  if (!root) return;
  var API = (root.getAttribute('data-api') || '').replace(/\/$/, '');
  var ANALYZER = (root.getAttribute('data-analyzer') || '').replace(/\/$/, '');
  var DIR = root.getAttribute('data-directory') || '/repeaters/';
  var input = document.getElementById('cf-q');
  var out = document.getElementById('cf-results');

  var esc = function (t) {
    return String(t == null ? '' : t).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  };
  var norm = function (s) { return String(s || '').toLowerCase().replace(/[^a-z0-9]/g, ''); };
  // "B1 45 FA", "0xb145", "b1:45:fa…" → "b145fa"; null when it isn't hex
  var asHex = function (s) {
    var h = String(s || '').trim().toLowerCase().replace(/^0x/, '').replace(/[\s:.-]/g, '');
    return /^[0-9a-f]{2,64}$/.test(h) ? h : null;
  };

  var repeaters = null, live = null, loading = null, liveLoading = null;

  function loadDirectory() {
    if (repeaters) return Promise.resolve(repeaters);
    if (!loading) {
      var fields = 'id,name,area,public_key,prefix,prefix_2byte,prefix_3byte,owner_name,owner_callsign,managers_list';
      loading = fetch(API + '/api/collections/repeaters_public/records?perPage=500&sort=name&fields=' + fields)
        .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
        .then(function (d) { repeaters = d.items || []; return repeaters; })
        .catch(function (e) { loading = null; throw e; });
    }
    return loading;
  }
  function loadLive() {
    if (live) return Promise.resolve(live);
    if (!liveLoading) {
      liveLoading = fetch(ANALYZER + '/api/nodes?limit=2000')
        .then(function (r) { return r.json(); })
        .then(function (d) {
          live = (d.nodes || []).filter(function (n) { return n.role === 'repeater'; })
            .map(function (n) { n.public_key = (n.public_key || '').toLowerCase(); return n; });
          return live;
        })
        .catch(function () { live = []; return live; });
    }
    return liveLoading;
  }

  // The directory entry a live node belongs to: same key, else the only entry with
  // its 2-byte prefix reserved, else the only entry with the same name.
  function entryFor(n) {
    var k = n.public_key, nm = norm(n.name);
    var byKey = repeaters.filter(function (r) { return r.public_key && r.public_key.toLowerCase() === k; });
    if (byKey.length) return byKey[0];
    var byP2 = repeaters.filter(function (r) { return r.prefix_2byte && k.indexOf(r.prefix_2byte.toLowerCase()) === 0; });
    if (byP2.length === 1) return byP2[0];
    var byName = repeaters.filter(function (r) { return norm(r.name) === nm; });
    return byName.length === 1 ? byName[0] : null;
  }

  function search(q) {
    var hex = asHex(q), n = norm(q), hits = [];
    var add = function (r, why) { if (hits.every(function (h) { return h.r.id !== r.id; })) hits.push({ r: r, why: why }); };
    repeaters.forEach(function (r) {
      var key = (r.public_key || '').toLowerCase();
      var codes = [r.prefix, r.prefix_2byte, r.prefix_3byte].map(function (c) { return (c || '').toLowerCase(); });
      if (hex && hex.length >= 2 && (key.indexOf(hex) === 0 || codes.some(function (c) { return c && (c.indexOf(hex) === 0 || hex.indexOf(c) === 0 && c.length >= 4); })))
        add(r, 'key');
      else if (n.length >= 2 && norm(r.name).indexOf(n) >= 0) add(r, 'name');
    });
    return hits;
  }

  var seq = 0;
  function run() {
    var q = input.value.trim(), mine = ++seq;
    if (q.length < 2) { out.innerHTML = ''; return; }
    out.innerHTML = '<p class="cf-note">Searching…</p>';
    loadDirectory().then(function () {
      if (mine !== seq) return;
      var hits = search(q), hex = asHex(q);
      // A hex search of 4+ characters also checks the keys the mesh hears right now.
      if (!hex || hex.length < 4) { show(hits, [], q); return; }
      loadLive().then(function () {
        if (mine !== seq) return;
        var unlisted = [];
        live.filter(function (nd) { return nd.public_key.indexOf(hex) === 0; }).forEach(function (nd) {
          var r = entryFor(nd);
          if (r) { if (hits.every(function (h) { return h.r.id !== r.id; })) hits.push({ r: r, why: 'live', heardAs: nd.name }); }
          else unlisted.push(nd);
        });
        show(hits, unlisted, q);
      });
    }).catch(function () {
      if (mine === seq) out.innerHTML = '<p class="cf-note bad">The repeater directory couldn’t be reached. Try the <a href="' + esc(DIR) + '">directory page</a>.</p>';
    });
  }

  function show(hits, unlisted, q) {
    var html = '';
    if (hits.length) {
      html += '<ul class="cf-list">' + hits.slice(0, 8).map(function (h) {
        var r = h.r, owned = !!(r.owner_name || r.owner_callsign || r.managers_list);
        var code = (r.prefix_3byte || r.prefix_2byte || r.prefix || (r.public_key || '').slice(0, 6)).toUpperCase();
        return '<li class="cf-item">' +
          '<div class="cf-main"><strong>' + esc(r.name) + '</strong>' +
            (code ? ' <span class="cf-code">' + esc(code) + '</span>' : '') +
            '<span class="cf-sub">' + [r.area ? esc(r.area) : '',
              owned ? 'Owner: ' + esc(r.owner_name || r.managers_list.split(',')[0]) : '<span class="cf-open">No owner yet</span>',
              h.heardAs && norm(h.heardAs) !== norm(r.name) ? 'heard as “' + esc(h.heardAs) + '”' : ''].filter(Boolean).join(' · ') + '</span></div>' +
          '<a class="btn ' + (owned ? 'btn-secondary' : 'btn-primary') + ' cf-go" href="' + esc(DIR) + '#claim-' + esc(r.id) + '">' +
            (owned ? 'Help manage' : 'Claim it') + '</a></li>';
      }).join('') + '</ul>';
      if (hits.length > 8) html += '<p class="cf-note">' + (hits.length - 8) + ' more — type more of the name or key to narrow it down.</p>';
    }
    if (unlisted.length) {
      html += '<p class="cf-note">Heard on the mesh but not in the directory yet: ' +
        unlisted.slice(0, 4).map(function (nd) { return '<strong>' + esc(nd.name || nd.public_key.slice(0, 8)) + '</strong>'; }).join(', ') +
        '. Repeaters that advertise a location inside the Lafayette area are added automatically within the hour. ' +
        'If yours has no location set, set one or email <a href="mailto:info@acadianamesh.com">info@acadianamesh.com</a>.</p>';
    }
    if (!hits.length && !unlisted.length) {
      html = '<p class="cf-note">No repeater matches “' + esc(q) + '”. Try its name or the first few characters of its public key ' +
        '(or its prefix, like B145). Not listed? Email <a href="mailto:info@acadianamesh.com">info@acadianamesh.com</a>.</p>';
    }
    out.innerHTML = html;
  }

  var t;
  input.addEventListener('input', function () { clearTimeout(t); t = setTimeout(run, 200); });
  input.addEventListener('focus', function () { loadDirectory().catch(function () {}); }, { once: true });
  root.querySelector('form').addEventListener('submit', function (e) { e.preventDefault(); clearTimeout(t); run(); });
})();
