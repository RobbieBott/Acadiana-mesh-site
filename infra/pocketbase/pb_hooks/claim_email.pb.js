/// <reference path="../pb_data/types.d.ts" />
// Approve / decline claims from the notification email (see claim_email.js).
// GET shows the claim; POST {action: "approve"|"decline"} does it.

routerAdd("GET", "/api/directory/claim-email/{token}", (e) => {
  const m = require(__hooks + "/claim_email.js");
  e.response.header().set("Cache-Control", "no-store");
  return e.json(200, m.summary(e.app, m.verify(e.app, e.request.pathValue("token"))));
});

routerAdd("POST", "/api/directory/claim-email/{token}", (e) => {
  const m = require(__hooks + "/claim_email.js");
  e.response.header().set("Cache-Control", "no-store");
  const v = m.verify(e.app, e.request.pathValue("token"));
  try {
    return e.json(200, m.act(e.app, v, (e.requestInfo().body || {}).action));
  } catch (err) {
    if (err instanceof BadRequestError) throw err;
    console.log("[claim email] " + err);
    throw new BadRequestError(String(err).replace(/^Error: /, "") || "That didn't go through.");
  }
});
