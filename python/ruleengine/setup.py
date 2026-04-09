# coding=utf-8
"""
    @project: com.work.self
    @Author：LY
    @file： setup.py
    @date：2026/4/9 15:26
    @blogs: """
from setuptools import setup, find_packages

with open('README.md', 'r', encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='ruleengine',
    version='1.0.0',
    description='A powerful rule engine for Python',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='LY',
    author_email='',
    url='',  # 项目仓库地址
    packages=find_packages(),
    install_requires=[
        'python-dateutil>=2.8.2',
    ],
    classifiers=[
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.6',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.6',
)
