---
layout: page
title: Channels — Acadiana Mesh Communication Groups
kicker: Channels
heading: Acadiana Mesh Channels
subtitle: Scan a QR code to add a channel to your companion. Regional channels and the bots use the us-la-lft region scope.
description: Browse Acadiana Mesh channels including #acadiana, #lafayette, #wx, #skywarn, and #bot. Learn how MeshCore hashtag channels, region scopes, and encrypted messaging work.
permalink: /channels/
---

<style>
.channels-wide {
  position: relative;
  width: 90vw;
  max-width: 1400px;
  left: 50%;
  transform: translateX(-50%);
}
@media (max-width: 900px) {
  .channels-wide {
    width: 100%;
    left: auto;
    transform: none;
  }
}
.channel-qr {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #2e2e2e;
  text-align: center;
}
.channel-qr img {
  background: #ffffff;
  padding: 6px;
  border-radius: 6px;
  width: 130px;
  height: 130px;
  display: block;
  margin: 0 auto 6px;
}
.channel-qr-label {
  font-size: 11px;
  color: #666666;
  letter-spacing: 0.3px;
}
.channel-commands {
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px solid #2e2e2e;
}
.channel-commands-label {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: #888888;
  margin-bottom: 8px;
}
.channel-note {
  font-size: 12px;
  color: #666666;
  margin-top: 8px;
  font-style: italic;
}
.wx-examples {
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px solid #2e2e2e;
}
.wx-examples-label {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: #888888;
  margin-bottom: 8px;
}
.wx-example {
  font-family: monospace;
  font-size: 12px;
  color: #cccccc;
  background: #111111;
  border-radius: 4px;
  padding: 5px 8px;
  margin-bottom: 5px;
}
.channel-card-full {
  grid-column: 1 / -1;
}
.three-col-commands {
  display: flex;
  gap: 24px;
  align-items: flex-start;
}
.three-col-commands table {
  flex: 1;
  width: 100%;
  font-size: 13px;
  border-collapse: collapse;
}
.three-col-commands td {
  padding: 6px 6px;
  vertical-align: top;
  border-bottom: 1px solid #2e2e2e;
}
.three-col-commands tr:last-child td {
  border-bottom: none;
}
.three-col-commands td:first-child {
  white-space: nowrap;
  color: #f94d00;
  font-family: monospace;
  font-size: 13px;
}
.three-col-commands td:last-child {
  color: #aaaaaa;
}
@media (max-width: 768px) {
  .three-col-commands {
    flex-direction: column;
    gap: 0;
  }
  .three-col-commands table {
    width: 100%;
  }
}
</style>

<div class="channels-wide">

