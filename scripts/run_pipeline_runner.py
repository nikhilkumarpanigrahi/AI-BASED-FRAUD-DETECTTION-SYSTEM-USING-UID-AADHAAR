import runpy
import sys
import os

if __name__ == '__main__':
    # Ensure project root is on sys.path so 'utils' imports resolve
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

    # Forward command line args to the test script
    runpy.run_path(os.path.join(project_root, 'scripts', 'run_pipeline_test.py'), run_name='__main__')
