/* Flashing guides: show only the steps for the chosen task and chip.
   Elements carry data-task="new usb ota" / data-chip="esp32 nrf52" (space-separated).
   Without JavaScript every step stays visible. Choice is kept in the URL (?task=&chip=). */
(function () {
  var picker = document.querySelector('[data-flash-picker]');
  if (!picker) return;
  document.documentElement.classList.add('fp-on');
  var root = picker.closest('.guide') || document;
  var params = new URLSearchParams(location.search);
  var state = { task: params.get('task'), chip: params.get('chip') };
  var tasks = [].map.call(picker.querySelectorAll('[data-pick-task]'), function (b) { return b.getAttribute('data-pick-task'); });
  var chips = [].map.call(picker.querySelectorAll('[data-pick-chip]'), function (b) { return b.getAttribute('data-pick-chip'); });
  if (tasks.indexOf(state.task) < 0) state.task = null;
  if (chips.indexOf(state.chip) < 0) state.chip = null;
  var hint = picker.querySelector('[data-fp-hint]');

  function has(el, attr, v) {
    var list = el.getAttribute(attr);
    return list == null || (v != null && list.split(/\s+/).indexOf(v) >= 0);
  }

  function apply() {
    picker.querySelectorAll('[data-pick-task]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-pick-task') === state.task)); });
    picker.querySelectorAll('[data-pick-chip]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-pick-chip') === state.chip)); });
    root.querySelectorAll('[data-task], [data-chip]').forEach(function (el) {
      if (picker.contains(el)) return;
      var show = has(el, 'data-task', state.task) && has(el, 'data-chip', state.chip);
      if (!state.task && el.hasAttribute('data-default')) show = true; // shown until a task is picked
      el.hidden = !show;
    });
    var n = 0;
    root.querySelectorAll('.guide-step').forEach(function (step) {
      var num = step.querySelector('.guide-num');
      if (num && !step.hidden && !step.closest('[hidden]')) num.textContent = ++n;
    });
    if (hint) {
      hint.textContent = !state.task && !state.chip ? 'Pick both and the steps below change to match.'
        : !state.task ? 'Now pick what you are doing.'
        : !state.chip ? 'Now pick the chip to see the flashing steps.'
        : n + (n === 1 ? ' step' : ' steps') + ' below for this choice.';
    }
    var q = new URLSearchParams(location.search);
    state.task ? q.set('task', state.task) : q.delete('task');
    state.chip ? q.set('chip', state.chip) : q.delete('chip');
    var qs = q.toString();
    history.replaceState(null, '', location.pathname + (qs ? '?' + qs : '') + location.hash);
  }

  picker.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (!b) return;
    if (b.hasAttribute('data-pick-task')) state.task = b.getAttribute('data-pick-task');
    if (b.hasAttribute('data-pick-chip')) state.chip = b.getAttribute('data-pick-chip');
    apply();
  });
  apply();
})();
