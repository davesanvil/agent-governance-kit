# Reusable workflow: Android to Google Play testing

[`.github/workflows/android-play-internal.yml`](../.github/workflows/android-play-internal.yml) provides a reusable `workflow_call` pipeline for Android Gradle projects building signed `.aab` bundles and releasing to Google Play testing tracks:

- **Validation** builds without release credentials. Inspection artifacts are off by default. Enabling them also shares signed bundles on upload runs with users who can download workflow artifacts.
- **Uploads** require a manual dispatch, `upload_to_play: true`, and an exact match between `play_environment` and the caller's repository or organization variable `PLAY_UPLOAD_ENVIRONMENT`. Pre-create that environment with required reviewers and branch restrictions. The name check catches caller typos; it cannot verify GitHub protection settings. Keep release secrets only in that environment, not in repository-wide secrets.
- **Signing** runs serially per package across tracks, with the setup-gradle action cache disabled. Wire `System.getenv("ANDROID_VERSION_CODE")` into every release flavor's Gradle version code. The job checks the manifest, then rechecks its own SHA-256 before upload. Only a separately supplied `expected_aab_sha256` pins the signed bundle to an independent digest.
- **Credentials** are required by default for an upload. With `require_secrets: false`, missing both the keystore and Play account skips upload; if only one is present, or both are present but signing details are missing, the job fails. The service account file is created only after the build, immediately before upload. Use a trusted build and runner; these steps share a job.
- **Draft App API quirk:** The Google Play Developer Publishing API rejects `status: completed` until an app completes its initial manual Play Console rollout and leaves Draft state. Pass `release_status: draft` explicitly while an app is still in Draft state; this workflow never auto-falls back, auto-promotes, or mutates store listing state. Staged rollout statuses (`inProgress`, `halted`) require `user_fraction` strictly between `0` and `1`.

Example caller snippet (pin to an immutable commit SHA from a tagged release, and ensure the named GitHub Environment has Required Reviewers + branch protections configured before enabling uploads):

```yaml
jobs:
  android-play:
    uses: davesanvil/agent-governance-kit/.github/workflows/android-play-internal.yml@<COMMIT_SHA> # v2.0.0
    with:
      package_name: com.example.app
      test_task: ":app:testReleaseUnitTest"
      upload_to_play: ${{ github.event_name == 'workflow_dispatch' && inputs.upload_to_play }}
      play_environment: play-internal
      release_status: ${{ inputs.release_status || 'completed' }}
```

| Input | Default | Purpose |
|---|---|---|
| `package_name` | _(required)_ | Android `applicationId` in Google Play Console |
| `bundle_task` | `:app:bundleRelease` | Gradle task building the `.aab` |
| `bundle_path` | `app/build/outputs/bundle/release/app-release.aab` | Literal `.aab` output path (globs/lists rejected) |
| `test_task` | `""` | Optional Gradle test task for credential-free validation |
| `track` | `internal` | Google Play track (`internal`, `alpha`, `beta`, `production`) |
| `release_status` | `completed` | Explicit Play release status (`completed`, `draft`, `halted`, `inProgress`) |
| `user_fraction` | `""` | Rollout fraction `(0, 1)` required for `inProgress` and `halted` |
| `version_code_offset` | `100` | Base added to `github.run_number` when override is unset |
| `version_code_override` | `""` | Optional positive integer `versionCode` override |
| `java_version` | `"17"` | JDK version for `actions/setup-java` |
| `require_secrets` | `true` | Fail closed on missing secrets during `workflow_dispatch` uploads |
| `upload_to_play` | `false` | Explicit opt-in for Google Play upload on `workflow_dispatch` |
| `play_environment` | `""` | Required for uploads: protected GitHub `environment` for upload job |
| `expected_aab_sha256` | `""` | Optional 64-hex SHA-256 pin checked against the signed `.aab` |
| `upload_bundle_artifact` | `false` | Upload `.aab` + `.sha256` inspection artifact |

Required secrets when uploading (`ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD`, `PLAY_SERVICE_ACCOUNT_JSON`) must be configured on the protected environment. The workflow uses temporary credential files and requests cleanup even on failure. Your own Gradle build can still read the signing secrets, so protect the environment that holds them.
