# This file is called `setup.py` and it's like an instruction manual for how to install and distribute our Python project.
# It uses a tool called `setuptools` to do this.
from setuptools import setup, find_packages # We import `setup` to define our project and `find_packages` to automatically find our code.

# Here, we call the `setup()` function, which takes a bunch of information about our project.
setup(
    name="nuclear_decay_project", # This is the name of our project, how it will be known when installed.
    version="0.1.0", # This is the current version number of our project.
    description="A package for nuclear decay simulation and machine learning", # A short explanation of what our project does.
    author="Your Name", # The name of the person who created this project.
    author_email="your.email@example.com", # The email address of the author.
    packages=find_packages(where="src"), # This tells `setuptools` to look for all our Python code inside the 'src' folder.
    package_dir={"": "src"}, # This maps the root of our package to the 'src' directory.
    install_requires=[ # These are other Python libraries that our project needs to work.
        "numpy>=1.19.0", # For numerical operations.
        "scipy>=1.5.0", # For scientific computing, often used with numpy.
        "pandas>=1.0.0", # For data manipulation and analysis.
        "matplotlib>=3.3.0", # For creating plots and visualizations.
        "scikit-learn>=0.24.0", # For machine learning algorithms.
        "tensorflow>=2.4.0", # A powerful library for machine learning and deep learning.
    ],
    python_requires=">=3.7", # This specifies that our project needs Python version 3.7 or newer to run.
    classifiers=[ # These are like tags that help people find our project and understand what it's about.
        "Development Status :: 3 - Alpha", # It's still in early development, not fully stable yet.
        "Intended Audience :: Science/Research", # It's made for scientists and researchers.
        "License :: OSI Approved :: MIT License", # It uses the MIT License, which is a very permissive open-source license.
        "Programming Language :: Python :: 3", # It's written in Python 3.
        "Programming Language :: Python :: 3.7", # Specifically compatible with Python 3.7.
        "Programming Language :: Python :: 3.8", # And Python 3.8.
        "Programming Language :: Python :: 3.9", # And Python 3.9.
        "Topic :: Scientific/Engineering :: Physics", # It's related to physics, especially scientific and engineering aspects.
    ],
    keywords="nuclear physics, decay chain, monte carlo, machine learning", # Keywords that describe the project's main topics.
) # End of the setup() function call.