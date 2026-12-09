import unittest
import os
import sys
import tempfile
import shutil

# FIX: Add 'code' directory to sys.path so unittest can find treel_indexer module
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))

from treel_indexer import TreeLIndexer, extract_requirements

class TestTreeLIndexer(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.root = self.test_dir
        os.makedirs(os.path.join(self.root, "dir1"))
        os.makedirs(os.path.join(self.root, "dir2"))
        with open(os.path.join(self.root, "file1.txt"), "w") as f: f.write("test")
        with open(os.path.join(self.root, "dir1", "file2.txt"), "w") as f: f.write("test")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_01_scan_tree_l_root(self):
        idx = TreeLIndexer(self.root)
        self.assertTrue(len(idx.scan_tree_l()) > 0)

    def test_02_scan_tree_l_count(self):
        idx = TreeLIndexer(self.root)
        self.assertEqual(len(idx.scan_tree_l()), 4)

    def test_03_scan_tree_l_dirs(self):
        idx = TreeLIndexer(self.root)
        self.assertEqual(idx.scan_tree_l()["dir1"], "DIR")
        self.assertEqual(idx.scan_tree_l()["dir2"], "DIR")

    def test_04_scan_tree_l_files(self):
        idx = TreeLIndexer(self.root)
        self.assertEqual(idx.scan_tree_l()["file1.txt"], "FILE")
        self.assertEqual(idx.scan_tree_l()["dir1/file2.txt"], "FILE")

    def test_05_scan_invalid_root(self):
        idx = TreeLIndexer("invalid_path")
        with self.assertRaises(ValueError):
            idx.scan_tree_l()

    def test_06_binary_search_found(self):
        idx = TreeLIndexer(self.root)
        idx.scan_tree_l()
        self.assertEqual(idx.binary_search_lookup("dir1"), "DIR")

    def test_07_binary_search_not_found(self):
        idx = TreeLIndexer(self.root)
        idx.scan_tree_l()
        self.assertIsNone(idx.binary_search_lookup("nonexistent"))

    def test_08_binary_search_first(self):
        idx = TreeLIndexer(self.root)
        idx.scan_tree_l()
        first_key = idx.sorted_keys[0]
        self.assertIsNotNone(idx.binary_search_lookup(first_key))

    def test_09_binary_search_last(self):
        idx = TreeLIndexer(self.root)
        idx.scan_tree_l()
        last_key = idx.sorted_keys[-1]
        self.assertIsNotNone(idx.binary_search_lookup(last_key))

    def test_10_extract_requirements(self):
        req = extract_requirements()
        self.assertIn("os", req)
        self.assertIn("python_version", req)
        self.assertIn("cpu_cores", req)