import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.deployment_descriptor import DescriptorError, observe_deployment, source_projection


class VerifyDeploymentTests(unittest.TestCase):
    def test_public_identity_runtime_and_generated_salt_are_independent_evidence(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary)
            expected={'workspace':{'name':'TEAM'},'app':{'id':100,'name':'Selected',
                'databaseSession':{'parsingSchema':'DEMO'},'runtime':{'debugging':True,'logging':False},
                'sessionStateProtection':{'checksumSalt':'a'*64}}}
            public=copy.deepcopy(expected);del public['app']['sessionStateProtection']
            (root/'public.json').write_text(json.dumps(public))
            (root/'default.json').write_text(json.dumps({'app':{'id':100,'sessionStateProtection':{'checksumSalt':'a'*64}}}))
            observe_deployment(root/'public.json',root/'default.json',expected)
            public['app']['runtime']['debugging']=False
            (root/'public.json').write_text(json.dumps(public))
            with self.assertRaisesRegex(DescriptorError,'app.runtime.debugging'):
                observe_deployment(root/'public.json',root/'default.json',expected)

    def test_missing_effective_evidence_refuses(self):
        with self.assertRaises(DescriptorError):
            observe_deployment(Path('/missing/public.json'),Path('/missing/default.json'),{'app':{}})

    def test_only_selected_top_level_name_can_differ(self):
        expected={'app':{'name':'New'}}
        before=b'app SAMPLE (\n    name: Old\n    runtime {\n        logging: true\n    }\n)\n'
        after=before.replace(b'name: Old',b'name: New')
        self.assertEqual(source_projection(before,expected),source_projection(after,expected))
        self.assertNotEqual(source_projection(before,expected),source_projection(after.replace(b'logging: true',b'logging: false'),expected))
        self.assertNotEqual(source_projection(before,{'app':{}}),source_projection(after,{'app':{}}))

    def test_ambiguous_name_projection_fails_closed(self):
        for raw in (b'app SAMPLE ()\n',b'    name: One\n    name: Two\n'):
            with self.assertRaises(DescriptorError):source_projection(raw,{'app':{'name':'New'}})

    def test_subscription_remap_requires_generated_and_public_destination_evidence(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            expected = {'workspace': {'name': 'DEMO'}, 'app': {'id': 100, 'databaseSession': {'parsingSchema': 'DEMO'}}, 'subscription': {'masterApps': {'200': 300}}}
            public = copy.deepcopy(expected); public['subscription'] = {'masterApplicationIds': [300]}
            generated = {'subscription': {'masterApps': {'300': 300}}}
            (root / 'public.json').write_text(json.dumps(public)); (root / 'default.json').write_text(json.dumps(generated))
            observe_deployment(root / 'public.json', root / 'default.json', expected)
            public['subscription']['masterApplicationIds'] = [200]
            (root / 'public.json').write_text(json.dumps(public))
            with self.assertRaisesRegex(DescriptorError, 'subscription'):
                observe_deployment(root / 'public.json', root / 'default.json', expected)

    def test_only_structural_subscription_master_is_remapped(self):
        from scripts.deployment_descriptor import remap_subscription_source
        expected = {'subscription': {'masterApps': {'200': 300}}}
        raw = b'list sample (\n    name: Sample\n    subscription {\n        master: @/200/sample\n    }\n    comments: @/200/sample\n)\n'
        transformed = remap_subscription_source(raw, expected)
        self.assertEqual(transformed, raw.replace(b'master: @/200/sample', b'master: @/300/sample'))
        code = b'process code (\n    plsqlCode: ```\n    subscription {\n        master: @/200/sample\n    }\n```\n)\n'
        self.assertEqual(remap_subscription_source(code, expected), code)

    def test_verify_deployment_state_sql_contract_and_source_projection_skips_fences(self):
        from scripts.deployment_descriptor import source_projection

        sql = (Path(__file__).resolve().parents[1] / 'scripts' / 'verify_deployment_state.sql').read_text(encoding='utf-8')
        self.assertIn('SET LONG 2000000000', sql)
        self.assertIn('SET LONGCHUNKSIZE 32767', sql)
        self.assertIn('COALESCE(', sql)
        self.assertIn("TO_CLOB('[]')", sql)
        self.assertIn('RETURNING CLOB', sql)

        raw = b'app X (\n    source: ```\n    name: Fake\n    ```\n    name: Real\n)\n'
        projected = source_projection(raw, {'app': {'name': 'Override'}})
        self.assertIn(b'    name: Fake\n', projected)
        self.assertNotIn(b'    name: Real\n', projected)

    def test_source_projection_reads_every_key_form_that_opens_a_fence(self):
        for opener in (b'    "k": ```sql\n', b'    9k: ```\n', b'    $k: ```\n', b'    /* c */ k: ```\n'):
            with self.subTest(opener=opener):
                raw = b'app X (\n' + opener + b'    name: Fake\n    ```\n    name: Real\n)\n'
                self.assertEqual(source_projection(raw, {'app': {'name': 'Override'}}),
                                 raw.replace(b'    name: Real\n', b''))

    def test_source_projection_ignores_backticks_inside_values_and_keeps_bytes(self):
        expected = {'app': {'name': 'Override'}}
        for newline in (b'\n', b'\r\n'):
            with self.subTest(newline=newline):
                raw = newline.join((b'app X (', b'    comments: "a ``` b"', b'    // note', b'    name: Real',
                                    b'    title: "\xff\xfe\x85"', b')', b''))
                self.assertEqual(source_projection(raw, expected), raw.replace(b'    name: Real' + newline, b''))
        command = subprocess.run(
            [sys.executable, str(Path(__file__).resolve().parents[1] / 'scripts/deployment_descriptor.py'), '--help'],
            capture_output=True, text=True, encoding='utf-8', check=False)
        self.assertEqual(command.returncode, 0, command.stderr)
