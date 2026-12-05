/* Repeaters that share a prefix (the first bytes of their public key), worked out
   live from the directory and what the analyzer hears. Used by the public
   Prefixes tab and by Manage → Owner Emails (draft a coordination email).

   Only repeaters the mesh is hearing count: a directory entry is matched to an
   analyzer node (exact key, then its reserved 2-byte prefix, then the same
   name) and that node's key is used, because that's what goes into paths.
   Heard repeaters with no directory entry are included with listed: false. */
window.PrefixGroups = (function () {
  var norm = function (s) { return String(s || '').toLowerCase().replace(/[^a-z0-9]/g, ''); };

  function match(r, live) {
    var key = (r.public_key || '').toLowerCase();
    var hit = key && live.find(function (n) { return n.public_key === key; });
    if (hit) return hit;
    var p2 = (r.prefix_2byte || '').toLowerCase();
    if (/^[0-9a-f]{4}$/.test(p2)) {
      var byPrefix = live.filter(function (n) { return n.public_key.indexOf(p2) === 0; });
      if (byPrefix.length === 1) return byPrefix[0];
    }
    var nm = norm(r.name);
    var byName = live.filter(function (n) { return norm(n.name) === nm; });
    return byName.length === 1 ? byName[0] : null;
  }

  // repeaters: directory rows (repeaters_public); nodes: analyzer /api/nodes rows.
  function build(repeaters, nodes) {
    var live = (nodes || []).filter(function (n) { return n.role === 'repeater' && n.public_key; })
      .map(function (n) { return Object.assign({}, n, { public_key: String(n.public_key).toLowerCase() }); });
    var used = {};
    var entries = [];
    (repeaters || []).forEach(function (r) {
      if (r.status === 'Retired') return;
      var n = match(r, live);
      if (!n || used[n.public_key]) return;          // not heard, or already counted
      used[n.public_key] = 1;
      entries.push({ id: r.id, name: r.name, area: r.area || '', key: n.public_key, listed: true,
        code: n.public_key.slice(0, 6).toUpperCase(), heard: n.last_seen || n.lastSeen || '' });
    });
    // Repeaters the mesh hears that aren't in the directory (usually no location set)
    // still put their prefix into paths, so they count too.
    live.forEach(function (n) {
      if (used[n.public_key]) return;
      entries.push({ id: '', name: n.name || n.public_key.slice(0, 8), area: '', key: n.public_key, listed: false,
        code: n.public_key.slice(0, 6).toUpperCase(), heard: n.last_seen || n.lastSeen || '' });
    });
    var by = function (len) {
      var map = {};
      entries.forEach(function (e) { (map[e.key.slice(0, len)] = map[e.key.slice(0, len)] || []).push(e); });
      return Object.keys(map).filter(function (k) { return map[k].length > 1; }).sort().map(function (k) {
        return { code: k.toUpperCase(), bytes: len / 2,
          members: map[k].sort(function (a, b) { return a.code.localeCompare(b.code) || a.name.localeCompare(b.name); }) };
      });
    };
    return { counted: entries.length, twoByte: by(4), oneByte: by(2) };
  }

  // One email per group, written to every owner in it.
  function draft(group) {
    var two = group.bytes === 2;
    var list = group.members.map(function (m) { return '• ' + m.name + ': ' + m.code + (m.area ? ' (' + m.area + ')' : ''); }).join('\n');
    return {
      subject: 'Your repeater shares the prefix ' + group.code + ' with ' + (group.members.length - 1) +
        (group.members.length === 2 ? ' other repeater' : ' other repeaters'),
      message:
        'Hi,\n\n' +
        'Thanks for running a repeater on Acadiana Mesh. These repeaters start their public key with the same ' +
        (two ? 'two bytes' : 'byte') + ', ' + group.code + ':\n\n' + list + '\n\n' +
        'Why it matters: MeshCore names each repeater in a message\'s path by the first ' + (two ? 'two bytes' : 'byte or two') +
        ' of its public key, its prefix. When repeaters share a prefix:\n' +
        '• A direct message or reply can be passed along by the wrong repeater, or by more than one, which wastes airtime and can stop it arriving.\n' +
        '• Path and trace results, the bots\' route maps and the analyzer can\'t tell these repeaters apart, so routes and coverage show up in the wrong place.\n' +
        (two ? '' : '• Many companions still record 1-byte paths, so a shared first byte is enough to cause this.\n') +
        '\nCould you work with the other owners on this list so that one of these repeaters moves to a different prefix? ' +
        'To change it, pick a free prefix on the Prefixes tab (https://acadianamesh.com/repeaters/#prefixes) and reserve it, ' +
        'then in the MeshCore app log into the repeater as admin and use Settings → Change Identity Key to choose it. ' +
        'Step-by-step: https://acadianamesh.com/wiki/change-prefix/. A new key makes it a new contact, so people will need to add it again.\n\n' +
        'Reply to this email if you\'d like help or want us to put you in touch with the other owners.'
    };
  }

  return { build: build, draft: draft };
})();
