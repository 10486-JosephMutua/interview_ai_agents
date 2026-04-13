import subprocess
import tempfile
import os
from utils.logger import get_logger

logger = get_logger("nexus.code_executor")


class CodeExecutor:
    TIMEOUT = 10

    def run_python(self, code: str) -> dict:
        logger.debug(f"[CodeExecutor] Running Python snippet ({len(code)} chars)")
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write(code)
            tmp = f.name
        try:
            res = subprocess.run(
                ["python3", tmp], capture_output=True, text=True, timeout=self.TIMEOUT
            )
            result = {
                "success": res.returncode == 0,
                "output": res.stdout.strip(),
                "error": res.stderr.strip(),
            }
            logger.debug(f"[CodeExecutor] Result: success={result['success']}")
            return result
        except subprocess.TimeoutExpired:
            logger.warn(f"[CodeExecutor] Timeout after {self.TIMEOUT}s")
            return {"success": False, "output": "", "error": f"Timed out ({self.TIMEOUT}s)"}
        except Exception as e:
            logger.error(f"[CodeExecutor] Unexpected error", exc=e)
            return {"success": False, "output": "", "error": str(e)}
        finally:
            os.unlink(tmp)
