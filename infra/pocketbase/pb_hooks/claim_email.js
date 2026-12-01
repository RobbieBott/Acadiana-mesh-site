// Approve or decline a claim from the notification email.
//
// Each admin's email carries their own signed link:
//   <kind>.<claimId>.<userId>.<expires>.<hs256>
// kind is "r" (repeater) or "o" (observer). The signature uses the admin's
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

function make(kind, claimId, user) {
  const body = [kind, claimId, user.id, Math.floor(Date.now() / 1000) + TTL].join(".");
  return body + "." + sign(body, user);
}

function link(kind, claimId, user, action) {
  return "https://acadianamesh.com/repeaters/manage/#claim-email=" + make(kind, claimId, user) + "&a=" + action;
}

function invalid() {
  return new BadRequestError("This link has expired or is no longer valid. Open the Claims tab on the manage page instead.");
}

function verify(app, token) {
  const parts = String(token || "").split(".");
  if (parts.length !== 5 || !KINDS[parts[0]] || !ID.test(parts[1]) || !ID.test(parts[2]) ||
      !/^\d{10}$/.test(parts[3]) || !/^[a-f0-9]{64}$/.test(parts[4])) throw invalid();
  if (Number(parts[3]) < Date.now() / 1000) throw invalid();
  let user;
  try { user = app.findRecordById("users", parts[2]); } catch (_) { throw invalid(); }
  if (!user.verified() || !$security.equal(sign(parts.slice(0, 4).join("."), user), parts[4])) throw invalid();
  const kind = KINDS[parts[0]];
  if (!require(__hooks + "/staff_access.js").has(user, kind.approve)) throw invalid();
  return { kind, key: parts[0], claimId: parts[1], user };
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
  return {
    kind: v.kind.label, status: claim.getString("status"), target,
    name: claim.getString("name"), email: claim.getString("email"), callsign: claim.getString("callsign"),
    note: claim.getString("note"), created: claim.getString("created"),
    reviewer: v.user.getString("name") || v.user.email(),
  };
}

function act(app, v, action) {
  if (action !== "approve" && action !== "decline") throw new BadRequestError("Choose Approve or Decline.");
  const before = summary(app, v);
  if (before.status !== "pending") return { ...before, done: false };
  const activity = require(__hooks + "/activity.js");
  const staff = require(__hooks + "/staff_access.js");
  if (action === "approve") {
    const blocked = staff.has(v.user, v.kind.edit) ? "" : v.user.email().toLowerCase();
    const result = require(__hooks + "/" + v.kind.module).approve(app, v.claimId, v.user.id, blocked);
    activity.log(app, { category: "changes", action: "Approved " + v.kind.label + " claim (from email)", ...activity.who(v.user),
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
  activity.log(app, { category: "changes", action: "Declined " + v.kind.label + " claim (from email)", ...activity.who(v.user),
    target: before.target, targetId: v.claimId, detail: before.name + " <" + before.email + ">" });
  return { ...before, done: true, status: "declined" };
}

// Approve / Decline buttons for the notification email
function buttons(kind, claimId, user) {
  const btn = (href, label, bg, fg) => '<a href="' + href + '" style="display:inline-block;background:' + bg + ';color:' + fg +
    ';border-radius:6px;padding:9px 16px;text-decoration:none;font-weight:bold;margin:0 8px 8px 0">' + label + '</a>';
  return '<p style="margin:18px 0 6px">' +
    btn(link(kind, claimId, user, "approve"), "Approve", "#f94d00", "#0d0d14") +
    btn(link(kind, claimId, user, "decline"), "Decline", "#2a2a36", "#e2e8f0") + '</p>' +
    '<p style="color:#a7b1c3;font-size:13px;margin:0 0 12px">Each button opens a page where you confirm with one more tap. ' +
    'No sign-in needed. The links are just for you and work for 7 days.</p>';
}

module.exports = { verify, summary, act, buttons };