<h2 style="margin-top:0;">Core Channels</h2>
<div class="channel-grid">
  <div class="channel-card">
    <div class="channel-name">Public</div>
    <p>General chat for all mesh users. Uses a well-known or built in shared key.</p>
    <div class="channel-region-label">Key Type</div>
    <span class="channel-region">Built In</span>
    <div class="channel-region-label">Region Scope</div>
    <span class="channel-region">No Region Scope</span>
    <div class="channel-qr">
      <img src="https://api.qrserver.com/v1/create-qr-code/?size=160x160&data=meshcore%3A%2F%2Fchannel%2Fadd%3Fname%3DPublic%26secret%3D8b3387e9c5cdea6ac9e5edbaa115cd72" alt="QR code for Public channel" />
      <div class="channel-qr-label">Scan to add channel</div>
    </div>
  </div>
  <div class="channel-card">
    <div class="channel-name">#test</div>
    <p>Connection testing. Send <code>test</code>, <code>snr</code>, <code>ping</code>, or <code>path</code>. Add <code>link</code> (<code>test link</code>, <code>ping link</code>) for a map of your message's route.</p>
    <div class="channel-region-label">Key Type</div>
    <span class="channel-region">Hashtag derived</span>
    <div class="channel-region-label">Region Scope</div>
    <span class="channel-region">us-la-lft</span>
    <div class="channel-qr">
      <img src="https://api.qrserver.com/v1/create-qr-code/?size=160x160&data=meshcore%3A%2F%2Fchannel%2Fadd%3Fname%3D%2523test%26secret%3D9cd8fcf22a47333b591d96a2b848b73f%26region_scope%3Dus-la-lft" alt="QR code for #test channel" />
      <div class="channel-qr-label">Scan to add channel</div>
    </div>
  </div>
  <div class="channel-card">
    <div class="channel-name">#acadiana</div>
    <p>Acadiana Region general chat for all mesh users across South Louisiana.</p>
    <div class="channel-region-label">Key Type</div>
    <span class="channel-region">Hashtag derived</span>
    <div class="channel-region-label">Region Scope</div>
    <span class="channel-region">us-la-lft</span>
    <div class="channel-qr">
      <img src="https://api.qrserver.com/v1/create-qr-code/?size=160x160&data=meshcore%3A%2F%2Fchannel%2Fadd%3Fname%3D%2523acadiana%26secret%3D119b05421c38402cc96a5c31533ecd75%26region_scope%3Dus-la-lft" alt="QR code for #acadiana channel" />
      <div class="channel-qr-label">Scan to add channel</div>
    </div>
  </div>
  <div class="channel-card">
    <div class="channel-name">#lafayette</div>
    <p>Lafayette area local chat for nodes in the greater Lafayette area.</p>
    <div class="channel-region-label">Key Type</div>
    <span class="channel-region">Hashtag derived</span>
    <div class="channel-region-label">Region Scope</div>
    <span class="channel-region">us-la-lft</span>
    <div class="channel-qr">
      <img src="https://api.qrserver.com/v1/create-qr-code/?size=160x160&data=meshcore%3A%2F%2Fchannel%2Fadd%3Fname%3D%2523lafayette%26secret%3D64b5b9f12eac952a069ecda90366dceb%26region_scope%3Dus-la-lft" alt="QR code for #lafayette channel" />
      <div class="channel-qr-label">Scan to add channel</div>
    </div>
  </div>
  <div class="channel-card">
    <div class="channel-name">#skywarn</div>
    <p>SKYWARN severe weather spotting coordination for trained NWS storm spotters in the Acadiana Region.</p>
    <div class="channel-region-label">Key Type</div>
    <span class="channel-region">Hashtag derived</span>
    <div class="channel-region-label">Region Scope</div>
    <span class="channel-region">us-la-lft</span>
    <div class="channel-qr">
      <img src="https://api.qrserver.com/v1/create-qr-code/?size=160x160&data=meshcore%3A%2F%2Fchannel%2Fadd%3Fname%3D%2523skywarn%26secret%3D46e8175d5a3b373985eb471a3ad479f8%26region_scope%3Dus-la-lft" alt="QR code for #skywarn channel" />
      <div class="channel-qr-label">Scan to add channel</div>
    </div>
  </div>
  <div class="channel-card channel-card-full">
    <div class="channel-name">#wx</div>
    <p>Severe weather updates and weather-related reports across the Acadiana Region. Use this channel to share alerts, storm reports, radar observations, and other weather information that may impact users on the network. Keeping weather discussions here helps ensure important alerts are easier for everyone to find.</p>
    <div class="channel-region-label">Key Type</div>
    <span class="channel-region">Hashtag derived</span>
    <div class="channel-region-label">Region Scope</div>
    <span class="channel-region">us-la-lft</span>
    <div class="wx-examples">
      <div class="wx-examples-label">Example Reports</div>
      <div class="wx-example">Storm report: Heavy rain + gusty winds, Youngsville, 4:30pm</div>
      <div class="wx-example">Road flooding on Ambassador at Johnston</div>
      <div class="wx-example">NWS Tornado Watch issued for Lafayette Parish</div>
      <div class="wx-example">Rotation on radar near Broussard, stay safe</div>
    </div>
    <div class="channel-commands">
      <div class="channel-commands-label">AcadianaWX Bot Commands</div>
      <div class="three-col-commands">
        <table>
          <tr><td>wx</td><td>Current conditions and forecast for the Rayne/Lafayette area</td></tr>
          <tr><td>wx 70578</td><td>Forecast for a specific zip code</td></tr>
          <tr><td>wx Lafayette</td><td>Forecast for a named city</td></tr>
          <tr><td>aqi</td><td>Air quality index for the local area</td></tr>
          <tr><td>sun</td><td>Sunrise and sunset times</td></tr>
        </table>
        <table>
          <tr><td>moon</td><td>Moon phase, rise and set times</td></tr>
          <tr><td>solar</td><td>Current solar conditions</td></tr>
          <tr><td>solarforecast</td><td>Solar energy forecast</td></tr>
          <tr><td>aurora</td><td>Aurora borealis activity level</td></tr>
        </table>
        <table>
          <tr><td>satpass 25544</td><td>Next ISS pass overhead. Use NORAD ID — ISS is 25544, SO-50 is 27607</td></tr>
          <tr><td>ping</td><td>Check if the bot is online</td></tr>
          <tr><td>help</td><td>List available commands</td></tr>
        </table>
      </div>
      <div class="channel-note">⏱ Rate limited — wait for a response before sending another command. Daily forecast posts automatically at 7:00 AM. As the mesh grows this bot will stop monitoring the channel and respond only to DMs.</div>
    </div>
    <div class="channel-qr">
      <img src="https://api.qrserver.com/v1/create-qr-code/?size=160x160&data=meshcore%3A%2F%2Fchannel%2Fadd%3Fname%3D%2523wx%26secret%3D472dd8595b8fd0ab542b3e86a379a620%26region_scope%3Dus-la-lft" alt="QR code for #wx channel" />
      <div class="channel-qr-label">Scan to add channel</div>
    </div>
  </div>
  <div class="channel-card channel-card-full">
    <div class="channel-name">#bot</div>
    <p>Interact with AcadianaBot — fun commands, jokes, sports scores, and network info. Messages are rate limited — wait for a response before sending another command.</p>
    <div class="channel-region-label">Key Type</div>
    <span class="channel-region">Hashtag derived</span>
    <div class="channel-region-label">Region Scope</div>
    <span class="channel-region">us-la-lft</span>
    <div class="channel-commands">
      <div class="channel-commands-label">AcadianaBot Commands</div>
      <div class="three-col-commands">
        <table>
          <tr><td>ping</td><td>Check if the bot is online — replies Pong!</td></tr>
          <tr><td>ping link</td><td>🏓 Pong plus a link to a map of the route your message took</td></tr>
          <tr><td>test</td><td>Signal report — hops, SNR, and RSSI for your message. SNR higher is better; RSSI closer to 0 is stronger.</td></tr>
          <tr><td>test link</td><td>Signal report plus a link to a map of the route your message took</td></tr>
          <tr><td>snr</td><td>Same signal report as <code>test</code> (<code>snr link</code> adds the route map)</td></tr>
          <tr><td>help</td><td>List available commands</td></tr>
          <tr><td>channels</td><td>List active network channels</td></tr>
           <tr><td>hfcond</td><td>HF radio propagation conditions — solar flux, A-index, and K-index for amateur radio operators planning HF communications</td></tr>
        </table>
        <table>
          <tr><td>cmd</td><td>Show detailed command reference</td></tr>
          <tr><td>joke</td><td>Get a random joke</td></tr>
          <tr><td>dadjoke</td><td>Get a dad joke</td></tr>
          <tr><td>momjoke</td><td>Get a mom joke</td></tr>
          <tr><td>funfact</td><td>Get a fun fact</td></tr>
        </table>
        <table>
          <tr><td>sports inter miami</td><td>MLS scores — works for all MLS teams. Try <code>sports dynamo</code>, <code>sports crew</code>, <code>sports timbers</code>, etc.</td></tr>
          <tr><td>sports liverpool</td><td>Premier League scores — try <code>sports arsenal</code>, <code>sports chelsea</code>, <code>sports man city</code>, <code>sports man united</code></td></tr>
          <tr><td>prefix XX</td><td>Look up the repeater with that 2-character path prefix — e.g. <code>prefix b1</code></td></tr>
        </table>
      </div>
      <div class="channel-note">⏱ Rate limited — wait a couple of seconds after receiving a response before sending another command. As the mesh grows this bot will stop monitoring the channel and respond only to DMs.</div>
    </div>
    <div class="channel-qr">
      <img src="https://api.qrserver.com/v1/create-qr-code/?size=160x160&data=meshcore%3A%2F%2Fchannel%2Fadd%3Fname%3D%2523bot%26secret%3Deb50a1bcb3e4e5d7bf69a57c9dada211%26region_scope%3Dus-la-lft" alt="QR code for #bot channel" />
      <div class="channel-qr-label">Scan to add channel</div>
    </div>
  </div>
