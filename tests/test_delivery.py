"""交付失敗恢復測試：合成檔案，不抓真行情、不真的部署。"""
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import json
import io
import os

from pmot.delivery import prepare, report_identity, write_json, main, timeliness
from pmot.sources import TAIPEI

NOW = datetime(2026, 11, 11, 8, 17, tzinfo=TAIPEI)


class DeliveryTests(TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        env = patch.dict(os.environ, {'GITHUB_OUTPUT': '', 'GITHUB_STEP_SUMMARY': ''})
        env.start()
        self.addCleanup(env.stop)
        # 測試的合成成功／逾時訊息不能成為真實 Actions annotation。
        stdout = patch('sys.stdout', new_callable=io.StringIO)
        stdout.start()
        self.addCleanup(stdout.stop)
        self.root = Path(self.temp.name)
        self.site = self.root / 'site'
        self.receipt = self.root / '.pmot/deployment.json'
        self.gate = patch('pmot.delivery.trading_day', return_value={'open': True})
        self.gate.start()
        self.addCleanup(self.gate.stop)

    def snapshot(self, day='2026-11-11'):
        entry = {'date': day, 'generated_at': day + 'T08:01:00+08:00',
                 'content': 'data/report.html', 'path': 'reports/report.html', 'status': 'verified'}
        write_json(self.site / 'data/reports.json', [entry])
        write_json(self.site / 'data/report.json', {'synthetic': True})
        for name in ('data/report.html', 'reports/report.html'):
            path = self.site / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('<p>synthetic snapshot</p>', encoding='utf-8')
        return entry

    def decide(self, event='schedule'):
        return prepare(self.site, self.receipt, NOW, event, object())[0]

    def verified_receipt(self, identity):
        return {'status': 'success', 'report': identity, 'targets': {
            'github_pages': {'status': 'verified'}, 'cloudflare': {'status': 'verified'}}}

    def test_before_0800_skips_without_querying_calendar_or_writing_site(self):
        for hour, minute in ((0, 4), (2, 42), (7, 59)):
            with self.subTest(hour=hour, minute=minute):
                early = NOW.replace(hour=hour, minute=minute)
                with patch('pmot.delivery.trading_day', side_effect=AssertionError('Too early')):
                    self.assertEqual(prepare(self.site, self.receipt, early, 'schedule')[0], 'skip')
                self.assertFalse(self.site.exists())

    def test_early_snapshot_receipt_does_not_block_0800_refresh(self):
        entry = self.snapshot()
        entry['generated_at'] = entry['date'] + 'T02:42:00+08:00'
        write_json(self.site / 'data/reports.json', [entry])
        prepare(self.site, self.receipt, NOW, 'push')
        write_json(self.receipt, self.verified_receipt(report_identity(self.site, entry)))
        before = (self.site / entry['path']).read_bytes()
        self.assertEqual(prepare(self.site, self.receipt, NOW.replace(hour=8, minute=0), 'workflow_dispatch')[0], 'generate')
        self.assertEqual((self.site / entry['path']).read_bytes(), before)

    def test_0800_utc_timestamp_is_eligible_and_partial_is_not_requeried(self):
        entry = self.snapshot()
        entry.update(generated_at=entry['date'] + 'T00:00:00+00:00', status='partial')
        write_json(self.site / 'data/reports.json', [entry])
        self.decide()
        write_json(self.receipt, self.verified_receipt(report_identity(self.site, entry)))
        self.assertEqual(self.decide(), 'skip')

    def test_direct_update_before_0800_never_queries_or_publishes(self):
        from pmot.__main__ import update
        with patch('pmot.__main__.trading_day', side_effect=AssertionError('Too early')):
            self.assertFalse(update(self.site, NOW.replace(hour=2, minute=42), object()))
        self.assertFalse(self.site.exists())

    def test_early_generation_is_premature_even_if_deployed_after_0800(self):
        receipt = {'status': 'success', 'report': {'date': '2026-11-11'},
                   'generated_at': '2026-11-11T02:42:00+08:00',
                   'deployment_completed_at': '2026-11-11T08:01:00+08:00'}
        self.assertEqual(timeliness(receipt, '2026-11-11')['status'], 'premature')

    def test_early_trigger_offset_is_not_reported_as_zero_delay(self):
        timing = self.root / 'timing.json'
        env = {'GITHUB_EVENT_NAME': 'schedule', 'TRIGGER_SCHEDULE': '0 8 * * *',
               'RUN_CREATED_AT': '2026-11-10T18:41:46Z', 'REBUILD_ONLY': 'false'}
        args = ['delivery', 'prepare', '--site', str(self.site), '--timing', str(timing)]
        with patch('pmot.delivery.datetime') as dt, patch.dict(os.environ, env), patch('sys.argv', args):
            dt.now.return_value = NOW.replace(hour=2, minute=42)
            dt.fromisoformat.side_effect = datetime.fromisoformat
            main()
        record = json.loads(timing.read_text(encoding='utf-8'))
        self.assertEqual(record['decision'], 'skip')
        self.assertLess(record['trigger_offset_seconds'], 0)
        self.assertIsNone(record['trigger_delay_seconds'])
        self.assertEqual(record['market_state'], 'not_checked')

    def test_no_report_generates_but_yesterday_is_not_reused(self):
        self.assertEqual(self.decide(), 'generate')
        self.snapshot('2026-11-10')
        self.assertEqual(self.decide(), 'generate')

    def test_report_without_receipt_retries_without_mutating_snapshot(self):
        entry = self.snapshot()
        before = (self.site / entry['content']).read_bytes()
        self.assertEqual(self.decide(), 'deploy')
        self.assertEqual(self.decide(), 'deploy')  # 前次部署失敗，補跑仍可恢復。
        self.assertEqual((self.site / entry['content']).read_bytes(), before)
        self.assertEqual(len(json.loads((self.site / 'data/reports.json').read_text(encoding='utf-8'))), 1)

    def test_success_receipt_skips_repeated_runs(self):
        entry = self.snapshot()
        self.decide()
        write_json(self.receipt, self.verified_receipt(report_identity(self.site, entry)))
        self.assertEqual(self.decide(), 'skip')
        self.assertEqual(self.decide('workflow_dispatch'), 'skip')
        self.assertEqual(self.decide('push'), 'deploy')

    def test_failed_or_mismatched_receipt_retries(self):
        entry = self.snapshot()
        self.decide()
        identity = report_identity(self.site, entry)
        write_json(self.receipt, {'status': 'pending', 'report': identity})
        self.assertEqual(self.decide(), 'deploy')
        identity['sha256'] = 'wrong'
        write_json(self.receipt, {'status': 'success', 'report': identity})
        self.assertEqual(self.decide(), 'deploy')

    def test_asset_change_requires_redeployment(self):
        entry = self.snapshot()
        self.decide()
        write_json(self.receipt, self.verified_receipt(report_identity(self.site, entry)))
        (self.site / 'assets').mkdir()
        (self.site / 'assets/app.js').write_text('changed')
        self.assertEqual(self.decide(), 'deploy')

    def test_closed_or_unconfirmed_day_does_not_package(self):
        with patch('pmot.delivery.trading_day', return_value={'open': False, 'reason': '休市'}):
            self.assertEqual(self.decide(), 'skip')
        with patch('pmot.delivery.trading_day', side_effect=ValueError('unconfirmed')):
            with self.assertRaises(ValueError): self.decide()
        self.assertFalse(self.site.exists())

    def test_manual_rebuild_does_not_query_markets_or_overwrite_official_check(self):
        self.snapshot()
        timing = self.root / 'timing.json'
        check = self.root / 'check.json'
        closed = {'market_state': 'closed', 'source': 'official calendar'}
        write_json(check, closed)
        args = ['delivery', 'prepare', '--site', str(self.site), '--receipt', str(self.receipt),
                '--timing', str(timing), '--check', str(check)]
        with patch.dict(os.environ, {'GITHUB_EVENT_NAME': 'workflow_dispatch', 'REBUILD_ONLY': 'true'}), \
                patch('pmot.delivery.trading_day', side_effect=AssertionError('Rebuild must not query markets')), \
                patch('sys.argv', args):
            main()
        evidence = json.loads(timing.read_text(encoding='utf-8'))
        self.assertEqual(evidence['decision'], 'deploy')
        self.assertTrue(evidence['rebuild_only'])
        self.assertEqual(evidence['market_state'], 'not_checked')
        args[1] = 'checkpoint'
        with patch('sys.argv', args):
            main()
        self.assertEqual(json.loads(check.read_text(encoding='utf-8')), closed)

    def test_missing_snapshot_fails_instead_of_skipping(self):
        self.snapshot()
        (self.site / 'data/report.json').unlink()
        with self.assertRaises(FileNotFoundError): self.decide()

    def test_package_pending_then_confirm_success_with_real_times(self):
        self.snapshot()
        self.decide()
        timing = self.root / 'timing.json'
        proof = self.root / 'proof.json'
        write_json(timing, {'run_id': '123', 'run_attempt': '1', 'run_url': 'https://example.com/'})
        args = ['delivery', 'package', '--site', str(self.site), '--receipt', str(self.receipt), '--timing', str(timing), '--proof', str(proof)]
        with patch.dict(os.environ, {'GITHUB_RUN_ID': '123', 'GITHUB_RUN_ATTEMPT': '1'}), patch('sys.argv', args):
            main()
            pending = json.loads(timing.read_text(encoding='utf-8'))
            self.assertEqual(pending['status'], 'pending')
            self.assertNotIn('deployment_completed_at', pending)
            self.assertFalse(self.receipt.exists())
            args[1] = 'confirm'
            evidence = self.verified_receipt(pending['report'])
            evidence.update(run_id='123', run_attempt='1')
            write_json(proof, evidence)
            main()
            success = json.loads(self.receipt.read_text(encoding='utf-8'))
            self.assertEqual(success['status'], 'success')
            self.assertGreaterEqual(success['deployment_completed_at'], pending['deployment_requested_at'])
        self.assertEqual(self.decide(), 'skip')

    def test_legacy_or_partial_target_receipt_is_redeployed_without_new_report(self):
        entry = self.snapshot(); self.decide()
        identity = report_identity(self.site, entry)
        write_json(self.receipt, {'status': 'success', 'report': identity})
        self.assertEqual(self.decide(), 'deploy')
        incomplete = self.verified_receipt(identity)
        incomplete['targets']['cloudflare']['status'] = 'failed'
        write_json(self.receipt, incomplete)
        self.assertEqual(self.decide(), 'deploy')
        self.assertEqual(len(json.loads((self.site / 'data/reports.json').read_text(encoding='utf-8'))), 1)

    def test_confirmation_requires_both_targets_for_exact_run_and_snapshot(self):
        entry = self.snapshot(); self.decide()
        identity = report_identity(self.site, entry)
        timing, proof = self.root / 'timing.json', self.root / 'proof.json'
        write_json(timing, {'status': 'pending', 'run_id': '123', 'run_attempt': '1', 'report': identity})
        args = ['delivery', 'confirm', '--site', str(self.site), '--receipt', str(self.receipt), '--timing', str(timing), '--proof', str(proof)]
        for evidence in [{}, {'run_id': '123', 'run_attempt': '1', **self.verified_receipt({'wrong': True})},
                         {'run_id': '999', 'run_attempt': '1', **self.verified_receipt(identity)}]:
            write_json(proof, evidence)
            with patch.dict(os.environ, {'GITHUB_RUN_ID': '123', 'GITHUB_RUN_ATTEMPT': '1'}), patch('sys.argv', args):
                with self.assertRaises(ValueError): main()
            self.assertFalse(self.receipt.exists())

    def test_cannot_confirm_other_run_or_changed_report(self):
        self.snapshot()
        self.decide()
        timing = self.root / 'timing.json'
        write_json(timing, {'status': 'pending', 'run_id': 'other', 'run_attempt': '1'})
        args = ['delivery', 'confirm', '--site', str(self.site), '--receipt', str(self.receipt), '--timing', str(timing)]
        with patch.dict(os.environ, {'GITHUB_RUN_ID': '123'}), patch('sys.argv', args):
            with self.assertRaises(ValueError): main()
        entry = json.loads((self.site / 'data/reports.json').read_text(encoding='utf-8'))[0]
        write_json(timing, {'status': 'pending', 'run_id': '123', 'run_attempt': '1',
                            'report': report_identity(self.site, entry)})
        (self.site / 'data/report.html').write_text('changed since packaging')
        with patch.dict(os.environ, {'GITHUB_RUN_ID': '123', 'GITHUB_RUN_ATTEMPT': '1'}), patch('sys.argv', args):
            with self.assertRaises(ValueError): main()
        self.assertFalse(self.receipt.exists())

    def test_workflow_has_three_slots_and_success_only_receipt(self):
        # YAML 用獨立解析器在 CI 外額外檢查；此處保護排程與失敗恢復關鍵設定。
        text = (Path(__file__).resolve().parents[1] / '.github/workflows/daily-report.yml').read_text(encoding='utf-8-sig')
        for minute in ('0', '17', '37'):
            self.assertIn(f"cron: '{minute} 8 * * *'", text)
        self.assertIn("if: steps.deployment.outcome == 'failure'", text)
        self.assertIn("steps.query.outputs.changed == 'true'", text)
        self.assertIn('cancel-in-progress: false', text)

    def test_timeliness_requires_confirmed_current_day_and_completion_before_nine(self):
        receipt = {'status': 'success', 'report': {'date': '2026-11-16'},
                   'generated_at': '2026-11-16T08:59:00+08:00',
                   'deployment_completed_at': '2026-11-16T00:59:59+00:00'}
        self.assertEqual(timeliness(receipt, '2026-11-16')['status'], 'on_time')
        receipt['deployment_completed_at'] = '2026-11-16T09:00:00+08:00'
        self.assertEqual(timeliness(receipt, '2026-11-16')['status'], 'late')
        receipt['deployment_completed_at'] = '2026-11-16T11:21:06+08:00'
        result = timeliness(receipt, '2026-11-16')
        self.assertEqual(result['status'], 'late')
        self.assertEqual(result['late_seconds'], 8466)
        self.assertEqual(timeliness(receipt, '2026-11-17')['status'], 'unconfirmed')
        receipt['status'] = 'pending'
        self.assertEqual(timeliness(receipt, '2026-11-16')['status'], 'unconfirmed')

    def test_timeliness_does_not_infer_success_from_generation_alone(self):
        receipt = {'status': 'success', 'report': {'date': '2026-11-16'},
                   'generated_at': '2026-11-16T08:00:00+08:00'}
        for value in [None, 'invalid', '2026-11-16T08:05:00', '2026-11-16T07:59:00+08:00']:
            with self.subTest(value=value):
                receipt['deployment_completed_at'] = value
                self.assertEqual(timeliness(receipt, '2026-11-16')['status'], 'unconfirmed')

    def test_backup_delay_uses_its_own_slot_and_records_decision(self):
        timing = self.root / 'timing.json'
        args = ['delivery', 'prepare', '--site', str(self.site), '--receipt', str(self.receipt), '--timing', str(timing)]
        env = {'GITHUB_EVENT_NAME': 'schedule', 'TRIGGER_SCHEDULE': '17 8 * * *',
               'RUN_CREATED_AT': '2026-11-11T00:19:00Z', 'RUN_STARTED_AT': '2026-11-11T00:19:01Z'}
        with patch('pmot.delivery.datetime') as dt, patch.dict(os.environ, env), patch('sys.argv', args):
            dt.now.return_value = NOW
            dt.fromisoformat.side_effect = datetime.fromisoformat
            main()
        record = json.loads(timing.read_text(encoding='utf-8'))
        self.assertEqual(record['trigger_delay_seconds'], 120)
        self.assertEqual(record['decision'], 'generate')
        self.assertEqual(record['workflow_started_at'], env['RUN_STARTED_AT'])

    def test_prepare_failure_keeps_timing_evidence(self):
        timing = self.root / 'timing.json'
        args = ['delivery', 'prepare', '--site', str(self.site), '--receipt', str(self.receipt), '--timing', str(timing)]
        with patch.dict(os.environ, {'GITHUB_EVENT_NAME': 'workflow_dispatch'}), patch('sys.argv', args), patch('pmot.delivery.trading_day', side_effect=ValueError('official unavailable')):
            with self.assertRaises(ValueError): main()
        record = json.loads(timing.read_text(encoding='utf-8'))
        self.assertEqual(record['decision'], 'failed')
        self.assertIn('prepared_at', record)

    def test_gate_evidence_is_structured_and_never_guessed(self):
        info = {}
        prepare(self.site, self.receipt, NOW, 'schedule', object(), gate_info=info)
        self.assertIs(info['open'], True)
        with patch('pmot.delivery.trading_day', return_value={'open': False, 'reason': 'official closed'}):
            info = {}
            self.assertEqual(prepare(self.site, self.receipt, NOW, 'schedule', object(), gate_info=info)[0], 'skip')
            self.assertIs(info['open'], False)

    def test_checkpoint_saves_closed_but_push_does_not_overwrite_it(self):
        timing = self.root / 'timing.json'
        check = self.root / 'check.json'
        args = ['delivery', 'checkpoint', '--timing', str(timing), '--check', str(check)]
        closed = {'date': '2026-11-11', 'event': 'workflow_dispatch', 'market_state': 'closed', 'decision': 'skip'}
        write_json(timing, closed)
        with patch('sys.argv', args): main()
        self.assertEqual(json.loads(check.read_text(encoding='utf-8')), closed)
        write_json(timing, {'event': 'push', 'market_state': 'not_checked'})
        with patch('sys.argv', args): main()
        self.assertEqual(json.loads(check.read_text(encoding='utf-8')), closed)
