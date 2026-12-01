/// <reference path="../pb_data/types.d.ts" />
// Public directory shows who manages each repeater: name and callsign of each
// verified manager account (never email, phone or Discord). Pending invites
// (unverified accounts) aren't listed.

const MANAGERS =
  "CAST(COALESCE((SELECT group_concat(u.name || (CASE WHEN u.callsign != '' THEN ' · ' || upper(u.callsign) ELSE '' END), ', ') " +
  "FROM json_each(repeaters.managers) j JOIN users u ON u.id = j.value " +
  "WHERE u.verified = 1 AND u.name != ''), '') AS TEXT) AS managers_list";

migrate((app) => {
  const pub = app.findCollectionByNameOrId("repeaters_public");
  if (pub.viewQuery.indexOf("managers_list") >= 0) return;
  const next = pub.viewQuery.replace(/,\s*updated\s+FROM\s+repeaters\s*$/i, ", " + MANAGERS + ", updated FROM repeaters");
  if (next === pub.viewQuery) throw new Error("repeaters_public view query has an unexpected shape; not changed");
  pub.viewQuery = next;
  app.save(pub);
}, (app) => {
  const pub = app.findCollectionByNameOrId("repeaters_public");
  pub.viewQuery = pub.viewQuery.replace(", " + MANAGERS, "");
  app.save(pub);
});