</div>

</div>

## How Channels Work

### Public Channel
The Public channel uses a well-known key shared across all MeshCore networks worldwide. Anyone running MeshCore can read and send messages on the Public channel.

### Hashtag Channels
Channels starting with `#` use a key automatically derived from the channel name. Anyone who knows the channel name can join — no manual key exchange needed.

### Private Channels
Private channels use a custom key that you set manually. Only people you share the key with can join. Use these for group communications where privacy matters.

### Direct Messages
Direct messages are encrypted end-to-end between two nodes. Only the intended recipient can read them.

### Channel Regions & Scopes

Regions control which repeaters will forward a channel's messages. When you send a message on a scoped channel, repeaters check if they have that region configured — if not, the message stops there.

**Why this matters:** Without region scoping, every message floods the entire mesh network. With regions, messages stay in their intended geographic area.

**How to read the scope:** `us-la-lft` breaks down as:
- `us` — United States (broadest scope)
- `us-southeast` — Southeast US
- `us-gc` — Gulf Coast
- `us-la` — Louisiana (state scope)
- `us-la-lft` — Lafayette (local scope)

**Choosing the right scope:**
- Use a **wider scope** (`us-la`) to reach more people across Louisiana
- Use a **narrower scope** (`us-la-lft`) to keep traffic local to Lafayette
- Channels with **no scope** flood the entire mesh — use sparingly

**Discovering local regions:** In the MeshCore app tap **Discover → Discover Regions** to see what region scopes are active on nearby repeaters.

## Adding a Channel

1. Open the MeshCore app
2. Tap ⋮ → **Add Channel** → **Join a Hashtag Channel**
3. Enter the channel name (e.g. `acadiana`)
4. Press **Join Channel**

Or scan the QR code on any channel card above — the app will add it automatically.

## Privacy

All channel messages are encrypted using AES-256-CTR. With secured keys and trustworthy recipients, your data is cryptographically protected.

| Channel Type | Privacy Level |
|---|---|
| Public | 🔓 Public — key is shared worldwide |
| Hashtag channels | 🔓 Semi-public — key derived from name |
| Private channels | 🔒 Private — custom secret key |
| Direct messages | 🔒 Private — unique per conversation |