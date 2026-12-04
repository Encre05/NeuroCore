# NeuroCore

Simple overview of use/purpose.

## Description

Is a project that focuses on training an artificial neural network using parallel and concurrent programming. Its main goal is to process multiple neurons simultaneously instead of one by one, reducing training time and avoiding bottlenecks.

## Getting Started

### Dependencies
We recommend do a virtaul enviroment before try it project.
* Insdide of file pip_list.txt we have the entire list for your enviroment
First do this command inside your directory to clone our project.


```bash
git clone https://github.com/Encre05/NeuroCore
```

After this check if you have python venv.

```bash
python -m venv --help
```

You will see something like:

```bash
usage: python -m venv [-h] [--system-site-packages] [--symlinks | --copies] [--clear] [--upgrade] [--without-pip] [--prompt PROMPT] [--upgrade-deps] [--without-scm-ignore-files] ENV_DIR [ENV_DIR ...]

Creates virtual Python environments in one or more target directories.

positional arguments:
  ENV_DIR               A directory to create the environment in.

options:
  -h, --help            show this help message and exit
  --system-site-packages
                        Give the virtual environment access to the system site-packages dir.
  --symlinks            Try to use symlinks rather than copies, when symlinks are not the default for the platform.
  --copies              Try to use copies rather than symlinks, even when symlinks are the default for the platform.
  --clear               Delete the contents of the environment directory if it already exists, before environment creation.
  --upgrade             Upgrade the environment directory to use this version of Python, assuming Python has been upgraded in-place.
  --without-pip         Skips installing or upgrading pip in the virtual environment (pip is bootstrapped by default)
  --prompt PROMPT       Provides an alternative prompt prefix for this environment.
  --upgrade-deps        Upgrade core dependencies (pip) to the latest version in PyPI
  --without-scm-ignore-files
                        Skips adding SCM ignore files to the environment directory (Git is supported by default).

Once an environment has been created, you may wish to activate it, e.g. by sourcing an activate script in its bin directory.
```

Now create a virtual environment in the project directory with:

```bash
python -m venv NeuroCore/
cd NeuroCore/
```

change to NeuroCore directory

Now activate it with:

```bash
source bin/activate
```

or in Windows

```PowerShell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

to enable the environment run:
```bash/PowerShell
deactivate
```



### Installing

* To install all packages required activate your virtual environment (recommended) and run this command
```bash
pip install -r pip_list.txt
```



### Executing program

* First step is turn on the virtual environment.

```bash
source bin/activate
```

or in Windows

```PowerShell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```


* Now with all installed run
```bash
uvicorn server:app --host 127.0.0.1 --port 8000
```

* To do our tests run
```bash
 python test_server.py
```


## Authors

Contributors names and contact info

Encre05. [@Encre05](alondraruizyanes@gmail.com)
NarrowSito. [@Narrow](mateo.cuevas080@gmail.com)
## Version History

* 0.1
    * Initial Release
    * See [commit change]() or See [release history]()

## License

Int his momment isn't under defined License


## Acknowledgments

Database used.
* [Earthquake Alert Prediction Dataset](https://www.kaggle.com/datasets/ahmeduzaki/earthquake-alert-prediction-dataset)

