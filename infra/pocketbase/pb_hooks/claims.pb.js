/// <reference path="../pb_data/types.d.ts" />
// Repeater claims: new claims are always "pending" and admins get an email;
// admins approve with POST /api/directory/claims/{id}/approve.

onRecordCreate((e) => {
  e.record.set("status", "pending");
  e.record.set("email", e.record.getString("email").trim().toLowerCase());
  e.next();
}, "claims");

// Signed in? The claim is filed under the account's own name and email, so it
// can't be made in someone else's name and the person doesn't retype them.
onRecordCreateRequest((e) => {
  if (e.auth && e.auth.collection().name === "users") {
    e.record.set("name", e.auth.getString("name") || e.auth.email());
    e.record.set("email", e.auth.email().toLowerCase());
    if (e.auth.getString("callsign")) e.record.set("callsign", e.auth.getString("callsign").toUpperCase());
  }
  e.next();
}, "claims");

onRecordAfterCreateSuccess((e) => {
  try { require(`${__hooks}/claims.js`).notifyAdmins(e.app, e.record); } catch (err) { console.log("[claims] " + err); }
  e.next();
}, "claims");

routerAdd("POST", "/api/directory/claims/{id}/approve", (e) => {
  if (!require(__hooks + "/staff_access.js").has(e.auth, "approve_repeater_claims")) {
    return e.json(403, { message: "Repeater claim approval permission is required." });
  }
  try {
    const id = e.request.pathValue("id");
    const result = require(__hooks + "/claims.js").approve(e.app, id, e.auth.id,
      require(__hooks + "/staff_access.js").has(e.auth, "edit_repeaters") ? "" : e.auth.email().toLowerCase());
    const activity = require(__hooks + "/activity.js");
    activity.log(e.app, { category: "changes", action: "Approved repeater claim", ...activity.who(e.auth),
      target: result.repeater, targetId: id, detail: result.user + " assigned. " +
        (result.new_account ? "Account created. " : "") + (result.emailed ? "Approval or setup email accepted by mail transport." : "Approval email failed.") });
    return e.json(200, result);
  } catch (err) {
    return e.json(400, { message: String(err).replace(/^Error: /, "") });
  }
}, $apis.requireAuth("users"));
