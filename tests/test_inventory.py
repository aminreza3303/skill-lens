from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lens.inventory import collect, discover, read_header


class InventoryTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def write(self, path, text):
        file = self.root / path / 'SKILL.md'
        file.parent.mkdir(parents=True)
        file.write_text(text, encoding='utf-8')
        return file

    def test_header_only(self):
        file = self.write('alpha', '---\nname: alpha\ndescription: |\n  multi\n  line\n---\nSECRET')
        self.assertEqual(read_header(file), ('alpha', 'multi line', None))

    def test_deduplicates_aliases_but_keeps_locations(self):
        file = self.write('a', '---\nname: Search\ndescription: Rank\n---')
        (self.root / 'alias').symlink_to(file.parent, target_is_directory=True)
        self.write('category/b', '---\nname: search\ndescription: Rank\n---')
        self.write('node_modules/noise', '---\nname: skip\n---')
        rows = collect([('Fixture', self.root)])
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(rows[0]['paths']), 2)
        self.assertEqual(rows[0]['sources'], ['Fixture'])

    def test_malformed_header_keeps_folder_name(self):
        file = self.write('broken', '---\nname: [abc\n---\nSECRET')
        name, desc, warning = read_header(file)
        self.assertEqual((name, desc), ('broken', ''))
        self.assertTrue(warning)

    def test_multiple_sources_are_retained(self):
        self.write('alpha', '---\nname: search\ndescription: Find\n---')
        rows = collect([('One', self.root), ('Two', self.root)])
        self.assertEqual(rows[0]['sources'], ['One', 'Two'])
        self.assertEqual(len(rows[0]['paths']), 1)

    def test_no_recursive_vendor_walk(self):
        self.write('x/y/z/fixture', '---\nname: z\n---')
        self.assertEqual(list(discover(self.root)), [])
