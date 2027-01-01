"""Runs models for the CaveCalc window, in a process of their own.

This keeps the window working while models run, and means they can be stopped.
The models and the CDA are run in exactly the same way as in a script, with
ForwardModels.

Start it with: python -m cavecalc.gui.runner job.json
"""

import json
import os
import queue
import subprocess
import sys
import tempfile
import threading
import traceback

NO_CARBONATE = ('degas_only', 'diss_only')  # modes that never form carbonate


def run_job(job_file):
    """Run the models described in a job file, and write how it went to the
    result file named in it."""

    with open(job_file, encoding='utf-8') as f:
        job = json.load(f)
    result = {}
    try:
        from cavecalc.forward_models import ForwardModels
        p = ForwardModels(settings=job['settings'], output_dir=job['out_dir'])
        asked = len(p.input)
        p.run_models()
        p.save()

        dry = 0
        for (r, i), s in zip(p.results, p.input):
            if s.get('kinetics_mode') not in NO_CARBONATE:
                dry += not any('CaCO3_precipitation' in d
                               for d in r['step_desc'])
        result = dict(models=len(p.results), asked=asked, dry=dry)
    except PermissionError as e:
        name = os.path.basename(e.filename or 'a results file')
        result = dict(error="CaveCalc can't write to %s. If it is open in "
            "another program, such as Excel, close it and run again." % name)
        traceback.print_exc()
    except Exception as e:
        result = dict(error=str(e) or type(e).__name__)
        traceback.print_exc()
    with open(job['result_file'], 'w', encoding='utf-8') as f:
        json.dump(result, f)


class Job(object):
    """A set of models running in the background."""

    def __init__(self, settings, out_dir):
        """Start the models.

        Args:
            settings (dict): Inputs, as for ForwardModels.
            out_dir (str): Full path of the output folder.
        """

        self.total = None       # number of models to run, once known
        self.done = 0
        self.log = []
        self.stopped = False
        self._lines = queue.Queue()
        self._dir = tempfile.TemporaryDirectory(prefix='cavecalc_')
        self._result_file = os.path.join(self._dir.name, 'result.json')
        job_file = os.path.join(self._dir.name, 'job.json')
        with open(job_file, 'w', encoding='utf-8') as f:
            json.dump(dict(settings=settings, out_dir=out_dir,
                           result_file=self._result_file), f)

        # use this copy of CaveCalc, save figures without showing them, and
        # print any character
        env = dict(os.environ, MPLBACKEND='agg', PYTHONIOENCODING='utf-8',
                   PYTHONUNBUFFERED='1')
        here = os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))))
        env['PYTHONPATH'] = os.pathsep.join(
            [here] + [p for p in [env.get('PYTHONPATH')] if p])
        flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
        self.process = subprocess.Popen(
            [sys.executable, '-m', 'cavecalc.gui.runner', job_file],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, env=env, cwd=self._dir.name,
            creationflags=flags)
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in self.process.stdout:
            self._lines.put(line.decode('utf-8', 'replace').rstrip())
        self.process.wait()
        self._lines.put(None)

    def update(self):
        """Read the latest messages. Returns True once it has finished."""

        while True:
            try:
                line = self._lines.get_nowait()
            except queue.Empty:
                return False
            if line is None:
                return True
            self.log.append(line)
            if line.startswith('Models to run:'):
                self.total = int(line.split(':')[1])
            elif line.startswith('Model ') and ('complete.' in line or
                                                'did not work' in line):
                self.done += 1

    def result(self):
        """How it went: models, asked and dry, or error."""

        try:
            with open(self._result_file, encoding='utf-8') as f:
                result = json.load(f)
        except (OSError, ValueError):
            result = dict(error="The models stopped unexpectedly. Click Show "
                          "details to see the last messages.")
        try:
            self._dir.cleanup()
        except OSError:
            pass
        return result

    def stop(self):
        """Stop the models now."""

        self.stopped = True
        self.process.kill()


if __name__ == '__main__':
    run_job(sys.argv[1])
