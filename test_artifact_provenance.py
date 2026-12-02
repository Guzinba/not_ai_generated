"""Regression checks for rejecting stale or ambiguous benchmark artifacts."""
import unittest
from unittest.mock import patch

import artifact_provenance as provenance


class ProvenanceTests(unittest.TestCase):
    def test_changed_sources_are_rejected(self):
        with patch.object(provenance.Path, 'read_text', return_value='{"sources": {}}'), patch.object(provenance, 'snapshot', return_value={'solver': 'changed'}):
            with self.assertRaisesRegex(ValueError, 'inputs changed'):
                # Include the corpus path expected by the verifier.
                with patch.object(provenance.json, 'loads', return_value={'sources': {}, 'cases_dir': 'cases'}):
                    provenance.verify([])

    def test_changed_csv_is_rejected(self):
        metadata = {'sources': {}, 'cases_dir': 'cases', 'csv_sha256': 'original'}
        with patch.object(provenance.Path, 'read_text', return_value='{}'), patch.object(provenance.json, 'loads', return_value=metadata), patch.object(provenance, 'snapshot', return_value={}), patch.object(provenance, 'sha256', return_value='modified'):
            with self.assertRaisesRegex(ValueError, 'CSV differs'):
                provenance.verify([])

    def test_duplicate_cases_are_rejected(self):
        metadata = {'sources': {}, 'cases_dir': 'cases', 'csv_sha256': 'same'}
        manifest = {'cases': [{'id': str(i), 'difficulty': 'easy'} for i in range(1000)]}
        rows = [{'case': '0', 'difficulty': 'easy'} for _ in range(1000)]
        with patch.object(provenance.Path, 'read_text', return_value='{}'), patch.object(provenance.json, 'loads', side_effect=[metadata, manifest]), patch.object(provenance, 'snapshot', return_value={}), patch.object(provenance, 'sha256', return_value='same'):
            with self.assertRaisesRegex(ValueError, 'Missing or duplicate'):
                provenance.verify(rows)


if __name__ == '__main__':
    unittest.main()
