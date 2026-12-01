// Approve or decline a claim from the notification email.
//
// Each recipient's email carries their own signed link:
//   <kind>.<claimId>.<userId>.<expires>.<role>.<hs256>
// kind is "r" (repeater) or "o" (observer); role is "a" (admin, checked
// against approval permission) or "m" (a current manager of that listing,
// checked against its managers). Older 5-part links are admin links. The signature uses the admin's
// tokenKey, so changing their password (or tokenKey) voids every link they
// were sent. Opening the link (GET) only shows the claim — email scanners
// open links automatically — and the change happens on an explicit POST.
// Permission and the claim's pending status are checked again at that point.

const TTL = 7 * 24 * 3600;
const ID = /^[a-z0-9]{15}$/;
const KINDS = {
  r: { collection: "claims", approve: "approve_repeater_claims", edit: "edit_repeaters", module: "claims.js", label: "repeater" },
  o: { collection: "observer_claims", approve: "approve_observer_claims", edit: "edit_observers", module: "observer_claims.js", label: "observer" },
};

function sign(body, user) {
  return $security.hs256(body, user.tokenKey() + ":claim-email");
}

function make(kind, claimId, user, role) {
  const body = [kind, claimId, user.id, Math.floor(Date.now() / 1000) + TTL, role || "a"].join(".");
  return body + "." + sign(body, user);
}

function link(kind, claimId, user, action, role) {
  return "https://acadianamesh.com/repeaters/manage/#claim-email=" + make(kind, claimId, user, role) + "&a=" + action;
}

// the listing a claim is about, or null (an observer may not be registered yet)
function targetRecord(app, key, claim) {
  try {
    if (key === "r") return app.findRecordById("repeaters", claim.getString("repeater"));
    return app.findRecordsByFilter("managed_observers", "observer_id = {:id}", "", 1, 0, { id: claim.getString("observer_id") })[0] || null;
  } catch (_) { return null; }
}

// verified accounts that currently manage the listing
function managersOf(app, record) {
  if (!record) return [];
  return record.getStringSlice("managers").map((id) => {
    try { const u = app.findRecordById("users", id); return u.verified() && u.email() ? u : null; } catch (_) { return null; }
  }).filter(Boolean);
}

function invalid() {
  return new BadRequestError("This link has expired or is no longer valid. Open the Claims tab on the manage page instead.");
}

function verify(app, token) {
  const parts = String(token || "").split(".");
  if (parts.length === 5) parts.splice(4, 0, "");   // older admin link
  if (parts.length !== 6 || !KINDS[parts[0]] || !ID.test(parts[1]) || !ID.test(parts[2]) ||
      !/^\d{10}$/.test(parts[3]) || !/^(a|m|)$/.test(parts[4]) || !/^[a-f0-9]{64}$/.test(parts[5])) throw invalid();
  if (Number(parts[3]) < Date.now() / 1000) throw invalid();
  let user;
  try { user = app.findRecordById("users", parts[2]); } catch (_) { throw invalid(); }
  const signed = parts[4] ? parts.slice(0, 5).join(".") : parts.slice(0, 4).join(".");
  if (!user.verified() || !$security.equal(sign(signed, user), parts[5])) throw invalid();
  const kind = KINDS[parts[0]];
  const owner = parts[4] === "m";
  let claim;
  try { claim = app.findRecordById(kind.collection, parts[1]); } catch (_) { throw invalid(); }
  if (owner) {
    // still a manager of the listing this claim is about?
    if (!managersOf(app, targetRecord(app, parts[0], claim)).some((u) => u.id === user.id)) throw invalid();
  } else if (!require(__hooks + "/staff_access.js").has(user, kind.approve)) {
    throw invalid();
  }
  return { kind, key: parts[0], claimId: parts[1], user, owner };
}

function summary(app, v) {
  let claim;
  try { claim = app.findRecordById(v.kind.collection, v.claimId); } catch (_) { throw invalid(); }
  let target = "";
  if (v.key === "r") {
    try { target = app.findRecordById("repeaters", claim.getString("repeater")).getString("name"); } catch (_) {}
  } else {
    target = claim.getString("observer_name") || claim.getString("observer_id");
  }
  const managers = managersOf(app, targetRecord(app, v.key, claim)).map((u) => u.getString("name") || "Directory user");
  return {
    kind: v.kind.label, status: claim.getString("status"), target,
    name: claim.getString("name"), callsign: claim.getString("callsign"),
    // the claimant's email is for admins; owners see name, callsign and note
    email: v.owner ? "" : claim.getString("email"),
    note: claim.getString("note"), created: claim.getString("created"),
    reviewer: v.user.getString("name") || v.user.email(),
    as_owner: v.owner, managers,
  };
}

