const mail = require(__hooks + "/owner_mail.js");
const activity = require(__hooks + "/activity.js");
const STATE = "owner_offline_state";
const HOUR = 60 * 60 * 1000;

function timestamp(value, now) {
  const time = Date.parse(value);
  return Number.isFinite(time) && time <= now + 5 * 60 * 1000 ? time : 0;
}

function readFeed(base, path, key) {
  const response = $http.send({ url: base + path, method: "GET", timeout: 15 });
  const data = response.json && response.json[key];
  if (response.statusCode !== 200 || !Array.isArray(data) || !data.length) throw new Error(key + " feed unavailable");
  return data;
}

function snapshot(base, now) {
  const observers = readFeed(base, "/api/observers", "observers");
  const repeaters = readFeed(base, "/api/nodes?limit=5000", "nodes");
  const observerTimes = new Map();
  const repeaterTimes = new Map();
  let regionalObserverTime = 0;
  let latestRepeaterTime = 0;
  for (const row of observers) {
    if (!row || !row.id) continue;
    const time = timestamp(row.last_seen, now);
    observerTimes.set(String(row.id), Math.max(time, (observerTimes.get(String(row.id)) || 0) || 0));
    if (String(row.iata || "").trim().toUpperCase() === "LFT") regionalObserverTime = Math.max(regionalObserverTime, time);
  }
  for (const row of repeaters) {
    if (!row || row.role !== "repeater" || !row.public_key) continue;
    const time = Math.max(timestamp(row.last_heard, now), timestamp(row.last_seen, now));
    const id = String(row.public_key).toLowerCase();
    repeaterTimes.set(id, Math.max(time, repeaterTimes.get(id) || 0));
    latestRepeaterTime = Math.max(latestRepeaterTime, time);
  }
  if (now - regionalObserverTime >= 2 * HOUR || now - latestRepeaterTime >= 2 * HOUR) {
    throw new Error("recent Lafayette observer status and repeater activity are required");
  }
  return { observer: observerTimes, repeater: repeaterTimes };
}

// The email an owner gets when their device has been quiet for 24 hours
function offlineNotice(device, last) {
  const label = device.type === "repeater" ? "Repeater" : "Observer";
  return {
    subject: label + " not heard for 24 hours: " + device.name.replace(/[\u0000-\u001f\u007f]/g, " ").slice(0, 108),
    message: device.name + " has not reported " + (device.type === "observer" ? "its status" : "activity") +
      " to the Acadiana Mesh analyzer for at least 24 hours.\n\nLast report: " +
      new Date(last).toISOString().replace("T", " ").slice(0, 16) + " UTC.\n\nPlease check the device when you can.\n\n" +
      "You're getting this because you're listed as this device's owner or a manager in the Acadiana Mesh directory. " +
      "To stop these alerts, email info@acadianamesh.com.",
    template: "offline"
  };
}

// Verified managers plus the repeater's listed owner email, one entry per address
function recipients(device, owners) {
  const seen = new Set();
  const people = [];
  for (const person of device.managers.map((id) => owners.get(id)).concat(device.owner ? [device.owner] : [])) {
    if (!person || !person.email || seen.has(person.email)) continue;
    seen.add(person.email);
    people.push(person);
  }
  return people;
}

function check(app, options = {}) {
  const now = Date.now();
  const preview = !!options.preview;
  const actor = options.auth ? activity.who(options.auth) : { actor: "Offline monitor" };
  const base = ($os.getenv("ANALYZER_URL") || "https://analyzer.acadianamesh.com").replace(/\/$/, "");
  let times;
  try { times = snapshot(base, now); }
  catch (error) {
    activity.log(app, { category: "status", action: preview ? "Status preview skipped" : "Status scan skipped",
      ...actor, detail: "Recent Lafayette observer and repeater telemetry is required." });
    throw error;
  }
  const collection = app.findCollectionByNameOrId(STATE);
  const list = mail.devices(app, { listed: true });
  const owners = mail.verifiedOwners(app, list);
  const events = [];
  let sending = false;
  app.runInTransaction((tx) => {
    sending = !preview && activity.sending(tx);
    for (const device of list) {
      const record = device.record;
      const identity = device.type === "repeater" ? record.getString("public_key").toLowerCase() : record.getString("observer_id");
      if (!identity) continue;
      const observed = times[device.type].get(identity) || 0;
      const current = mail.one(tx, STATE, "device = {:device}", { device: device.id });
      const same = current && current.getString("identity") === identity;
      const previous = same ? timestamp(current.getString("last_seen"), now) : 0;
      const last = Math.max(observed, previous);
      if (!last) continue;
      const row = current || new Record(collection);
      let notified = !!(same && current.getBool("notified"));
      if (observed > previous && now - observed < 24 * HOUR) notified = false;
      const paused = Date.parse(record.getString("offline_pause_until")) > now;
      const inactive = device.type === "repeater" &&
        ["Maintenance", "Retired", "Built Waiting For Install"].includes(record.getString("status"));
      const people = recipients(device, owners);
      const emails = people.map((person) => person.email);
      const overdue = now - last >= 24 * HOUR && !paused && !inactive && emails.length;
      if (preview && overdue) {
        events.push({ device, last, count: emails.length, alreadyRecorded: notified, recipients: people });
        continue;
      }
      if (preview) continue;
      if (overdue && !notified) {
        if (sending) {
          const notice = offlineNotice(device, last);
          mail.addBatch(tx, device.id + ":" + last, "offline", notice, {
            scope: device.type, emails, targets: [{ id: device.id, name: device.name }]
          });
        }
        events.push({ device, last, count: emails.length });
        notified = true;
      }
      if (!same || last !== previous || notified !== current.getBool("notified")) {
        row.set("device", device.id);
        row.set("identity", identity);
        row.set("last_seen", new Date(last).toISOString());
        row.set("notified", notified);
        tx.save(row);
      }
    }
  });
  for (const { device, last, count, alreadyRecorded } of events) {
    if (!preview) console.log("[owner alerts] " + (sending ? "queued " : "dry run: would alert for ") + device.id);
    activity.log(app, { category: "status", ...actor, target: device.name, targetId: device.id,
      action: alreadyRecorded ? "Preview: outage already recorded" : sending ? "Queued offline alert" : "Would send offline alert",
      detail: (device.type === "observer" ? "Observer" : "Repeater") + " · Last report " + new Date(last).toISOString() +
        " · " + count + (count === 1 ? " eligible recipient" : " eligible recipients") });
  }
  if (preview && Array.isArray(options.items)) {
    for (const { device, last, alreadyRecorded, recipients } of events) {
      const notice = offlineNotice(device, last);
      options.items.push({
        id: device.id, type: device.type, name: device.name, last: new Date(last).toISOString(),
        already: !!alreadyRecorded, recipients: recipients || [],
        subject: notice.subject, html: mail.render(notice).html,
      });
    }
  }
  activity.log(app, { category: "status", action: preview ? "Ran status preview" : "Ran status scan", ...actor,
    detail: list.length + " listings checked · " + events.length + (preview ? " overdue with eligible recipients" :
      sending ? " alerts queued" : " potential alerts in log-only mode") });
  return events.length;
}

module.exports = { check };
