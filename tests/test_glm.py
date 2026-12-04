import os
import pathlib
import subprocess
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / 'glm'

class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = pathlib.Path(self.tmp.name)
        (self.home / 'bin').mkdir()
        codex = self.home / 'bin' / 'codex'
        codex.write_text('#!/bin/sh\nprintf "%s\\n" "$EXPLABS_API_KEY" "$@"\n')
        codex.chmod(0o755)
        self.env = dict(os.environ, HOME=str(self.home), PATH=f'{self.home}/bin:/usr/bin:/bin')
        self.env.pop('EXPLABS_API_KEY', None)

    def run_glm(self, *args):
        return subprocess.run([str(SCRIPT), *args], env=self.env, text=True, capture_output=True)

    def test_launches_codex_with_config_and_arguments(self):
        config = self.home / '.config/explabs/.env'
        config.parent.mkdir(parents=True)
        config.write_text('EXPLABS_API_KEY=fixture-key\n')
        result = self.run_glm('hello world')
        self.assertEqual(result.returncode, 0, result.stderr)
        for expected in ('fixture-key', 'glm-5.3-uncensored', '--dangerously-bypass-approvals-and-sandbox', 'hello world', 'model_providers.explabs.name="Experiential"'):
            self.assertIn(expected, result.stdout)

    def test_missing_key_fails_without_starting_codex(self):
        result = self.run_glm()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('EXPLABS_API_KEY', result.stderr)

    def test_environment_key_works_without_config(self):
        self.env['EXPLABS_API_KEY'] = 'env-key'
        self.assertEqual(self.run_glm().returncode, 0)

if __name__ == '__main__':
    unittest.main()
