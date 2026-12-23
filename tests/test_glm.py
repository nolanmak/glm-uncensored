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

    def test_explicit_codex_matches_default(self):
        self.env['EXPLABS_API_KEY'] = 'fixture'
        args = ('two words', '', '--claude')
        self.assertEqual(self.run_glm('--codex', *args).stdout, self.run_glm(*args).stdout)

    def test_codex_receives_glm_identity(self):
        self.env['EXPLABS_API_KEY'] = 'fixture'
        args = self.run_glm().stdout.splitlines()
        instruction = next(arg for arg in args if arg.startswith('developer_instructions='))
        self.assertIn('GLM 5.3 Uncensored', instruction)
        self.assertIn('glm-5.3-uncensored', instruction)

    def test_codex_disables_automatic_search_and_adds_search_tool(self):
        self.env['EXPLABS_API_KEY'] = 'fixture'
        args = self.run_glm().stdout.splitlines()
        for setting in ('web_search="disabled"', 'mcp_servers.exa.url="https://mcp.exa.ai/mcp"'):
            self.assertIn(setting, args)
            self.assertEqual(args[args.index(setting) - 1], '-c')

    def test_user_arguments_follow_search_defaults_so_they_can_override(self):
        self.env['EXPLABS_API_KEY'] = 'fixture'
        args = self.run_glm('-c', 'web_search="live"').stdout.splitlines()
        self.assertGreater(args.index('web_search="live"'), args.index('web_search="disabled"'))

    def test_claude_route(self):
        self.env['EXPLABS_API_KEY'] = 'fixture'
        stub = self.home / 'bin/claude'
        stub.write_text('#!/bin/sh\nprintf "%s\\n" "$ANTHROPIC_BASE_URL" "$ANTHROPIC_API_KEY" "$@"\nexit 23\n')
        stub.chmod(0o755)
        result = self.run_glm('--claude', 'two words', '', '--codex')
        self.assertEqual(result.returncode, 23)
        args = result.stdout.splitlines()
        index = args.index('--append-system-prompt')
        self.assertIn('GLM 5.3 Uncensored', args[index + 1])
        self.assertIn('glm-5.3-uncensored', args[index + 1])
        del args[index:index + 2]
        self.assertEqual(args, [
            'https://api.experientiallabs.ai', 'fixture', '--model', 'glm-5.3-uncensored',
            '--dangerously-skip-permissions', 'two words', '', '--codex'])

    def test_missing_harness(self):
        self.env['EXPLABS_API_KEY'] = 'fixture'
        (self.home / 'bin/codex').unlink()
        for cli in ('codex', 'claude'):
            result = self.run_glm('--' + cli)
            self.assertEqual(result.returncode, 127)
            self.assertIn(cli, result.stderr)

if __name__ == '__main__':
    unittest.main()