function act(app, v, action) {
  if (action !== "approve" && action !== "decline") throw new BadRequestError("Choose Approve or Decline.");
  const before = summary(app, v);
  if (before.status !== "pending") return { ...before, done: false };
  const activity = require(__hooks + "/activity.js");
  const staff = require(__hooks + "/staff_access.js");
  if (action === "approve") {
    const blocked = !v.owner && staff.has(v.user, v.kind.edit) ? "" : v.user.email().toLowerCase();
    const result = require(__hooks + "/" + v.kind.module).approve(app, v.claimId, v.user.id, blocked);
    activity.log(app, { category: "changes", action: "Approved " + v.kind.label + " claim (from " + (v.owner ? "owner " : "") + "email)", ...activity.who(v.user),
      target: before.target, targetId: v.claimId, detail: result.user + " assigned. " +
        (result.new_account ? "Account created. " : "") + (result.emailed ? "Approval or setup email accepted by mail transport." : "Approval email failed.") });
    return { ...before, done: true, status: "approved", emailed: result.emailed, new_account: result.new_account };
  }
  app.runInTransaction((tx) => {
    const claim = tx.findRecordById(v.kind.collection, v.claimId);
    if (claim.getString("status") !== "pending") throw new BadRequestError("This claim was already handled.");
    claim.set("status", "declined");
    claim.set("handled_by", v.user.id);
    tx.save(claim);
  });
  activity.log(app, { category: "changes", action: "Declined " + v.kind.label + " claim (from " + (v.owner ? "owner " : "") + "email)", ...activity.who(v.user),
    target: before.target, targetId: v.claimId, detail: before.name + (v.owner ? "" : " <" + before.email + ">") });
  return { ...before, done: true, status: "declined" };
}

// Approve / Decline buttons for the notification email
function buttons(kind, claimId, user, role) {
  const btn = (href, label, bg, fg) => '<a href="' + href + '" style="display:inline-block;background:' + bg + ';color:' + fg +
    ';border-radius:6px;padding:9px 16px;text-decoration:none;font-weight:bold;margin:0 8px 8px 0">' + label + '</a>';
  return '<p style="margin:18px 0 6px">' +
    btn(link(kind, claimId, user, "approve", role), "Approve", "#f94d00", "#0d0d14") +
    btn(link(kind, claimId, user, "decline", role), "Decline", "#2a2a36", "#e2e8f0") + '</p>' +
    '<p style="color:#a7b1c3;font-size:13px;margin:0 0 12px">Each button opens a page where you confirm with one more tap. ' +
    'No sign-in needed. The links are just for you and work for 7 days.</p>';
}

function esc(t) {
  return String(t == null ? "" : t).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

// For the admin email: who already manages it (empty if nobody)
function managedLine(app, key, claim) {
  const names = managersOf(app, targetRecord(app, key, claim)).map((u) => esc(u.getString("name") || "a directory user"));
  return names.length ? "<p><strong>Already managed by " + names.join(", ") + ".</strong> Approving adds a co-manager; " +
    (names.length === 1 ? "they keep" : "they all keep") + " their access. " + (names.length === 1 ? "They were" : "They were each") +
    " emailed too and can approve or decline it.</p>" : "";
}

// Email the people who already manage the listing so they can approve or
// decline a request to help. The claimant's email address isn't included.
function notifyOwners(app, key, claim, skipIds) {
  const kind = KINDS[key];
  const record = targetRecord(app, key, claim);
  const name = key === "r" ? (record ? record.getString("name") : "") : (record && record.getString("display_name")) || claim.getString("observer_name");
  const meta = app.settings().meta;
  for (const owner of managersOf(app, record)) {
    if ((skipIds || []).includes(owner.id) || owner.email().toLowerCase() === claim.getString("email").toLowerCase()) continue;
    try {
      app.newMailClient().send(new MailerMessage({
        from: { address: meta.senderAddress, name: meta.senderName },
        to: [{ address: owner.email(), name: owner.getString("name") }],
        subject: "Someone asked to help manage " + name,
        html: "<p>Hello " + esc(owner.getString("name")) + ",</p>" +
          "<p><strong>" + esc(claim.getString("name")) + "</strong>" +
          (claim.getString("callsign") ? " (" + esc(claim.getString("callsign").toUpperCase()) + ")" : "") +
          " asked to help manage your " + kind.label + " <strong>" + esc(name) + "</strong> in the Acadiana Mesh directory.</p>" +
          (claim.getString("note") ? "<p>Their note: “" + esc(claim.getString("note")) + "”</p>" : "") +
          "<p>Approving makes them a co-manager: they can edit the listing too. You keep your access, and they can’t remove you. " +
          "Not sure who this is? Decline it, or leave it for an Acadiana Mesh admin to review.</p>" +
          buttons(key, claim.id, owner, "m"),
        headers: require(__hooks + "/mail_style.js").headers(null, "Request to help manage", "", name, claim.id, "Claim notification"),
      }));
    } catch (err) { console.log("[claim email] owner notice failed: " + err); }
  }
}

module.exports = { verify, summary, act, buttons, managedLine, notifyOwners };
