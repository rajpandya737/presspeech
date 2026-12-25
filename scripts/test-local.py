"""Guard the production mic entry point. No audio hardware or TCC grants needed."""
from pathlib import Path
import unittest

source = (Path(__file__).resolve().parents[1] / 'swift/Sources/Presspeech/main.swift').read_text()
production = source.split('\n#if DEBUG\n', 1)[0]

def body(signature):
    start = production.index('func ' + signature + '(')
    return production[start:production.index('\n    }', start)]

class LocalPolicy(unittest.TestCase):
    def test_only_explicit_requests_open_input(self):
        self.assertEqual(production.count('try engine.start()'), 1)
        self.assertIn('try engine.start()', body('startRecording'))
        self.assertEqual(production.count('audio.startRecording('), 1)
        self.assertIn('audio.startRecording(', body('handlePress'))
        self.assertNotIn('audio.prepareInputGraph(', production)
        self.assertNotIn('audio.startEngine(', production)

    def test_wake_restores_shortcut(self):
        wake = body('recoverRuntimeAfterWakeIfNeeded')
        self.assertIn('case .restoreHotkey:', wake)
        self.assertIn('completeReadinessIfPossible(', wake)
        self.assertIn('hotkey.start()', body('completeReadinessIfPossible'))
        for name in ['startStartup','completeReadinessIfPossible','recoverRuntimeAfterWakeIfNeeded',
                     'handleAudioConfigurationChange','invalidateAudioInput','closeIdleAudioInputIfNeeded']:
            self.assertNotRegex(body(name), r'(startRecording|prepareInputGraph|startEngine)\(')

    def test_start_failure_keeps_shortcut(self):
        failure = body('handlePress').split('try audio.startRecording', 1)[1].split('} catch {', 1)[1].split('return', 1)[0]
        self.assertIn('hotkey.resetToggleState()', failure)
        self.assertIn('.microphoneStartFailed', failure)
        self.assertNotRegex(failure, 'recordStartupFailure|hotkey.stop|isReady = false')

    def test_no_release_checks(self):
        self.assertNotRegex(production, r'(?m)^\s*startUpdateCheckLoop\(')
        self.assertNotIn('#selector(checkForUpdatesClicked', production)
        self.assertNotIn('#selector(toggleCheckForUpdates', production)

if __name__ == '__main__':
    unittest.main()
