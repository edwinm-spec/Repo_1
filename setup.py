from setuptools import setup, find_packages

setup(
    name="pregex",
    version="1.1.1",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.9",
)
