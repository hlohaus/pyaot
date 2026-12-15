import io
import unittest


EVENTS = []


class SampleTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        EVENTS.append("setUpClass")

    @classmethod
    def tearDownClass(cls):
        EVENTS.append("tearDownClass")

    def setUp(self):
        EVENTS.append("setUp")

    def tearDown(self):
        EVENTS.append("tearDown")

    def test_assertions(self):
        self.assertEqual(1 + 1, 2)
        self.assertNotEqual(1, 2)
        self.assertTrue([1])
        self.assertFalse([])
        self.assertIsNone(None)
        self.assertIsNotNone(0)
        self.assertIn("a", "abc")
        self.assertNotIn("z", "abc")
        self.assertIsInstance(1, int)
        self.assertGreater(3, 2)
        self.assertLessEqual(2, 2)
        self.assertAlmostEqual(0.1 + 0.2, 0.3)
        self.assertRegex("abc123", r"\d+")
        self.assertCountEqual([1, 2, 2], [2, 1, 2])
        self.assertListEqual([1, 2], [1, 2])
        self.assertDictEqual({"a": 1}, {"a": 1})
        self.assertSetEqual({1, 2}, {2, 1})
        with self.assertRaises(ValueError) as ctx:
            raise ValueError("boom")
        self.assertEqual(str(ctx.exception), "boom")
        self.assertRaises(KeyError, lambda: {}["missing"])
        with self.assertRaisesRegex(ValueError, "b.*m"):
            raise ValueError("boom")
        self.addCleanup(lambda: EVENTS.append("cleanup"))

    def test_subtest(self):
        for value in (1, 2, 3):
            with self.subTest(value=value):
                self.assertGreater(value, 0)

    @unittest.skip("not today")
    def test_skipped(self):
        self.fail("should not run")

    @unittest.expectedFailure
    def test_expected_failure(self):
        self.assertEqual(1, 2)


class FailingTest(unittest.TestCase):
    def test_failure(self):
        self.assertEqual(1, 2)

    def test_error(self):
        raise RuntimeError("kaput")


loader = unittest.TestLoader()
print(loader.getTestCaseNames(SampleTest))
suite = loader.loadTestsFromTestCase(SampleTest)
print(suite.countTestCases())

stream = io.StringIO()
result = unittest.TextTestRunner(
    stream=stream, verbosity=2).run(suite)
print(result.testsRun, result.wasSuccessful(),
      len(result.skipped), len(result.expectedFailures),
      len(result.failures), len(result.errors))
print(EVENTS)
output = stream.getvalue()
print("ok" in output, "skipped" in output,
      "expected failure" in output, output.rstrip().endswith(
          "OK (skipped=1, expected failures=1)"))

stream = io.StringIO()
result = unittest.TextTestRunner(
    stream=stream, verbosity=1).run(
        loader.loadTestsFromTestCase(FailingTest))
print(result.testsRun, result.wasSuccessful(),
      len(result.failures), len(result.errors))
print("FAILED (failures=1, errors=1)" in stream.getvalue())

single = SampleTest("test_assertions")
result = single.run()
print(result.testsRun, result.wasSuccessful())

try:
    SampleTest("test_nope")
except ValueError as exc:
    print("ValueError", "test_nope" in str(exc))
