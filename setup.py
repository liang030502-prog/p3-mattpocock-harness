from setuptools import setup, find_packages

setup(
    name="p3-mattpocock-harness",
    version="0.1.0",
    description="P3 Swarm Harness 整合 TDD + GRILL-ME + to-PRD AI 开发辅助工具",
    author="liang030502-prog",
    license="MIT",
    packages=find_packages(include=["src", "src.*"]),
    python_requires=">=3.10",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
    ],
)
