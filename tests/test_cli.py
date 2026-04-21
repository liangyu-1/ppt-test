import unittest

from ppt_template_agent.cli import main


class CLITest(unittest.TestCase):
    def test_cli_requires_output_dir(self) -> None:
        with self.assertRaises(SystemExit) as context:
            main(["analyze", "./samples"])
        self.assertEqual(context.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
