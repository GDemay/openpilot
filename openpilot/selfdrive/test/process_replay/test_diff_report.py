import tempfile
from types import SimpleNamespace
from unittest.mock import patch

from openpilot.cereal import messaging
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.test.process_replay import get_process_config, test_processes
from openpilot.tools.lib.logreader import save_log


class TestDiffReport(OpenpilotTestCase):
  def test_invalid_replay_matches_reference(self):
    # Identical invalid messages fail validation but have no field differences.
    msg = messaging.new_message("radarState", valid=False).as_reader()
    args = SimpleNamespace(ignore_fields=[], ignore_msgs=[])
    with tempfile.TemporaryDirectory() as tmp, patch.object(test_processes, "replay_process", return_value=[msg]):
      save_log(f"{tmp}/ref.zst", [msg])
      data = ("segment", get_process_config("radard"), args, f"{tmp}/new.zst", f"{tmp}/ref.zst", msg.as_builder().to_bytes())
      _, _, result, diff_data = test_processes.run_test_process(data)
      assert "did not have enough valid messages" in result
      assert diff_data == result
