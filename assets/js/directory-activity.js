/* Directory activity with Site Owner-only controls. */
window.createDirectoryActivity = function (pb, $, canView, isOwner) {
  var page = 1, version = 0, pending = false;
  var form = $('rm-activity-filter');
  var table = $('rm-activity-body');
  var mode = $('rm-activity-mode');
  var toggle = $('rm-activity-toggle');
  var clear = $('rm-activity-clear');
  var status = $('rm-activity-status');
  var previous = $('rm-activity-prev'), next = $('rm-activity-next');
  var enabled;

  function describe(error) {
    return error && error.response && error.response.message || 'Could not complete that request. Please try again.';
  }

  function renderMode() {
    var known = typeof enabled === 'boolean';
    $('rm-activity-controls').hidden = clear.hidden = !isOwner();
    clear.disabled = pending;
    mode.textContent = known ? (enabled ? 'Status emails are on' : 'Status emails are in log-only mode') : '';
    mode.className = 'rd-pill ' + (enabled ? 'ok' : 'warn');
    mode.hidden = !known;
    toggle.disabled = pending || !known;
    toggle.textContent = enabled ? 'Switch to log only' : 'Enable status emails';
    $('rm-activity-preview').disabled = pending;
  }

  function row(event) {
    var tr = document.createElement('tr');
    var time = Date.parse(String(event.created).replace(' ', 'T'));
    var values = [Number.isFinite(time) ? new Date(time).toLocaleString() : '—',
      event.actor, event.action, event.target || event.targetId || '—', event.detail || '—'];
    values.forEach(function (value, index) {
      var td = document.createElement('td');
      td.textContent = value;
      if (index === 1 && event.actorId) td.title = event.actorId;
      if (index === 3 && event.targetId) td.title = event.targetId;
      tr.appendChild(td);
    });
    return tr;
  }

  function load(message) {
    if (!canView()) return Promise.resolve();
    var request = ++version;
    var query = new URLSearchParams({ page: String(page), category: form.elements.category.value, q: form.elements.q.value.trim() });
    previous.disabled = next.disabled = true;
    status.textContent = 'Loading activity…';
    $('rm-activity-table').setAttribute('aria-busy', 'true');
    return pb.send('/api/directory/activity?' + query.toString(), { requestKey: null }).then(function (result) {
      if (request !== version || !canView()) return;
      enabled = result.enabled;
      table.replaceChildren.apply(table, result.events.map(row));
      previous.disabled = page === 1;
      next.disabled = !result.more;
      $('rm-activity-page').textContent = 'Page ' + page;
      status.textContent = message || (result.events.length ? '' : 'No activity matches these filters.');
    }).catch(function (error) {
      if (request === version && canView()) status.textContent = describe(error);
    }).finally(function () {
      if (request !== version || !canView()) return;
      $('rm-activity-table').removeAttribute('aria-busy');
      renderMode();
    });
  }

  function change(path, options, category, message) {
    if (!isOwner() || pending) return;
    pending = true;
    renderMode();
    status.textContent = 'Working…';
    return pb.send('/api/directory/activity' + path, options).then(function (result) {
      if (!isOwner()) return;
      form.elements.category.value = category;
      form.elements.q.value = '';
      page = 1;
      return load(message(result));
    }).catch(function (error) {
      if (isOwner()) status.textContent = describe(error);
    }).finally(function () {
      pending = false;
      renderMode();
    });
  }

  form.addEventListener('submit', function (event) { event.preventDefault(); page = 1; load(); });
  form.elements.category.addEventListener('change', function () { page = 1; load(); });
  previous.addEventListener('click', function () { if (page > 1) { page--; load(); } });
  next.addEventListener('click', function () { page++; load(); });
  // ── status email preview dialog ──
  var dialog = $('rm-status-dialog'), previewItems = [];
  function text(tag, value, cls) { var el = document.createElement(tag); el.textContent = value; if (cls) el.className = cls; return el; }
  function showMail(index) {
    var item = previewItems[index];
    Array.prototype.forEach.call($('rm-status-body').children, function (tr, i) { tr.classList.toggle('rm-selected', i === index); });
    if (!item) return;
    $('rm-status-mail-title').hidden = false;
    $('rm-status-mail-title').textContent = 'Email for ' + item.name + ': “' + item.subject + '”';
    $('rm-status-frame').hidden = false;
    $('rm-status-frame').srcdoc = item.html;
  }
  function showPreview(result) {
    previewItems = (result.items || []).slice().sort(function (a, b) { return a.already - b.already || a.last.localeCompare(b.last); });
    var send = previewItems.filter(function (i) { return !i.already; }).length;
    $('rm-status-sub').textContent = previewItems.length
      ? previewItems.length + (previewItems.length === 1 ? ' device has' : ' devices have') + ' not been heard for 24 hours. ' +
        (send === previewItems.length ? 'Each would get an email.'
          : (send ? send + ' would get an email. ' : 'None would be emailed right now. ') +
            '“Already flagged” means this outage was already recorded, so its owners won’t get another email until the device is heard again and goes quiet for another 24 hours.')
      : 'No devices with a manager or owner email are overdue right now, so nobody would be emailed.';
    var body = $('rm-status-body');
    body.replaceChildren();
    previewItems.forEach(function (item, index) {
      var tr = document.createElement('tr');
      tr.tabIndex = 0;
      tr.className = 'rm-status-row';
      var device = document.createElement('td');
      device.appendChild(text('strong', item.name));
      device.appendChild(text('div', item.type === 'observer' ? 'Observer' : 'Repeater', 'rm-sub'));
      var last = new Date(item.last), hours = Math.round((Date.now() - last) / 36e5);
      var when = document.createElement('td');
      when.appendChild(text('div', last.toLocaleString()));
      when.appendChild(text('div', hours >= 48 ? Math.round(hours / 24) + ' days ago' : hours + ' hours ago', 'rm-sub'));
      var who = document.createElement('td');
      item.recipients.forEach(function (p) {
        var line = text('div', p.name + (p.callsign ? ' · ' + p.callsign.toUpperCase() : ''));
        line.appendChild(text('div', p.email + (p.listed ? ' · listed contact' : ''), 'rm-sub'));
        if (p.listed) line.title = 'Contact email on the repeater listing (not a directory account)';
        who.appendChild(line);
      });
      var state = document.createElement('td');
      state.appendChild(text('span', item.already ? 'Already flagged' : 'Would email', 'rd-pill ' + (item.already ? 'off' : 'warn')));
      [device, when, who, state].forEach(function (td) { tr.appendChild(td); });
      tr.addEventListener('click', function () { showMail(index); });
      tr.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); showMail(index); } });
      body.appendChild(tr);
    });
    $('rm-status-mail-title').hidden = $('rm-status-frame').hidden = true;
    if (previewItems.length) showMail(0);
    if (dialog.showModal && !dialog.open) dialog.showModal();
  }
  $('rm-status-close').addEventListener('click', function () { dialog.close(); });
  dialog.addEventListener('click', function (e) { if (e.target === dialog) dialog.close(); });
  $('rm-activity-preview').addEventListener('click', function () {
    change('/preview-status', { method: 'POST' }, 'status', function (result) {
      showPreview(result);
      return 'Preview complete. ' + result.count + (result.count === 1 ? ' listing is overdue.' : ' listings are overdue.');
    });
  });
  toggle.addEventListener('click', function () {
    if (typeof enabled !== 'boolean') return;
    change('/status-emails', { method: 'PATCH', body: { enabled: !enabled, previous: enabled } }, 'status', function (result) {
      enabled = result.enabled;
      return enabled ? 'Status emails are enabled for future outages.' : 'Status emails are in log-only mode.';
    });
  });
  clear.addEventListener('click', function () {
    if (!isOwner() || pending || !window.confirm('Permanently clear all activity history, including entries outside the current filters? The log will record who cleared it.')) return;
    change('', { method: 'DELETE' }, '', function () { return 'Activity log cleared.'; });
  });

  return {
    open: function () { renderMode(); load(); },
    reset: function () {
      version++;
      page = 1;
      enabled = undefined;
      pending = false;
      table.replaceChildren();
      $('rm-activity-table').removeAttribute('aria-busy');
      status.textContent = '';
      renderMode();
    }
  };
};
