# Standalone endpoints (manual)

- Open /share/ with no query, then ?r=bad. Expect invalid and broken-link
  messages respectively, each with a working home link.
- Open /share/?r=eyJuIjoiQSIsImUiOlsiU3F1YXQiXX0. Expect routine A,
  one Squat entry, a home link and the APK link on Android or App Store
  elsewhere. Inspect the destination without downloading.
- Open /strava/callback/ without parameters and expect a missing-code
  message. With ?error=access_denied expect denial and no app launch.
  In an isolated browser with protocol handling blocked, ?code=dummy
  should expose a manual app link retaining the query and show fallback
  text after two seconds. Never use live authorization data.
