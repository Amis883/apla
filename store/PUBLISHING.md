# Publishing apla on phones

Checked 18 Nov 2026. Store rules and fees change, so check the official pages again before you pay or submit.

## Option 1: Install from the browser (PWA). Cost: $0, no review
Already built into the app (`public/manifest.webmanifest`, `public/sw.js`, icons).
- **Android (Chrome):** open the site, tap ⋮, then **Install app**.
- **iPhone (Safari):** open the site, tap Share, then **Add to Home Screen**.

Apla opens full-screen with its own icon. This needs HTTPS, which Vercel provides.

## Option 2: Google Play. Cost: $25 one-time
How it works: the PWA is packaged as a **Trusted Web Activity (TWA)** with Google's **Bubblewrap** tool. You don't need to write a separate Android app.

What only you can do:
1. Create a Google Play developer account, pay the $25 fee and complete identity verification.
2. New personal accounts must run a **closed test with at least 12 testers who stay opted in for 14 days in a row** before they can apply for production.
3. Fill in the store listing, content rating, **Data safety** form and target audience.
4. Give the **privacy policy URL** and an **account-deletion web link**, for example `https://YOUR-DOMAIN/privacy.html#delete`. Deletion inside the app already exists under Account → Delete.

Build steps, once the site is live on its final domain:
```bash
npm i -g @bubblewrap/cli
bubblewrap init --manifest=https://YOUR-DOMAIN/manifest.webmanifest   # accept the offer to install the JDK and Android SDK
bubblewrap build                                                     # produces app-release-bundle.aab
```
- Bubblewrap creates a **signing key** (a `.keystore` file). **Back it up somewhere safe and never commit it** (it is already in `.gitignore`). If you lose it, you can't update the app.
- Copy the SHA-256 fingerprint that Bubblewrap prints into `public/.well-known/assetlinks.json` (template below) and deploy. Without this file, Android shows a browser address bar in the app.
- If you use Play App Signing, also add the fingerprint from Play Console → Setup → App signing.

`public/.well-known/assetlinks.json`:
```json
[{"relation":["delegate_permission/common.handle_all_urls"],
  "target":{"namespace":"android_app","package_name":"YOUR.PACKAGE.NAME",
  "sha256_cert_fingerprints":["AA:BB:...:FF"]}}]
```

## Option 3: Apple App Store. Cost: about $99/year (confirm on developer.apple.com)
- You need an **Apple Developer Program** membership. Fee waivers are only for nonprofits, schools and government bodies.
- Apple's guideline **4.2** rejects apps that are mainly "a repackaged website". Wrapping the site as-is is **likely to be rejected**.
- A realistic path is a **Capacitor** wrapper that adds app-like features (native file picker, share sheet, offline cache, push notifications). It also needs a **Mac with Xcode**. Approval is not guaranteed.
- If paid plans are later sold inside the iOS app, Apple's in-app purchase rules (guideline 3.1) apply. Selling through Stripe inside the app is generally not allowed.
- Requirements: a privacy policy link in the app and in App Store Connect, account deletion inside the app (already built), and privacy "nutrition labels".

Recommendation: start with Option 1 now, add Option 2 when you have 12 testers, and decide on Option 3 after real users have tried the app.
