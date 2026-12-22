import subprocess
import textwrap
import unittest
from pathlib import Path


WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/android-play-internal.yml"


class UploadPolicy(unittest.TestCase):
    def test_upload_requires_explicit_approved_environment(self) -> None:
        text = WORKFLOW.read_text()
        self.assertNotIn("publish_no_env", text)
        self.assertIn("environment: ${{ inputs.play_environment }}", text)
        self.assertIn("APPROVED_ENVIRONMENT: ${{ vars.PLAY_UPLOAD_ENVIRONMENT }}", text)
        script = textwrap.dedent(text.split("        run: |\n", 1)[1].split("      - name:", 1)[0])
        env = dict(PACKAGE_NAME="com.example.app", BUNDLE_TASK="bundleRelease", TEST_TASK="",
                   BUNDLE_PATH="app.aab", TRACK="internal", RELEASE_STATUS="completed",
                   USER_FRACTION="", VERSION_CODE_OFFSET="100", VERSION_CODE_OVERRIDE="",
                   EXPECTED_AAB_SHA256="", RUN_NUMBER="1", GITHUB_ENV="/dev/null",
                   GITHUB_OUTPUT="/dev/null", APPROVED_ENVIRONMENT="play-internal")
        for event, upload, name, expected in [
            ("pull_request", "false", "", 0),
            ("pull_request", "true", "play-internal", 1),
            ("workflow_dispatch", "true", "", 1),
            ("workflow_dispatch", "true", "play-interna", 1),
            ("workflow_dispatch", "true", "play-internal", 0),
        ]:
            result = subprocess.run(["bash", "-c", script], text=True, capture_output=True,
                                    env=dict(env, EVENT_NAME=event, UPLOAD_TO_PLAY=upload,
                                             PLAY_ENVIRONMENT=name))
            self.assertEqual(result.returncode, expected, result.stderr)

    def test_signing_defaults_and_order(self) -> None:
        text = WORKFLOW.read_text()
        for key, default in (("require_secrets", "true"), ("upload_bundle_artifact", "false")):
            block = text.split("      " + key + ":", 1)[1].split("default: ", 1)[1]
            self.assertEqual(block.splitlines()[0], default)
        job = text.split("\n  publish:\n")[1]
        self.assertIn("cache-disabled: true", job)
        self.assertLess(job.index("./gradlew "), job.index(' > "$sa_file"'))
        self.assertLess(job.index(' > "$sa_file"'), job.index("uses: r0adkll/"))

    def test_missing_release_credentials(self) -> None:
        text = WORKFLOW.read_text().split("        id: creds\n", 1)[1]
        script = textwrap.dedent(text.split("        run: |\n", 1)[1].split("      - name:", 1)[0])
        for required, account, expected in [
            ("true", "false", 1), ("false", "false", 0), ("false", "true", 1),
        ]:
            result = subprocess.run(
                ["bash", "-c", script], text=True, capture_output=True,
                env=dict(REQUIRE_SECRETS=required, HAS_PLAY_ACCOUNT=account,
                         ANDROID_KEYSTORE_BASE64="", GITHUB_OUTPUT="/dev/null"),
            )
            self.assertEqual(result.returncode, expected, result.stderr)
