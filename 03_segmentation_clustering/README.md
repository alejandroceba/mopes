# MOPES: Exercise 3: customer segmentation from raw meter data with clustering

This package contains everything for this exercise: the worksheet, the data
dictionary, synthetic data, implementation templates without solutions, and
public tests.

    assignments/       worksheet.md and data_dictionary.md,
                       method guides part_a_heuristic.md and metaheuristics.md
    data/              input data and config.json
    student_templates/ the modules you implement
    tests/             public tests
    support/           shared plotting helper without reference solutions
    tools/             isolated environment checks

## 1. Set up Python (Windows, macOS, Linux)

Use 64-bit Python 3.11. A system Python 3.14 can remain installed; it is not
the interpreter for this course. On Windows, open **Miniforge Prompt** from
the Start menu, then change into the extracted package folder. Conda is not
necessarily available in VS Code's PowerShell or cmd terminals yet. Git Bash
is not required and is not installed by Miniforge.

Before creating the environment, exclude unrelated `pip --user` packages.
In Windows Miniforge Prompt run `set PYTHONNOUSERSITE=1`; on macOS/Linux run
`export PYTHONNOUSERSITE=1`. The YAML also stores this setting for activation.
Do not install course packages with `pip --user`. Keep the conda environment in
its default location, rather than inside a cloud-synced exercise directory.

Then run:

    conda env create -f environment.yml
    conda activate energy-algorithmics
    python -m ipykernel install --user --name energy-algorithmics --display-name "Python (MOPES)" --env PYTHONNOUSERSITE 1
    python tools/check_environment.py --full --output environment_check.json

Create this environment once, then reuse it for all six exercises. If it already
exists with an older Python, follow the migration instructions in the course
setup guide instead of installing into that environment. `requirements.txt`
is the complete canonical package list; environment.yml installs it automatically.

Without Conda, first install Python 3.11 and create an isolated environment
with that exact interpreter (for example `py -3.11 -m venv .venv` on Windows).
Activate it before installing:

    .venv\Scripts\activate.bat      (Windows cmd)
    source .venv/bin/activate       (macOS/Linux)
    python -s -m pip install -r requirements.txt

In VS Code install the Microsoft Python and Jupyter extensions. Select the
course environment with **Python: Select Interpreter**, then separately choose
**Python (MOPES)** in each notebook's **Select Kernel** menu. Verify with
`import sys; print(sys.executable, sys.version)` in a notebook cell.

Optional terminal integration: run `conda init cmd.exe powershell` in Miniforge
Prompt, close all terminals and VS Code windows, then reopen VS Code. Do not
weaken a university execution policy; use Miniforge Prompt or cmd if PowerShell
initialization is blocked. The notebook kernel can work independently of conda
activation in the terminal.

The course uses CPU libraries, with no CUDA requirement. Windows/Linux x64 and
macOS Intel/Apple Silicon have matching package wheels; not all platforms have
been tested. Native Windows/Linux ARM is unsupported by this pinned stack.

### Safe notebook figures

In the first cell of a notebook saved in this package's root folder, before
importing pyplot, use:

    import sys
    sys.path.insert(0, "support")
    from course_runtime import configure_plotting, show_figure
    plt = configure_plotting()
    fig, ax = plt.subplots()
    ax.plot([0, 1, 2], [0, 1, 0], label="Example")
    ax.legend()
    show_figure(fig)

This renders PNGs using Agg and displays them in the notebook, without a GUI
window. It uses the course's Crameri palette. Restart the kernel after changing
environments or plotting backends. Do not add `%matplotlib qt`, Tk/Qt packages
or `KMP_DUPLICATE_LIB_OK` to work around an unexplained crash. If a kernel still
dies, attach environment_check.json and the VS Code Jupyter output to your help
request (review local paths before sharing).

## 2. Work on the exercise

1. Read assignments/worksheet.md and assignments/data_dictionary.md.
2. Inspect the data in data/ (units, missing values, time axis).
3. Implement the templates in student_templates/ (or copy your modules from exercise 2). Function signatures and
   return fields are binding so that the public tests work.

## 3. Run the public tests

From this folder:

    python -m unittest discover -s tests -v

The tests use student_templates/ by default. The unchanged templates raise
NotImplementedError, so the tests fail until you implement them. If your
modules live elsewhere, point MOPES_SOLUTION_DIR to that folder:

    $env:MOPES_SOLUTION_DIR = "C:\path\to\your\modules"     (PowerShell)
    export MOPES_SOLUTION_DIR=/path/to/your/modules         (macOS/Linux)

The tests check small reference cases. They do not replace your own checks on
the full data.

Reference solutions, lecturer notes, and later realizations are not included.
The data are synthetic and are not empirically calibrated for real decisions.
